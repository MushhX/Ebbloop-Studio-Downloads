"""Optional BotKit connector for a single Discord guild. No network by default."""
import argparse
import contextlib
import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import botkit_events as lifecycle

API = "https://discord.com/api/v10"
NO_MENTIONS = {"parse": []}
MAX_BODY = 65536
SCHEMA = """
CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS responses(id TEXT PRIMARY KEY, deadline INTEGER NOT NULL, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS signup(seq INTEGER PRIMARY KEY AUTOINCREMENT, uid TEXT UNIQUE NOT NULL, name TEXT NOT NULL, state TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT, at INTEGER NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, target TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ticket(id INTEGER PRIMARY KEY AUTOINCREMENT, uid TEXT NOT NULL, state TEXT NOT NULL, staff TEXT, channel TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS active_ticket ON ticket(uid) WHERE state <> 'closed';
CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY AUTOINCREMENT, due INTEGER NOT NULL, route TEXT NOT NULL, payload TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, state TEXT NOT NULL DEFAULT 'queued', ticket INTEGER, effect TEXT);
"""


def snow(value):
    return isinstance(value, str) and re.fullmatch(r"[1-9][0-9]{0,19}", value) is not None


def clean(text, limit):
    if not isinstance(text, str) or not text.strip() or len(text.strip()) > limit or any(ord(x) < 32 for x in text):
        raise ValueError(f"Expected clean text of 1..{limit} characters")
    return text.strip()


def reply(text):
    return {"type": 4, "data": {"content": text[:2000], "flags": 64, "allowed_mentions": NO_MENTIONS}}


def modal():
    return {"type": 9, "data": {"custom_id": "event-signup", "title": "Inscripción",
            "components": [{"type": 18, "label": "Nombre de Minecraft",
                            "component": {"type": 4, "custom_id": "name", "style": 1,
                                          "max_length": 32, "required": True}}]}}


def approval_panel():
    return {"type": 4, "data": {"content": "Confirma para pausar nuevas inscripciones.",
            "flags": 64, "allowed_mentions": NO_MENTIONS, "components": [{"type": 1, "components": [
                {"type": 2, "style": 4, "custom_id": "event-close", "label": "Cerrar inscripciones"}]}]}}


def manifest(profile):
    specs = []
    if profile in ("event", "all"):
        specs += [("inscribir", "Solicita una plaza"), ("lista", "Consulta tu inscripción"),
                  ("cancelar", "Cancela tu plaza"), ("cerrar", "Pausa las inscripciones"),
                  ("reabrir", "Reabre las inscripciones"), ("aprobar", "Revisa la siguiente inscripción")]
    if profile in ("support", "all"):
        specs += [("soporte", "Abre un ticket privado"), ("asignar", "Asígnate el ticket actual"),
                  ("cerrar-ticket", "Archiva el ticket actual")]
    specs += [("anunciar", "Programa un aviso"), ("editar-aviso", "Edita un aviso pendiente"), ("cancelar-aviso", "Cancela un aviso pendiente")]
    staff = {"cerrar", "reabrir", "aprobar", "asignar", "cerrar-ticket", "anunciar", "editar-aviso", "cancelar-aviso"}
    options = {"anunciar": [{"name": "segundos", "description": "Espera antes de publicar", "type": 4, "required": True,
                             "min_value": 1, "max_value": 604800},
                            {"name": "mensaje", "description": "Texto del anuncio", "type": 3, "required": True,
                             "max_length": 1800}],
               "editar-aviso": [{"name": "id", "description": "ID del aviso", "type": 4, "required": True, "min_value": 1},
                                {"name": "mensaje", "description": "Texto del anuncio", "type": 3, "required": True, "max_length": 1800}],
               "cancelar-aviso": [{"name": "id", "description": "ID del aviso", "type": 4, "required": True,
                                    "min_value": 1}]}
    options["soporte"] = [dict(name="categoria", description="Categoría de soporte", type=3,
                               required=False, max_length=32)]
    base = [dict(name=n, description=d, type=1, options=options.get(n, []),
                 **({"default_member_permissions": "0"} if n in staff else {})) for n, d in specs]
    return base + more_commands(profile)


def config(path):
    c = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    for key in ("application", "guild", "staff_role", "announcement_channel", "bot_user"):
        if not snow(c.get(key)):
            raise ValueError(f"Specify a Discord ID for {key}")
    if c.get("profile") not in {"event", "support", "all"}:
        raise ValueError("Invalid profile")
    if type(c.get("capacity")) is not int or not 1 <= c["capacity"] <= 1000:
        raise ValueError("Capacity must be 1..1000")
    prefix = c.get("announcement_prefix", "")
    if prefix:
        clean(prefix, 100)
    for optional in ("manual_approval", "notify_promotions"):
        if optional in c and type(c[optional]) is not bool:
            raise ValueError(f"{optional} must be a boolean")
    cats = c.get("ticket_categories", {})
    if not isinstance(cats, dict) or len(cats)>20 or any(not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,31}", k)
            or not snow(v) for k,v in cats.items()):
        raise ValueError("Invalid ticket_categories")
    if "reminder_minutes" in c:
        lifecycle.int_in(c["reminder_minutes"],0,1440)
    if c.get("ticket_parent") and not snow(c["ticket_parent"]):
        raise ValueError("Invalid ticket category")
    return c


def conn(path):
    db = sqlite3.connect(path, timeout=1.0, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout=1000")
    db.execute("PRAGMA foreign_keys=ON")
    return contextlib.closing(db)


def init_db(path):
    with conn(path) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.executescript(SCHEMA + lifecycle.DDL)
        with lifecycle.tx(db):
            fields = {r[1] for r in db.execute("PRAGMA table_info(ticket)")}
            for name, spec in (("updated", "INTEGER NOT NULL DEFAULT 0"),
                               ("reminded", "INTEGER NOT NULL DEFAULT 0"),
                               ("category", "TEXT NOT NULL DEFAULT ''")):
                if name not in fields:
                    db.execute(f"ALTER TABLE ticket ADD COLUMN {name} {spec}")


def setting(db, k):
    row = db.execute("SELECT value FROM meta WHERE key=?", (k,)).fetchone()
    return row[0] if row else None


def set_setting(db, k, v):
    db.execute("INSERT INTO meta VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (k, str(v)))


def log(db, now, actor, action, target):
    db.execute("INSERT INTO audit(at,actor,action,target) VALUES (?,?,?,?)", (now, actor, action, str(target)))


def queue(db, due, route, payload, ticket=None, effect=None):
    if db.execute("SELECT count(*) FROM jobs WHERE state IN ('queued','sending')").fetchone()[0] >= 1000:
        raise ValueError("Outbox is full")
    return db.execute("INSERT INTO jobs(due,route,payload,ticket,effect) VALUES (?,?,?,?,?)",
                      (due, route, json.dumps(payload, ensure_ascii=False), ticket, effect)).lastrowid


def role_grants(c, uid=None, closing=False):
    perms = [{"id": c["guild"], "type": 0, "allow": "0", "deny": "1024"},
             {"id": c["staff_role"], "type": 0, "allow": "68608", "deny": "0"},
             {"id": c["bot_user"], "type": 1, "allow": "68608", "deny": "0"}]
    if uid:
        perms.append({"id": uid, "type": 1, "allow": "66560" if closing else "68608",
                      "deny": "2048" if closing else "0"})
    return perms


def modal_value(data):
    matches = []
    for row in data.get("components", []):
        fields = row.get("components", []) if row.get("type") == 1 else [row.get("component", {})]
        matches.extend(f.get("value") for f in fields if f.get("custom_id") == "name")
    if len(matches) != 1:
        raise ValueError("Missing or repeated Minecraft name")
    return clean(matches[0], 32)


def opt(name, description, typ=3, *, required=True, **limits):
    return dict(name=name, description=description, type=typ, required=required, **limits)


def more_commands(profile):
    event = opt("evento", "Identificador corto del evento", max_length=32)
    jid = opt("id", "ID del envío", 4, min_value=1)
    items = [
        ("estado", "Muestra cola, tickets e inscripciones", [], True),
        ("resolver-envio", "Cierra una incidencia sin volver a enviar", [
            jid, opt("resultado", "Indica hecho o descartar", choices=[
                {"name": "Ya se completó en Discord", "value": "hecho"},
                {"name": "Descartar sin reenviar", "value": "descartar"}]),
            opt("canal", "Canal existente para reconciliar una apertura", required=False, max_length=20)], True),
    ]
    if profile in ("event", "all"):
        items += [
            ("evento-crear", "Crea otro evento con cupo propio", [
                event, opt("titulo", "Nombre visible", max_length=80),
                opt("cupo", "Máximo de plazas", 4, min_value=1, max_value=1000),
                opt("inicio", "Fecha de inicio Unix en segundos", 4, min_value=1),
                opt("oferta", "Minutos para aceptar una plaza", 4, required=False, min_value=1, max_value=120),
                opt("checkin", "Minutos previos para confirmar asistencia", 4,
                    required=False, min_value=1, max_value=120)], True),
            ("evento-inscribir", "Solicita una plaza en un evento concreto", [event], False),
            ("evento-estado", "Consulta tu estado y acepta una oferta", [event], False),
            ("evento-cancelar", "Cancela tu plaza en este evento", [event], False),
            ("evento-checkin", "Confirma asistencia antes del inicio", [event], False),
            ("evento-archivar", "Archiva un evento terminado", [event], True),
        ]
    if profile in ("support", "all"):
        items += [
            ("reasignar", "Asigna el ticket de este canal a otro moderador", [
                opt("usuario", "Moderador con el rol de staff", 6)], True),
            ("reabrir-ticket", "Reabre el ticket archivado de este canal", [], True)
        ]
    return [dict(name=n, description=d, type=1, options=o,
                 **({"default_member_permissions": "0"} if staff else {})) for n, d, o, staff in items]


def event_notifications(db, c, now):
    def notify(uid, eid, until):
        if c.get("notify_promotions"):
            try:
                queue(db, now, "POST /users/@me/channels", {"recipient_id": uid, "event": eid, "expires": until},
                      effect="event-offer")
            except ValueError:
                log(db, now, "system", "offer.notice.unqueued", eid)
    return notify


def options_of(data):
    return {entry["name"]: entry["value"] for entry in data.get("options", [])}


def state_dashboard(db, c):
    jobs = dict(db.execute("SELECT state,count(*) FROM jobs GROUP BY state"))
    broken = db.execute("SELECT id,state FROM jobs WHERE state IN ('uncertain','failed') ORDER BY id LIMIT 8").fetchall()
    unassigned = db.execute("SELECT count(*) FROM ticket WHERE state='open' AND staff IS NULL").fetchone()[0]
    occupied = db.execute("SELECT count(*) FROM signup WHERE state='confirmed'").fetchone()[0]
    overview = f"Cola: {jobs.get('queued',0)} pendientes, {jobs.get('sending',0)} enviando, {jobs.get('uncertain',0)} por revisar, {jobs.get('failed',0)} fallidos."
    incidents = "; ".join("#" + str(row["id"]) + " (" + row["state"] + ")" for row in broken)
    events = db.execute("""SELECT e.id,e.capacity-count(s.uid) FROM events e LEFT JOIN event_entries s
        ON e.id=s.event AND s.state IN ('confirmed','offered')
        WHERE e.archived_at IS NULL GROUP BY e.id ORDER BY e.starts_at LIMIT 8""").fetchall()
    return reply(overview + (("\nIncidencias: " + incidents) if incidents else "") +
                 f"\nTickets sin asignar: {unassigned}. Plazas libres del evento clásico: {max(0,c['capacity']-occupied)}." +
                 (("\nOtros eventos: " + ", ".join(f"{e[0]} ({max(0,e[1])} libres)" for e in events)) if events else ""))


def finish_review(db, options, now, uid):
    jid = lifecycle.int_in(options.get("id"), 1, (1 << 53) - 1)
    result = options.get("resultado")
    if result not in ("hecho","descartar"):
        return reply("Resultado inválido.")
    job = db.execute("SELECT * FROM jobs WHERE id=? AND state IN ('uncertain','failed')", (jid,)).fetchone()
    if not job:
        return reply("Ese envío no requiere revisión.")
    if job["state"] == "uncertain" and job["ticket"]:
        effect = job["effect"]
        if effect == "open" and result == "hecho":
            channel = options.get("canal")
            if not snow(channel) or db.execute("SELECT 1 FROM ticket WHERE channel=?", (channel,)).fetchone():
                return reply("Indica el ID del canal existente y verificado.")
            db.execute("UPDATE ticket SET state='open',channel=?,updated=? WHERE id=? AND state='pending'",
                       (channel, now, job["ticket"]))
        elif effect in ("open","close","reopen"):
            expected = {"open":"pending", "close":"closing", "reopen":"reopening"}[effect]
            target = ("closed" if result == "descartar" else "open") if effect in ("open","reopen") else (
                      "closed" if result == "hecho" else "open")
            db.execute("UPDATE ticket SET state=?,updated=? WHERE id=? AND state=?", (target, now, job["ticket"], expected))
    db.execute("UPDATE jobs SET state='reviewed',due=? WHERE id=?", (now, jid))
    log(db, now, uid, "outbox.review." + result, jid)
    return reply("Incidencia cerrada. No se volvió a enviar nada.")


def route_extended(db, c, e, now, uid, staff):
    kind, data = e["type"], e.get("data", {})
    action = data.get("name" if kind == 2 else "custom_id")
    if not isinstance(action, str):
        return None
    opts = options_of(data)
    if kind == 2 and action in {"estado","resolver-envio","evento-crear","evento-archivar","reasignar","reabrir-ticket"} and not staff:
        return reply("Solo el personal autorizado puede usar esto.")
    try:
        if kind == 2 and action == "estado":
            return state_dashboard(db, c)
        if kind == 2 and action == "resolver-envio":
            return finish_review(db, opts, now, uid)
        if c["profile"] in ("event","all"):
            notify = event_notifications(db, c, now)
            if kind == 2 and action == "evento-crear":
                eid = lifecycle.event_id(opts.get("evento"))
                start = lifecycle.int_in(opts.get("inicio"), now + 60, now + 366 * 86400)
                if db.execute("SELECT 1 FROM events WHERE id=?", (eid,)).fetchone():
                    return reply("Ese identificador de evento ya existe.")
                if db.execute("SELECT count(*) FROM events WHERE archived_at IS NULL").fetchone()[0] >= 100:
                    return reply("Ya hay 100 eventos activos.")
                db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,NULL)", (
                    eid, clean(opts.get("titulo"), 80), lifecycle.int_in(opts.get("cupo"),1,1000), start,
                    lifecycle.int_in(opts.get("checkin",30),1,120)*60,
                    lifecycle.int_in(opts.get("oferta",10),1,120)*60))
                log(db, now, uid, "event.create", eid)
                return reply(f"Evento {eid} creado; comienza <t:{start}:F>.")
            if kind == 2 and action in {"evento-inscribir","evento-estado","evento-cancelar","evento-checkin","evento-archivar"}:
                event = lifecycle.get_event(db, opts.get("evento"))
                eid = event["id"]
                if action == "evento-inscribir":
                    if now >= event["starts_at"]:
                        return reply("El evento ya ha empezado.")
                    panel = modal()
                    panel["data"]["custom_id"] = "event-v2-join:" + eid
                    return panel
                if action == "evento-cancelar":
                    return reply("Plaza cancelada." if lifecycle.cancel(db,event,uid,now,notify) else "No tienes una plaza.")
                if action == "evento-checkin":
                    return reply("Asistencia confirmada." if lifecycle.check_in(db,event,uid,now) else "No tienes plaza confirmada.")
                if action == "evento-archivar":
                    if now < event["starts_at"]:
                        return reply("Espera a que llegue la hora de inicio.")
                    db.execute("UPDATE events SET archived_at=? WHERE id=?", (now,eid))
                    log(db, now, uid, "event.archive", eid)
                    return reply("Evento archivado.")
                row = db.execute("SELECT state,offered_until FROM event_entries WHERE event=? AND uid=?", (eid,uid)).fetchone()
                if not row:
                    return reply("No tienes una inscripción en este evento.")
                if row["state"] == "offered":
                    panel = reply(f"Puedes aceptar la plaza hasta <t:{row['offered_until']}:t>.")
                    panel["data"]["components"] = [{"type":1,"components":[{"type":2,"style":3,
                        "custom_id":"event-v2-accept:"+eid,"label":"Aceptar plaza"}]}]
                    return panel
                return reply({"confirmed":"Tu plaza está confirmada.","waiting":"Estás en lista de espera.",
                              "expired":"Tu oferta ha caducado."}[row["state"]])
            if kind == 5 and action.startswith("event-v2-join:"):
                event = lifecycle.get_event(db, action.partition(":")[2])
                state = lifecycle.join(db,event,uid,modal_value(data),now,notify)
                return reply({"confirmed":"Plaza confirmada.","waiting":"Estás en lista de espera.",
                              "offered":"Tienes una oferta. Usa /evento-estado."}[state])
            if kind == 3 and action.startswith("event-v2-accept:"):
                event = lifecycle.get_event(db, action.partition(":")[2])
                return reply("Plaza aceptada." if lifecycle.accept(db,event,uid,now) else "No hay una oferta vigente para tu cuenta.")
        if kind == 2 and action in ("reasignar","reabrir-ticket"):
            expected = "open" if action == "reasignar" else "closed"
            row = db.execute("SELECT * FROM ticket WHERE channel=? AND state=?", (e.get("channel_id"), expected)).fetchone()
            if not row:
                return reply("No hay un ticket disponible en este canal.")
            if action == "reasignar":
                target = opts.get("usuario")
                members = data.get("resolved",{}).get("members",{})
                if not snow(target) or c["staff_role"] not in members.get(target,{}).get("roles",[]):
                    return reply("La persona seleccionada no tiene el rol de staff.")
                db.execute("UPDATE ticket SET staff=?, updated=? WHERE id=?", (target,now,row["id"]))
                log(db,now,uid,"ticket.reassign",row["id"])
                return reply("Ticket reasignado.")
            if db.execute("SELECT 1 FROM ticket WHERE uid=? AND state<>'closed'", (row["uid"],)).fetchone():
                return reply("Esta cuenta ya tiene otro ticket abierto.")
            db.execute("UPDATE ticket SET state='reopening',updated=?,reminded=0 WHERE id=?", (now,row["id"]))
            queue(db,now,f"PATCH /channels/{row['channel']}",
                  {"name":f"soporte-{row['id']}","permission_overwrites":role_grants(c,row["uid"])},
                  row["id"], "reopen")
            log(db,now,uid,"ticket.reopen",row["id"])
            return reply("Reapertura solicitada en el mismo canal.")
    except ValueError as exc:
        # Roll back multi-step operations at the outer savepoint.
        raise UserRequest(str(exc)) from exc
    return None


class UserRequest(ValueError):
    """Validation messages that can safely be shown to the requesting user."""



def routing(db, c, e, now):
    if type(e.get("type")) is not int or e["type"] not in (2, 3, 5):
        return reply("Interacción no disponible.")
    member = e.get("member", {})
    uid = member.get("user", {}).get("id")
    if e.get("guild_id") != c["guild"] or not snow(uid):
        return reply("Este bot solo funciona en el servidor configurado.")
    roles = member.get("roles", [])
    staff = isinstance(roles, list) and c["staff_role"] in roles
    data = e.get("data", {})
    kind = e["type"]
    route = data.get("name") if kind == 2 else data.get("custom_id")
    if kind == 2 and route not in {i["name"] for i in manifest(c["profile"])}:
        return reply("Comando no disponible.")
    if kind != 2 and c["profile"] == "support":
        return reply("Interacción no disponible.")
    extended = route_extended(db, c, e, now, uid, staff)
    if extended is not None:
        return extended
    if route in ("cerrar", "event-close", "reabrir", "aprobar", "asignar", "cerrar-ticket", "anunciar", "editar-aviso", "cancelar-aviso") and not staff:
        return reply("Solo el personal autorizado puede usar esto.")
    if kind == 3 and isinstance(route, str) and route.startswith("event-approve:"):
        if not staff or not c.get("manual_approval"):
            return reply("Solo el personal autorizado puede usar esto.")
        target = route.partition(":")[2]
        if not target.isascii() or not target.isdecimal() or len(target) > 18:
            return reply("Referencia inválida.")
        row = db.execute("SELECT uid FROM signup WHERE seq=? AND state='pending'", (int(target),)).fetchone()
        if not row:
            return reply("Esta solicitud ya fue atendida.")
        count = db.execute("SELECT count(*) FROM signup WHERE state='confirmed'").fetchone()[0]
        state = "confirmed" if count < c["capacity"] else "waiting"
        db.execute("UPDATE signup SET state=? WHERE seq=?", (state, int(target)))
        log(db, now, uid, "signup.approve", row["uid"])
        return reply("Solicitud aprobada.")
    if kind == 2 and route == "aprobar":
        if not c.get("manual_approval"):
            return reply("El evento usa confirmación automática.")
        row = db.execute("SELECT seq,name FROM signup WHERE state='pending' ORDER BY seq LIMIT 1").fetchone()
        if not row:
            return reply("No hay solicitudes pendientes.")
        return {"type": 4, "data": {"content": "Solicitud pendiente: " + row["name"], "flags": 64,
                "allowed_mentions": NO_MENTIONS, "components": [{"type": 1, "components": [
                    {"type": 2, "style": 3, "custom_id": f"event-approve:{row['seq']}", "label": "Aprobar"}]}]}}
    if kind == 3 and route == "event-close":
        if setting(db, "closed") != "1":
            set_setting(db, "closed", "1")
            log(db, now, uid, "signup.close", "")
        return reply("Inscripciones cerradas.")
    if kind == 2 and route == "reabrir":
        set_setting(db, "closed", "0")
        log(db, now, uid, "signup.open", "")
        return reply("Inscripciones abiertas.")
    if kind == 2 and route == "cerrar":
        return approval_panel()
    if kind == 2 and route == "inscribir":
        return reply("Las inscripciones están cerradas.") if setting(db, "closed") == "1" else modal()
    if kind == 5 and route == "event-signup":
        if setting(db, "closed") == "1":
            return reply("Las inscripciones están cerradas.")
        prior = db.execute("SELECT state FROM signup WHERE uid=?", (uid,)).fetchone()
        if prior:
            return reply("Ya tienes una inscripción: " + {"confirmed": "plaza confirmada.", "waiting": "lista de espera.", "pending": "pendiente de aprobación."}[prior["state"]])
        name = modal_value(data)
        if db.execute("SELECT count(*) FROM signup").fetchone()[0] >= 10000:
            return reply("Se alcanzó el límite de inscripciones.")
        count = db.execute("SELECT count(*) FROM signup WHERE state='confirmed'").fetchone()[0]
        state = "pending" if c.get("manual_approval") else ("confirmed" if count < c["capacity"] else "waiting")
        db.execute("INSERT INTO signup(uid,name,state) VALUES (?,?,?)", (uid, name, state))
        return reply({"confirmed": "Plaza confirmada.", "waiting": "Estás en la lista de espera. Consulta /lista.",
                      "pending": "La solicitud espera la aprobación del personal."}[state])
    if kind == 2 and route in ("lista", "cancelar"):
        row = db.execute("SELECT seq,state FROM signup WHERE uid=?", (uid,)).fetchone()
        if not row:
            return reply("No tienes una inscripción.")
        if route == "lista":
            if row["state"] == "confirmed":
                return reply("Tu plaza está confirmada.")
            if row["state"] == "pending":
                return reply("Tu solicitud sigue pendiente de aprobación.")
            pos = db.execute("SELECT count(*) FROM signup WHERE state='waiting' AND seq<=?", (row["seq"],)).fetchone()[0]
            return reply(f"Posición en lista de espera: {pos}.")
        db.execute("DELETE FROM signup WHERE uid=?", (uid,))
        if row["state"] == "confirmed":
            nxt = db.execute("SELECT uid FROM signup WHERE state='waiting' ORDER BY seq LIMIT 1").fetchone()
            if nxt:
                db.execute("UPDATE signup SET state='confirmed' WHERE uid=?", (nxt["uid"],))
                log(db, now, uid, "signup.promote", nxt["uid"])
                if c.get("notify_promotions"):
                    queue(db, now, "POST /users/@me/channels", {"recipient_id": nxt["uid"]}, effect="promote")
        return reply("Inscripción cancelada.")
    if kind == 2 and route == "soporte":
        if db.execute("SELECT 1 FROM ticket WHERE uid=? AND state<>'closed'", (uid,)).fetchone():
            return reply("Ya tienes un ticket abierto o pendiente.")
        cats = c.get("ticket_categories", {})
        category = options_of(data).get("categoria") or ""
        if category and (not isinstance(category,str) or category not in cats):
            return reply("Categorías: " + (", ".join(sorted(cats)) or "solo general") + ".")
        ticket = db.execute("INSERT INTO ticket(uid,state,updated,category) VALUES (?,'pending',?,?)",
                            (uid,now,category)).lastrowid
        payload = {"name": f"soporte-{ticket}", "type": 0, "topic": f"Ticket #{ticket}",
                   "permission_overwrites": role_grants(c, uid)}
        parent = cats.get(category) or c.get("ticket_parent")
        if parent:
            payload["parent_id"] = parent
        queue(db, now, f"POST /guilds/{c['guild']}/channels", payload, ticket, "open")
        return reply(f"Solicitud de ticket #{ticket} recibida. Aparecerá como un canal privado.")
    if kind == 2 and route in ("asignar", "cerrar-ticket"):
        row = db.execute("SELECT * FROM ticket WHERE channel=? AND state='open'", (e.get("channel_id"),)).fetchone()
        if not row:
            return reply("No hay un ticket abierto en este canal.")
        if route == "asignar":
            db.execute("UPDATE ticket SET staff=?, updated=? WHERE id=?", (uid, now, row["id"]))
            log(db, now, uid, "ticket.assign", row["id"])
            return reply(f"Ticket #{row['id']} asignado.")
        db.execute("UPDATE ticket SET state='closing',updated=? WHERE id=?", (now,row["id"]))
        queue(db, now, f"PATCH /channels/{row['channel']}",
              {"name": f"archivo-{row['id']}", "permission_overwrites": role_grants(c, row["uid"], True)},
              row["id"], "close")
        log(db, now, uid, "ticket.close.request", row["id"])
        return reply("Archivo solicitado; se conserva el historial del canal.")
    if kind == 2 and route in ("anunciar", "editar-aviso", "cancelar-aviso"):
        opts = {x["name"]: x["value"] for x in data.get("options", [])}
        if route in ("editar-aviso", "cancelar-aviso"):
            jid = opts.get("id")
            if type(jid) is not int or jid < 1:
                return reply("ID inválido.")
            if route == "editar-aviso":
                msg = c.get("announcement_prefix", "") + clean(opts.get("mensaje"), 1800)
                payload = json.dumps({"content": msg, "allowed_mentions": NO_MENTIONS}, ensure_ascii=False)
                result = db.execute("UPDATE jobs SET payload=? WHERE id=? AND effect='announce' AND state='queued'", (payload, jid))
                if not result.rowcount:
                    return reply("El aviso no existe o ya no está pendiente.")
                log(db, now, uid, "announcement.edit", jid)
                return reply("Aviso editado.")
            result = db.execute("UPDATE jobs SET state='cancelled' WHERE id=? AND effect='announce' AND state='queued'", (jid,))
            if not result.rowcount:
                return reply("El aviso no existe o ya no está pendiente.")
            log(db, now, uid, "announcement.cancel", jid)
            return reply("Aviso cancelado.")
        delay = opts.get("segundos")
        if type(delay) is not int or not 1 <= delay <= 604800:
            return reply("La espera debe ser de 1 a 604800 segundos.")
        msg = c.get("announcement_prefix", "") + clean(opts.get("mensaje"), 1800)
        jid = queue(db, now + delay, f"POST /channels/{c['announcement_channel']}/messages",
                    {"content": msg, "allowed_mentions": NO_MENTIONS}, effect="announce")
        log(db, now, uid, "announcement.schedule", jid)
        return reply(f"Aviso #{jid} programado.")
    return reply("Interacción no disponible.")


def interaction(path, c, e, now):
    if e.get("application_id") != c["application"]:
        raise ValueError("Unexpected application")
    if e.get("type") == 1:
        return {"type": 1}
    if not snow(e.get("id")):
        raise ValueError("Invalid interaction ID")
    with conn(path) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM responses WHERE deadline<?", (now,))
        cached = db.execute("SELECT payload FROM responses WHERE id=?", (e["id"],)).fetchone()
        if cached:
            return json.loads(cached["payload"])
        lifecycle.expire(db, now, event_notifications(db,c,now))
        db.execute("SAVEPOINT action")
        try:
            response = routing(db, c, e, now)
        except UserRequest as exc:
            db.execute("ROLLBACK TO action")
            response = reply(str(exc))
        except (ValueError, KeyError, TypeError, AttributeError):
            db.execute("ROLLBACK TO action")
            response = reply("No se pudo completar la solicitud. Comprueba los campos o avisa al personal.")
        db.execute("RELEASE action")
        db.execute("INSERT INTO responses VALUES (?,?,?)", (e["id"], now + 900, json.dumps(response, ensure_ascii=False)))
        db.execute("COMMIT")
        return response



class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def discord_request(method, route, payload=None):
    if not re.fullmatch(r"/(?:applications|guilds|channels)/[1-9][0-9]{0,19}(?:/[a-z]+|/[1-9][0-9]{0,19}){0,6}", route) and route != "/users/@me/channels":
        raise ValueError("Invalid Discord API route")
    token = os.environ.get("BOTKIT_DISCORD_TOKEN")
    if not token or len(token) > 512 or any(ch.isspace() for ch in token):
        raise ValueError("Set BOTKIT_DISCORD_TOKEN in the environment")
    body = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(API + route, data=body, method=method,
        headers={"Authorization": "Bot " + token, "Content-Type": "application/json",
                 "User-Agent": "DiscordBot (https://github.com/MushhX/Ebbloop-Studio-Downloads, 1.3.0)"})
    client = urllib.request.build_opener(NoRedirect())
    try:
        with client.open(req, timeout=8) as response:
            raw = response.read(4194305)
            if len(raw) > 4194304:
                raise ValueError("Discord response too large")
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as error:
        if error.code == 429:
            try:
                data = json.loads(error.read(4096))
            except ValueError:
                data = {}
            return 429, data
        return error.code, {}


def maintain(db, c, now):
    lifecycle.expire(db, now, event_notifications(db,c,now))
    minutes = c.get("reminder_minutes", 0)
    if minutes:
        rows = db.execute("""SELECT id,channel FROM ticket WHERE state='open' AND staff IS NULL
            AND reminded=0 AND updated>0 AND updated<=? ORDER BY updated LIMIT 10""", (now-minutes*60,)).fetchall()
        for row in rows:
            try:
                queue(db, now, f"POST /channels/{row['channel']}/messages",
                      {"content":"Este ticket todavía está sin asignar.", "allowed_mentions":NO_MENTIONS},
                      row["id"], "reminder")
            except ValueError:
                break
            db.execute("UPDATE ticket SET reminded=1 WHERE id=?", (row["id"],))


def process_one(path, now, call=discord_request, config=None):
    from math import ceil, isfinite
    with conn(path) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE jobs SET state='uncertain',due=? WHERE state='sending' AND due<=?", (now,now - 60))
        if config is not None:
            maintain(db,config,now)
        if int(setting(db, "retry_until") or 0) > now or db.execute("SELECT 1 FROM jobs WHERE state='sending'").fetchone():
            db.commit()
            return False
        job = db.execute("SELECT * FROM jobs WHERE state='queued' AND due<=? ORDER BY due,id LIMIT 1", (now,)).fetchone()
        if job is None:
            db.commit()
            return False
        if job["effect"] == "event-offer":
            offer = json.loads(job["payload"])
            if offer["expires"]<=now or not db.execute("""SELECT 1 FROM event_entries
                    WHERE event=? AND uid=? AND state='offered' AND offered_until=?""",
                    (offer["event"],offer["recipient_id"],offer["expires"])).fetchone():
                db.execute("UPDATE jobs SET state='cancelled',due=? WHERE id=?", (now,job["id"]))
                db.commit()
                return True
        if job["effect"] == "reminder" and not db.execute(
                "SELECT 1 FROM ticket WHERE id=? AND state='open' AND staff IS NULL", (job["ticket"],)).fetchone():
            db.execute("UPDATE jobs SET state='cancelled',due=? WHERE id=?", (now,job["id"]))
            db.commit()
            return True
        db.execute("UPDATE jobs SET state='sending', due=? WHERE id=?", (now, job["id"]))
        db.execute("COMMIT")
        method, route = job["route"].split(" ", 1)
        payload = json.loads(job["payload"])
        if job["effect"] in ("announce","reminder"):
            payload["nonce"] = str(job["id"])
            payload["enforce_nonce"] = True
        try:
            started = time.monotonic()
            if job["effect"] == "event-offer":
                status, result = call(method,route,{"recipient_id":payload["recipient_id"]})
            else:
                status, result = call(method, route, payload)
            if job["effect"] in ("promote","event-offer") and 200 <= status < 300:
                channel = result.get("id") if isinstance(result, dict) else None
                if not snow(channel):
                    raise ValueError("Missing DM channel")
                text = (f"Hay una plaza disponible para {payload['event']}. Usa /evento-estado antes de <t:{payload['expires']}:t>."
                        if job["effect"] == "event-offer" else "Se liberó una plaza: tu inscripción está confirmada.")
                status, result = call("POST", f"/channels/{channel}/messages",
                      {"content": text,
                       "allowed_mentions": NO_MENTIONS, "nonce": str(job["id"]), "enforce_nonce": True})
        except (OSError, ValueError):
            status, result = 0, {}
        db.execute("BEGIN IMMEDIATE")
        if status == 429 and job["attempts"] < 7:
            delay = result.get("retry_after", 1) if isinstance(result, dict) else 1
            if type(delay) not in (int, float) or not isfinite(delay) or delay < 0:
                delay = 60
            # Refuse unbounded automatic retries without losing the queued job.
            if delay <= 604800:
                until = now + int(time.monotonic() - started) + max(1, ceil(delay)) + 1
                set_setting(db, "retry_until", until)
                db.execute("UPDATE jobs SET state='queued', due=?, attempts=attempts+1 WHERE id=?", (until, job["id"]))
                db.execute("COMMIT")
                return True
        result_id = result.get("id") if isinstance(result, dict) else None
        if 200 <= status < 300 and (job["effect"] != "open" or snow(result_id)):
            if job["effect"] == "open":
                db.execute("UPDATE ticket SET state='open',channel=?,updated=? WHERE id=?", (result_id,now,job["ticket"]))
            if job["effect"] == "close":
                db.execute("UPDATE ticket SET state='closed',updated=? WHERE id=?", (now,job["ticket"]))
            if job["effect"] == "reopen":
                db.execute("UPDATE ticket SET state='open',updated=?,staff=NULL WHERE id=?", (now,job["ticket"]))
            state = "sent"
        elif not status or status >= 500 or 200 <= status < 300:
            state = "uncertain"  # Never repeat a possibly applied mutation.
        else:
            state = "failed"
            if job["effect"] == "open":
                db.execute("UPDATE ticket SET state='closed',updated=? WHERE id=?", (now,job["ticket"]))
            if job["effect"] == "close":
                db.execute("UPDATE ticket SET state='open',updated=? WHERE id=?", (now,job["ticket"]))
            if job["effect"] == "reopen":
                db.execute("UPDATE ticket SET state='closed',updated=? WHERE id=?", (now,job["ticket"]))
        db.execute("UPDATE jobs SET state=? WHERE id=?", (state, job["id"]))
        db.execute("COMMIT")
        return True


def normalize_command(cmd):
    fields = ("name", "description", "type", "options", "default_member_permissions")
    shape = {k: cmd[k] for k in fields if k in cmd}
    shape.setdefault("type", 1)
    shape.setdefault("options", [])
    if shape.get("default_member_permissions") is None:
        shape.pop("default_member_permissions", None)
    if cmd.get("name_localizations"):
        shape["name_localizations"] = cmd["name_localizations"]
    if cmd.get("description_localizations"):
        shape["description_localizations"] = cmd["description_localizations"]
    return shape


def plan_commands(current, desired):
    live = {cmd["name"]: cmd for cmd in current if cmd.get("type", 1) == 1}
    desired_names = {d["name"] for d in desired}
    creates, changes, clashes = [], [], []
    for cmd in desired:
        match = live.get(cmd["name"])
        if match is None:
            creates.append(cmd)
        elif normalize_command(match) != normalize_command(cmd):
            if match.get("name_localizations") or match.get("description_localizations"):
                clashes.append(cmd["name"])
            else:
                changes.append((match["id"], cmd))
    untouched = [name for name in live if name not in desired_names]
    return creates, changes, sorted(untouched), sorted(clashes)


def sync(c, apply=False):
    base = f"/applications/{c['application']}/guilds/{c['guild']}/commands"
    status, current = discord_request("GET", base)
    if status != 200 or not isinstance(current, list):
        raise ValueError(f"Could not list guild commands, HTTP {status}")
    creates, changes, untouched, clashes = plan_commands(current, manifest(c["profile"]))
    preview = {"add": [x["name"] for x in creates], "edit": [x[1]["name"] for x in changes],
               "unchanged_unmanaged": untouched, "requires_manual_review": clashes, "delete": []}
    print(json.dumps(preview, ensure_ascii=False))
    if not apply:
        return
    for cmd in creates:
        status, _ = discord_request("POST", base, cmd)
        if status not in (200, 201):
            raise ValueError(f"Create stopped at {cmd['name']}, HTTP {status}; rerun preview")
    for cid, cmd in changes:
        if not snow(cid):
            raise ValueError("Invalid command ID in Discord response")
        patch = {**cmd}
        patch.pop("type", None)
        status, _ = discord_request("PATCH", base + "/" + cid, patch)
        if status != 200:
            raise ValueError(f"Update stopped at {cmd['name']}, HTTP {status}; rerun preview")


def verifier(key_hex):
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    if not re.fullmatch(r"[a-fA-F0-9]{64}", key_hex):
        raise ValueError("Expected the Discord public key (64 hex digits)")
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(key_hex))

    def verify(signature, timestamp, body, now):
        if not re.fullmatch(r"[a-fA-F0-9]{128}", signature) or not re.fullmatch(r"[0-9]{1,12}", timestamp):
            return False
        if abs(now - int(timestamp)) > 300:
            return False
        try:
            key.verify(bytes.fromhex(signature), timestamp.encode("ascii") + body)
            return True
        except InvalidSignature:
            return False
    return verify


def http_server(path, c, port, verify):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            self.request.settimeout(4)
            super().setup()

        def log_message(self, *_):
            pass  # Never log headers, bodies, or request targets.

        def do_POST(self):
            if self.path != "/interactions":
                self.send_error(404)
                return
            sizes = self.headers.get_all("Content-Length", [])
            if len(sizes) != 1 or not re.fullmatch(r"[0-9]{1,6}", sizes[0]) or self.headers.get("Transfer-Encoding"):
                self.send_error(400)
                return
            length = int(sizes[0])
            if not 0 < length <= MAX_BODY:
                self.send_error(413)
                return
            body = self.rfile.read(length)
            now = int(time.time())
            if not verify(self.headers.get("X-Signature-Ed25519", ""), self.headers.get("X-Signature-Timestamp", ""), body, now):
                self.send_error(401)
                return
            try:
                event = json.loads(body)
                if event == {"type": 1}:
                    result = {"type": 1}
                else:
                    result = interaction(path, c, event, now)
            except (ValueError, AttributeError, RecursionError):
                self.send_error(400)
                return
            except sqlite3.Error:
                self.send_error(503)
                return
            payload = json.dumps(result, ensure_ascii=False).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

    return HTTPServer(("127.0.0.1", port), Handler)


def serve(path, c, port, verify):
    with http_server(path, c, port, verify) as server:
        server.serve_forever()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("botkit.json"))
    parser.add_argument("--db", type=Path, default=Path("botkit.sqlite3"))
    subs = parser.add_subparsers(dest="action", required=True)
    sv = subs.add_parser("serve")
    sv.add_argument("--port", type=int, default=8789)
    wk = subs.add_parser("worker")
    wk.add_argument("--once", action="store_true")
    sy = subs.add_parser("sync")
    sy.add_argument("--apply", action="store_true")
    subs.add_parser("manifest")
    subs.add_parser("replay", help="Read synthetic interactions on stdin and return response NDJSON")
    subs.add_parser("status", help="Print job counts without printing message contents")
    ec = subs.add_parser("export-event")
    ec.add_argument("event"); ec.add_argument("out",type=Path)
    rt = subs.add_parser("retain")
    rt.add_argument("--days",type=int,required=True); rt.add_argument("--apply",action="store_true")
    args = parser.parse_args()
    c = config(args.config)
    if args.action == "manifest":
        print(json.dumps(manifest(c["profile"]), ensure_ascii=False, indent=2))
        return
    if args.action == "sync":
        sync(c, args.apply)
        return
    init_db(args.db)
    with conn(args.db) as db:
        db.execute("BEGIN IMMEDIATE")
        scope = c["application"] + ":" + c["guild"]
        if setting(db, "scope") not in (scope, None):
            raise ValueError("SQLite database belongs to another bot or guild")
        set_setting(db, "scope", scope)
        db.execute("COMMIT")
    if args.action == "serve":
        serve(args.db, c, args.port, verifier(c.get("public_key", "")))
    elif args.action == "worker":
        if not os.environ.get("BOTKIT_DISCORD_TOKEN"):
            raise ValueError("Set BOTKIT_DISCORD_TOKEN before starting the sender")
        while True:
            ran = process_one(args.db, int(time.time()), config=c)
            if args.once:
                break
            if not ran:
                time.sleep(1)
    elif args.action == "export-event":
        with conn(args.db) as db:
            lifecycle.export_event(db,args.event,args.out)
    elif args.action == "retain":
        days = lifecycle.int_in(args.days,7,3650)
        with conn(args.db) as db:
            print(json.dumps(lifecycle.retain(db,int(time.time())-days*86400,args.apply)))
    elif args.action == "status":
        with conn(args.db) as db:
            print(json.dumps(dict(db.execute("SELECT state,count(*) FROM jobs GROUP BY state").fetchall())))
    else:
        import sys
        for line in sys.stdin.buffer:
            if len(line) > MAX_BODY:
                raise ValueError("Replay event too large")
            print(json.dumps(interaction(args.db, c, json.loads(line), int(time.time())), ensure_ascii=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as error:
        raise SystemExit(str(error))
