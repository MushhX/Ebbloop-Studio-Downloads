import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import botkit_discord as bot


class Workflow(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "flow.sqlite3"
        self.cfg = dict(application="100", guild="200", staff_role="300", announcement_channel="400",
                        bot_user="500", capacity=1, profile="all")
        self.sequence = 900
        bot.init_db(self.db)

    def e(self, name, uid="11", staff=False, kind=2, fields=None, channel=None):
        self.sequence += 1
        data = {"name" if kind == 2 else "custom_id": name, **(fields or {})}
        return dict(id=str(self.sequence), application_id="100", guild_id="200", type=kind, channel_id=channel,
                    member={"user": {"id": uid}, "roles": ["300"] if staff else []}, data=data)

    def i(self, event, now=100):
        return bot.interaction(self.db, self.cfg, event, now)

    def r(self, uid):
        return self.e("event-signup", uid, kind=5, fields={"components": [
            {"type": 18, "component": {"type": 4, "custom_id": "name", "value": "Player" + uid}}]})

    def test_modal_queue_reopen_and_promote(self):
        opening = self.i(self.e("inscribir"))
        self.assertEqual(opening["type"], 9)
        first = self.r("11")
        self.assertEqual(self.i(first), self.i(first))
        self.assertIn("lista de espera", self.i(self.r("12"))["data"]["content"])
        self.assertIn("Ya tienes", self.i(self.r("12"))["data"]["content"])
        bot.init_db(self.db)
        self.assertIn("Posición", self.i(self.e("lista", "12"))["data"]["content"])
        self.i(self.e("cancelar", "11"))
        self.assertIn("confirmada", self.i(self.e("lista", "12"))["data"]["content"])

    def test_permissions_close_and_manual_approval(self):
        self.cfg["manual_approval"] = True
        self.assertIn("personal", self.i(self.e("event-close", kind=3))["data"]["content"])
        self.assertIn("aprobación", self.i(self.r("11"))["data"]["content"])
        panel = self.i(self.e("aprobar", staff=True))
        btn = panel["data"]["components"][0]["components"][0]["custom_id"]
        self.assertIn("aprobada", self.i(self.e(btn, staff=True, kind=3))["data"]["content"])
        self.assertIn("atendida", self.i(self.e(btn, staff=True, kind=3))["data"]["content"])
        self.i(self.e("event-close", staff=True, kind=3))
        self.assertIn("cerradas", self.i(self.r("12"))["data"]["content"])
        self.i(self.e("reabrir", staff=True))
        self.assertIn("aprobación", self.i(self.r("12"))["data"]["content"])

    def test_ticket_privacy_assignment_archive(self):
        event = self.e("soporte")
        self.assertEqual(self.i(event), self.i(event))
        actions = []
        def send(method, route, payload):
            actions.append((method, route, payload))
            return 201, {"id": "456"}
        self.assertTrue(bot.process_one(self.db, 100, send))
        self.assertFalse(bot.process_one(self.db, 100, send))
        grants = actions[0][2]["permission_overwrites"]
        self.assertEqual(grants[0]["deny"], "1024")
        self.assertEqual({g["id"] for g in grants}, {"11", "200", "300", "500"})
        self.i(self.e("asignar", staff=True, channel="456"))
        self.i(self.e("cerrar-ticket", staff=True, channel="456"))
        bot.process_one(self.db, 100, send)
        self.assertNotEqual(actions[1][0], "DELETE")
        self.assertEqual(actions[1][2]["permission_overwrites"][-1]["deny"], "2048")
        with bot.conn(self.db) as db:
            self.assertEqual(db.execute("SELECT state FROM ticket").fetchone()[0], "closed")
            self.assertEqual(db.execute("SELECT count(*) FROM audit").fetchone()[0], 2)

    def test_scheduler_edited_429_cancel_restart(self):
        def opts(**kw):
            return {"options": [{"name": k, "value": v} for k, v in kw.items()]}
        self.i(self.e("anunciar", staff=True, fields=opts(segundos=5, mensaje="@everyone")))
        self.i(self.e("editar-aviso", staff=True, fields=opts(id=1, mensaje="Ronda 2")))
        self.i(self.e("anunciar", staff=True, fields=opts(segundos=5, mensaje="cancel")))
        self.i(self.e("cancelar-aviso", staff=True, fields=opts(id=2)))
        def retry(*_):
            return 429, {"retry_after": 1.2}
        self.assertFalse(bot.process_one(self.db, 104, retry))
        self.assertTrue(bot.process_one(self.db, 105, retry))
        self.assertFalse(bot.process_one(self.db, 107, retry))
        bot.init_db(self.db)
        delivered = []
        def send(method, route, payload):
            delivered.append(payload)
            return 200, {}
        self.assertTrue(bot.process_one(self.db, 108, send))
        self.assertFalse(bot.process_one(self.db, 200, send))
        self.assertEqual(delivered, [dict(content="Ronda 2", allowed_mentions={"parse": []},
                                         nonce="1", enforce_nonce=True)])

    def test_unknown_write_is_not_replayed(self):
        self.i(self.e("soporte"))
        self.assertTrue(bot.process_one(self.db, 100, lambda *_: (502, {})))
        self.assertFalse(bot.process_one(self.db, 300, lambda *_: self.fail("potential duplicate")))
        with bot.conn(self.db) as db:
            self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0], "uncertain")

    def test_command_preview_and_preserve_unmanaged(self):
        desired = bot.manifest("event")
        other = dict(name="otro", id="55", description="Ajeno", type=1)
        drift = dict(desired[0], id="56", description="Distinto")
        created, updated, unmanaged, conflicts = bot.plan_commands([drift, other], desired)
        self.assertEqual(updated[0][0], "56")
        self.assertEqual(unmanaged, ["otro"])
        self.assertEqual(len(created), len(desired) - 1)
        self.assertEqual(conflicts, [])
        with patch.object(bot, "discord_request", return_value=(200, [drift, other])) as call:
            with patch("builtins.print"):
                bot.sync(self.cfg)
            self.assertEqual([x.args[0] for x in call.call_args_list], ["GET"])

    def test_promoted_player_gets_one_optional_notice(self):
        self.cfg["notify_promotions"] = True
        self.i(self.r("11"))
        self.i(self.r("12"))
        self.i(self.e("cancelar", "11"))
        requests = []
        def send(method, route, payload):
            requests.append((method, route, payload))
            return 200, {"id": "456"}
        self.assertTrue(bot.process_one(self.db, 100, send))
        self.assertFalse(bot.process_one(self.db, 101, send))
        self.assertEqual(requests[0], ("POST", "/users/@me/channels", {"recipient_id": "12"}))
        self.assertEqual(requests[1][1], "/channels/456/messages")
        self.assertEqual(requests[1][2]["allowed_mentions"], {"parse": []})

    def test_http_signed_registration_workflow(self):
        import threading
        import time
        import urllib.request
        from urllib.error import HTTPError
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
            from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
        except ImportError:
            self.skipTest("cryptography is not installed")
        key = Ed25519PrivateKey.generate()
        check = bot.verifier(key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex())
        server = bot.http_server(self.db, self.cfg, 0, check)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join, 2)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/interactions"
        def post(data, good=True):
            body = json.dumps(data).encode()
            stamp = str(int(time.time()))
            signature = key.sign(stamp.encode() + (body if good else b"{}")).hex()
            req = urllib.request.Request(url, data=body, headers={"X-Signature-Ed25519": signature,
                                                                 "X-Signature-Timestamp": stamp})
            with urllib.request.urlopen(req, timeout=2) as res:
                return json.load(res)
        self.assertEqual(post({"type": 1}), {"type": 1})
        self.assertEqual(post(self.e("inscribir"))["type"], 9)
        signed = self.r("11")
        with self.assertRaises(HTTPError) as failure:
            post(signed, good=False)
        self.assertEqual(failure.exception.code, 401)
        self.assertEqual(post(signed), post(signed))
        self.assertIn("confirmada", post(self.e("lista"))["data"]["content"])


    def options(self, **kw):
        return {"options": [{"name": k, "value": v} for k, v in kw.items()]}

    def new_event(self, eid, cupo=1):
        res = self.i(self.e("evento-crear", staff=True, fields=self.options(
            evento=eid, titulo=eid.title(), cupo=cupo, inicio=1000, oferta=1, checkin=2)))
        self.assertIn("creado", res["data"]["content"])

    def event_join(self, eid, uid, name=None):
        data = {"components": [{"type":18,"component":{"custom_id":"name","value":name or "Player"+uid}}]}
        return self.i(self.e("event-v2-join:" + eid, uid, kind=5, fields=data))

    def test_idle_outbox_recovers_and_staff_resolves_without_sending(self):
        with bot.conn(self.db) as db:
            jid = bot.queue(db, 100, "POST /channels/400/messages", {}, effect="announce")
            db.execute("UPDATE jobs SET state='sending' WHERE id=?",(jid,))
        self.assertFalse(bot.process_one(self.db, 160, lambda *_: self.fail("duplicate")))
        with bot.conn(self.db) as db:
            self.assertEqual(db.execute("SELECT state FROM jobs WHERE id=?", (jid,)).fetchone()[0], "uncertain")
        dash = self.i(self.e("estado", staff=True),160)
        self.assertIn("por revisar", dash["data"]["content"])
        self.assertIn("personal", self.i(self.e("resolver-envio", fields=self.options(id=jid,resultado="hecho")),160)["data"]["content"])
        result = self.i(self.e("resolver-envio", staff=True, fields=self.options(id=jid,resultado="hecho")),160)
        self.assertIn("No se volvió a enviar", result["data"]["content"])
        self.assertFalse(bot.process_one(self.db, 500, lambda *_: self.fail("review resent")))

    def test_separate_events_expiring_offer_and_checkin(self):
        self.new_event("nether")
        self.new_event("end",2)
        self.event_join("nether","11")
        self.event_join("nether","12")
        self.event_join("nether","13")
        self.event_join("end","12")
        self.i(self.e("evento-cancelar","11",fields=self.options(evento="nether")),200)
        offered = self.i(self.e("evento-estado","12",fields=self.options(evento="nether")),201)
        button = offered["data"]["components"][0]["components"][0]["custom_id"]
        wrong = self.i(self.e(button,"13",kind=3),205)
        self.assertIn("No hay una oferta",wrong["data"]["content"])
        bot.init_db(self.db)
        self.assertFalse(bot.process_one(self.db,260,lambda *_: self.fail(),config=self.cfg))
        old = self.i(self.e(button,"12",kind=3),260)
        self.assertIn("No hay una oferta",old["data"]["content"])
        accepted = self.i(self.e(button,"13",kind=3),260)
        self.assertIn("aceptada",accepted["data"]["content"])
        early = self.i(self.e("evento-checkin","13",fields=self.options(evento="nether")),872)
        self.assertIn("no está abierto",early["data"]["content"])
        self.assertIn("confirmada",self.i(self.e("evento-checkin","13",fields=self.options(evento="nether")),880)["data"]["content"])
        self.assertIn("confirmada",self.i(self.e("evento-estado","12",fields=self.options(evento="end")),880)["data"]["content"])

    def test_expired_offer_notification_is_not_sent(self):
        self.cfg["notify_promotions"] = True
        self.new_event("nether")
        self.event_join("nether","11")
        self.event_join("nether","12")
        self.i(self.e("evento-cancelar","11",fields=self.options(evento="nether")),200)
        self.assertTrue(bot.process_one(self.db,260,lambda *_: self.fail("expired DM"),config=self.cfg))
        with bot.conn(self.db) as db:
            self.assertEqual(db.execute("SELECT state FROM jobs").fetchone()[0], "cancelled")

    def test_ticket_category_unassigned_reminder_and_reopen(self):
        self.cfg.update(ticket_categories={"general":"801"},reminder_minutes=1)
        self.i(self.e("soporte",fields=self.options(categoria="general")))
        sends=[]
        def send(method, route, payload):
            sends.append((method,route,payload))
            return 200, {"id":"456"}
        self.assertTrue(bot.process_one(self.db,100,send,config=self.cfg))
        self.assertEqual(sends[0][2]["parent_id"],"801")
        self.assertFalse(bot.process_one(self.db,159,send,config=self.cfg))
        self.assertTrue(bot.process_one(self.db,160,send,config=self.cfg))
        self.assertFalse(bot.process_one(self.db,220,send,config=self.cfg))
        self.assertIn("sin asignar",sends[1][2]["content"])
        fields = self.options(usuario="89")
        fields["resolved"] = {"members":{"89":{"roles":["300"]}}}
        self.assertIn("reasignado",self.i(self.e("reasignar",staff=True,fields=fields,channel="456"),220)["data"]["content"])
        self.i(self.e("cerrar-ticket",staff=True,channel="456"),220)
        self.assertTrue(bot.process_one(self.db,220,send,config=self.cfg))
        self.assertIn("Reapertura",self.i(self.e("reabrir-ticket",staff=True,channel="456"),221)["data"]["content"])
        self.assertTrue(bot.process_one(self.db,221,send,config=self.cfg))
        with bot.conn(self.db) as db:
            self.assertEqual(tuple(db.execute("SELECT channel,state,staff FROM ticket").fetchone()), ("456","open",None))
        self.assertEqual(sends[-1][1],"/channels/456")
        self.assertEqual(sends[-1][2]["permission_overwrites"][-1]["deny"],"0")

    def test_event_csv_and_retention_preview(self):
        self.new_event("archive")
        self.new_event("ongoing")
        self.event_join("archive","11","=1+2")
        self.event_join("ongoing","11")
        file = Path(self.temp.name) / "event.csv"
        self.i(self.e("evento-archivar",staff=True,fields=self.options(evento="archive")),1001)
        with bot.conn(self.db) as db:
            bot.lifecycle.export_event(db,"archive",file)
            self.assertIn("'=1+2",file.read_text(encoding="utf-8-sig"))
            self.assertNotIn("uid",file.read_text(encoding="utf-8-sig"))
            with self.assertRaises(FileExistsError):
                bot.lifecycle.export_event(db,"archive",file)
            dry = bot.lifecycle.retain(db,1002)
            self.assertEqual((dry["events"],dry["signups"],dry["applied"]),(1,1,False))
            self.assertEqual(db.execute("SELECT count(*) FROM event_entries").fetchone()[0],2)
            bot.lifecycle.retain(db,1002,True)
            self.assertEqual([x[0] for x in db.execute("SELECT event FROM event_entries")],["ongoing"])


    def test_signed_webhook_verifier(self):
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
            from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
        except ImportError:
            self.skipTest("cryptography is not installed")
        key = Ed25519PrivateKey.generate()
        check = bot.verifier(key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex())
        body = b'{"type":1}'
        signature = key.sign(b"100" + body).hex()
        self.assertTrue(check(signature, "100", body, 100))
        self.assertFalse(check(signature, "100", b"{}", 100))
        self.assertFalse(check(signature, "100", body, 401))


if __name__ == "__main__":
    unittest.main()
