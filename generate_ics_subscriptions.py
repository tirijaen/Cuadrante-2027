"""
Genera un calendario iCalendar (.ics) por trabajador en calendarios/<Trabajador>.ics
para SUSCRIPCIÓN (webcal://) desde el iPhone, Mac, Google Calendar u Outlook.

- Cada suscripción aparece como un calendario propio ("Cuadrante 2027 - <Trabajador>"),
  separado de los calendarios personales, y se actualiza solo al publicar en GitHub Pages.
- UID estable por trabajador y fecha: si cambia un turno, el evento se actualiza en lugar de duplicarse.
- Lee los datos ya exportados en js/cuadrante_data.js (turnos, festivos y vacaciones).

Uso: python generate_ics_subscriptions.py   (también lo ejecuta export_v3_deliverables.py)
"""
import datetime, json, os, re

OUT_DIR = "calendarios"
TZID = "Europe/Madrid"
VTIMEZONE = [
    "BEGIN:VTIMEZONE", f"TZID:{TZID}", f"X-LIC-LOCATION:{TZID}",
    "BEGIN:DAYLIGHT", "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST",
    "DTSTART:19700329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU", "END:DAYLIGHT",
    "BEGIN:STANDARD", "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET",
    "DTSTART:19701025T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU", "END:STANDARD",
    "END:VTIMEZONE",
]
SHIFTS = {"M": ("🌅 Mañana", "07:00", "15:00"), "T": ("☀️ Tarde", "15:00", "23:00"), "N": ("🌙 Noche", "23:00", "07:00")}


def slug(name):
    """Nombre de archivo seguro; debe coincidir con workerSlug() de js/calendar_export.js."""
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")


def esc(text):
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    """Pliega líneas a 75 octetos (RFC 5545) sin partir caracteres UTF-8."""
    out, cur, size = [], "", 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        if size + b > (75 if not out else 74):
            out.append(cur); cur, size = ch, b
        else:
            cur += ch; size += b
    out.append(cur)
    return "\r\n ".join(out)


def load_data(path="js/cuadrante_data.js"):
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"window\.CUADRANTE_DATA\s*=\s*(\{.*\});\s*$", txt, re.DOTALL)
    return json.loads(m.group(1))


def build_calendar(data, w_idx, stamp):
    name = data["workers"][w_idx]
    meta = next((m for m in data.get("workersMeta", []) if m.get("name") == name), {}) or {}
    vacs = meta.get("vacations") or []
    sl = slug(name)
    lines = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Cuadrante 2027 Andujar//Suscripcion//ES",
        "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        f"X-WR-CALNAME:{esc('Cuadrante 2027 - ' + name)}",
        f"X-WR-CALDESC:{esc('Turnos oficiales 2027 de ' + name + ' (Andújar). Se actualiza automáticamente.')}",
        f"X-WR-TIMEZONE:{TZID}",
        "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H",
    ] + VTIMEZONE
    for i, ds in enumerate(data["dates"]):
        d = datetime.date.fromisoformat(ds)
        code = (data["matrix_dot"][w_idx][i] or "").strip()
        ymd = ds.replace("-", "")
        if not code:
            if any(p["month"] == d.month and p["start"] <= d.day <= p["end"] for p in vacs):
                nxt = (d + datetime.timedelta(days=1)).strftime("%Y%m%d")
                lines += ["BEGIN:VEVENT", f"UID:cuadrante2027-{sl}-{ymd}@andujar.cuadrante", f"DTSTAMP:{stamp}",
                          f"DTSTART;VALUE=DATE:{ymd}", f"DTEND;VALUE=DATE:{nxt}",
                          f"SUMMARY:{esc('🏖️ Vacaciones')}", "TRANSP:TRANSPARENT", "STATUS:CONFIRMED", "END:VEVENT"]
            continue
        base = code.replace(".", "")
        if base not in SHIFTS:
            continue
        label, t0, t1 = SHIFTS[base]
        fest = "." in code
        end_d = d + datetime.timedelta(days=1) if base == "N" else d
        hol = data.get("holidays", {}).get(ds)
        summary = f"{label} ({t0}-{t1}){' · Festivo' if fest else ''}"
        desc = f"Cuadrante 2027 Andújar\nTrabajador: {name}\nHorario: {t0} a {t1}" + (f"\nFestivo: {hol}" if hol else "")
        lines += ["BEGIN:VEVENT", f"UID:cuadrante2027-{sl}-{ymd}@andujar.cuadrante", f"DTSTAMP:{stamp}",
                  f"DTSTART;TZID={TZID}:{ymd}T{t0.replace(':', '')}00",
                  f"DTEND;TZID={TZID}:{end_d.strftime('%Y%m%d')}T{t1.replace(':', '')}00",
                  f"SUMMARY:{esc(summary)}", f"DESCRIPTION:{esc(desc)}", "LOCATION:Andújar", "STATUS:CONFIRMED",
                  "BEGIN:VALARM", "ACTION:DISPLAY", f"DESCRIPTION:{esc('Entrada a turno ' + t0)}", "TRIGGER:-PT90M", "END:VALARM",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


def main():
    data = load_data()
    os.makedirs(OUT_DIR, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    strip = lambda t: re.sub(r"DTSTAMP:\d{8}T\d{6}Z", "", t)
    changed = []
    for w_idx, name in enumerate(data["workers"]):
        path = os.path.join(OUT_DIR, slug(name) + ".ics")
        new = build_calendar(data, w_idx, stamp)
        old = open(path, encoding="utf-8", newline="").read() if os.path.exists(path) else None
        if old is None or strip(old) != strip(new):  # sólo se reescribe si cambian los turnos
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            changed.append(name)
    print(f"Calendarios de suscripción en {OUT_DIR}/: {len(changed)} actualizados" + (f" ({', '.join(changed)})" if changed else ""))


if __name__ == "__main__":
    main()
