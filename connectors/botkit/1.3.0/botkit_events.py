"""Durable named-event lifecycle and exports for the optional BotKit connector."""
import csv
import re
from contextlib import contextmanager

DDL = """
CREATE TABLE IF NOT EXISTS events (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, capacity INTEGER NOT NULL,
 starts_at INTEGER NOT NULL, checkin_seconds INTEGER NOT NULL, offer_seconds INTEGER NOT NULL,
 archived_at INTEGER
);
CREATE TABLE IF NOT EXISTS event_entries (
 seq INTEGER PRIMARY KEY AUTOINCREMENT, event TEXT NOT NULL REFERENCES events(id) ON DELETE CASCADE,
 uid TEXT NOT NULL, name TEXT NOT NULL, state TEXT NOT NULL,
 offered_until INTEGER, checked_at INTEGER, UNIQUE(event,uid)
);
CREATE INDEX IF NOT EXISTS event_wait ON event_entries(event,state,seq);
CREATE INDEX IF NOT EXISTS event_offers ON event_entries(state,offered_until);
"""


def event_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,31}", value):
        raise ValueError("Identificador de evento inválido.")
    return value


def int_in(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Se esperaba un número de {low} a {high}.")
    return value


def get_event(db, value, *, archive=False):
    row = db.execute("SELECT * FROM events WHERE id=?", (event_id(value),)).fetchone()
    if not row or (not archive and row["archived_at"] is not None):
        raise ValueError("No hay un evento activo con ese identificador.")
    return row


def active_slots(db, event):
    return db.execute("SELECT count(*) FROM event_entries WHERE event=? AND state IN ('confirmed','offered')",
                      (event["id"],)).fetchone()[0]


def fill_offers(db, event, now, notify):
    if event["archived_at"] is not None or now >= event["starts_at"]:
        return
    capacity = event["capacity"] - active_slots(db, event)
    if capacity <= 0:
        return
    rows = db.execute("SELECT uid FROM event_entries WHERE event=? AND state='waiting' ORDER BY seq LIMIT ?",
                      (event["id"], capacity)).fetchall()
    until = min(event["starts_at"], now + event["offer_seconds"])
    for row in rows:
        db.execute("UPDATE event_entries SET state='offered', offered_until=? WHERE event=? AND uid=?",
                   (until, event["id"], row["uid"]))
        notify(row["uid"], event["id"], until)


def expire(db, now, notify):
    affected = db.execute("SELECT DISTINCT event FROM event_entries WHERE state='offered' AND offered_until<=?",
                          (now,)).fetchall()
    db.execute("UPDATE event_entries SET state='expired', offered_until=NULL WHERE state='offered' AND offered_until<=?",
               (now,))
    for row in affected:
        fill_offers(db, get_event(db, row["event"], archive=True), now, notify)


def join(db, event, uid, name, now, notify):
    if now >= event["starts_at"]:
        raise ValueError("Este evento ya ha empezado.")
    fill_offers(db, event, now, notify)
    prior = db.execute("SELECT state FROM event_entries WHERE event=? AND uid=?", (event["id"], uid)).fetchone()
    if prior and prior[0] != "expired":
        return prior[0]
    if prior:
        db.execute("DELETE FROM event_entries WHERE event=? AND uid=?", (event["id"], uid))
    if db.execute("SELECT count(*) FROM event_entries WHERE event=?", (event["id"],)).fetchone()[0] >= 10000:
        raise ValueError("Se alcanzó el límite de inscripciones.")
    state = "confirmed" if active_slots(db, event) < event["capacity"] else "waiting"
    db.execute("INSERT INTO event_entries(event,uid,name,state) VALUES (?,?,?,?)", (event["id"], uid, name, state))
    return state


def cancel(db, event, uid, now, notify):
    if now >= event["starts_at"]:
        raise ValueError("Este evento ya ha empezado.")
    deleted = db.execute("DELETE FROM event_entries WHERE event=? AND uid=? AND state<>'expired'",
                         (event["id"], uid)).rowcount
    if deleted:
        fill_offers(db, event, now, notify)
    return bool(deleted)


def accept(db, event, uid, now):
    return bool(db.execute("""UPDATE event_entries SET state='confirmed', offered_until=NULL
        WHERE event=? AND uid=? AND state='offered' AND offered_until>?""", (event["id"], uid, now)).rowcount)


def check_in(db, event, uid, now):
    if not event["starts_at"] - event["checkin_seconds"] <= now < event["starts_at"]:
        raise ValueError("El check-in no está abierto ahora.")
    return bool(db.execute("""UPDATE event_entries SET checked_at=coalesce(checked_at,?)
        WHERE event=? AND uid=? AND state='confirmed'""", (now, event["id"], uid)).rowcount)


def csv_cell(text):
    v = str(text)
    return "'" + v if v.lstrip().startswith(("=", "+", "-", "@")) or v.startswith(("\r", "\n", "\t")) else v


def export_event(db, value, out):
    event = get_event(db, value, archive=True)
    records = db.execute("""SELECT name,state,checked_at FROM event_entries
        WHERE event=? ORDER BY seq""", (event["id"],))
    with open(out, "x", newline="", encoding="utf-8-sig") as file:
        w = csv.writer(file)
        w.writerow(("minecraft_name", "status", "checked_at_unix"))
        for row in records:
            w.writerow((csv_cell(row["name"]), row["state"], row["checked_at"] or ""))


@contextmanager
def tx(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.rollback()
        raise
    else:
        db.commit()


def retain(db, cutoff, apply=False):
    where = "archived_at IS NOT NULL AND archived_at<=?"
    with tx(db):
        count = db.execute("SELECT count(*) FROM events WHERE " + where, (cutoff,)).fetchone()[0]
        entries = db.execute("""SELECT count(*) FROM event_entries WHERE event IN
            (SELECT id FROM events WHERE """ + where + ")", (cutoff,)).fetchone()[0]
        audit = db.execute("SELECT count(*) FROM audit WHERE at<=?", (cutoff,)).fetchone()[0]
        completed = db.execute("SELECT count(*) FROM jobs WHERE due<=? AND state IN ('sent','cancelled','failed','reviewed')",
                               (cutoff,)).fetchone()[0]
        tickets = db.execute("SELECT count(*) FROM ticket WHERE state='closed' AND updated>0 AND updated<=?",
                             (cutoff,)).fetchone()[0]
        if apply:
            db.execute("DELETE FROM events WHERE " + where, (cutoff,))
            db.execute("DELETE FROM audit WHERE at<=?", (cutoff,))
            db.execute("DELETE FROM jobs WHERE due<=? AND state IN ('sent','cancelled','failed','reviewed')", (cutoff,))
            db.execute("DELETE FROM ticket WHERE state='closed' AND updated>0 AND updated<=?", (cutoff,))
    return {"events": count, "signups": entries, "audit": audit, "jobs": completed, "closed_tickets": tickets,
            "applied": apply}
