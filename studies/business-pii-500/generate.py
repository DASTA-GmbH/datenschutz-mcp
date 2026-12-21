"""Generate 250 pairs. Each span is marked during construction, never by a detector."""

import json
from pathlib import Path
from string import Formatter

BODIES = {
    "einkauf": [
        "Anfrage {ref}\nBitte bieten Sie {n} Sätze Dichtungen an. Bleibt der Preis bis zum {d} gültig?",
        "Bestellung {ref} vom {d}\nDie letzten {n} Positionen sollen erst nach dem Umbau eintreffen.",
        "Lieferplan {ref}\nKönnen Sie bis zum {d} eine Teilmenge von {n} Stück vorziehen?",
        "Im Angebot {ref} fehlen die Verpackungskosten für {n} Paletten. Wir entscheiden am {d}.",
        "Vorgang {ref} | {d}\nWir benötigen {n} Stück in Edelstahl. Die alte Zeichnung ist hinfällig.",
        "Für Los {ref} fehlen {n} Prüfprotokolle. Bitte bis {d} nachreichen.",
        "Preisabgleich {ref}\nAb {d} gilt die neue Staffel. Wie viel kosten dann {n} Meter Leitung?",
        "Rahmenvertrag {ref}\nWir rufen am {d} weitere {n} Kartons ab. Sind Leerbehälter zu tauschen?",
        "Angebotsfrist für {ref} ist der {d}. Bitte kalkulieren Sie mit {n} Stunden Montagezeit.",
        "Storno zu {ref}\nBitte streichen Sie die {n} Zusatzteile aus dem Auftrag vom {d}.",
    ],
    "service": [
        "Fall {ref}\nSeit dem {d} melden {n} Geräte den Fehler E48. Bitte senden Sie eine Prüfanleitung.",
        "Wartungsauftrag {ref}\nDer Filter wurde am {d} getauscht. Nach {n} Stunden blinkt die Anzeige wieder.",
        "Rückfrage {ref} vom {d}\nIst der Anlaufstrom von {n} Ampere noch im zulässigen Bereich?",
        "Ticket {ref}\nSeit dem Update am {d} fehlen {n} Einträge im Journal. Der Export ist vollständig.",
        "Einsatz {ref} | {d}\nBei {n} Ventilen schließt die Klappe zu spät. Bitte Ersatz einplanen.",
        "Prüfstand {ref}\nAm {d} brach die Verbindung nach {n} Sekunden ab. Der Neustart half nur kurz.",
        "Reklamation {ref}\nDie Maschine vom {d} erzeugt pro Stunde {n} Fehlteile. Woran kann das liegen?",
        "Servicebericht {ref}\nDie Anlage ist seit dem {d} wieder in Betrieb. Offen sind {n} Kalibrierungen.",
        "Fernwartung zu {ref} am {d} möglich? Wir haben ein Fenster von {n} Minuten.",
        "Garantieanfrage {ref}\nVon den am {d} gelieferten Akkus lassen sich {n} nicht mehr laden.",
    ],
    "logistik": [
        "Sendung {ref}\nFür den {d} sind {n} Kartons angekündigt. Bitte Tor 4 nutzen.",
        "Wareneingang {ref} am {d}\nAuf dem Lieferschein stehen {n} Kisten mehr als auf der Rampe.",
        "Retourenschein {ref}\nWir stellen {n} Behälter am {d} zur Abholung bereit.",
        "Tour {ref} | {d}\nFür den zweiten Stopp fehlen {n} Stellplätze. Bitte die Route prüfen.",
        "Inventur, Platz {ref}\nAm {d} wurden {n} Rollen doppelt gezählt. Der Bestand ist zu berichtigen.",
        "Paket {ref} ist seit {d} unterwegs. Es enthält {n} Messfühler für die Montage.",
        "Umpacken zu {ref}\nVon der Lieferung am {d} müssen {n} Teile neu etikettiert werden.",
        "Versandauftrag {ref}\nBitte bis {d} klären, ob {n} Euro Zuschlag für die Inselzustellung anfallen.",
        "Packliste {ref} vom {d}\nDie {n} Beutel mit Schrauben liegen unter dem Zwischenboden.",
        "Einlagerung {ref}\nDie Kühlzone wird ab {d} für {n} Stunden gesperrt. Bitte umlagern.",
    ],
    "buchhaltung": [
        "Rechnung {ref} vom {d}\nDie Fracht wurde zweimal berechnet. Es geht um {n} Euro netto.",
        "Gutschrift {ref}\nFür {n} zurückgegebene Teile fehlt die Zuordnung zum Beleg vom {d}.",
        "Zahlungslauf am {d}\nBeleg {ref} bleibt wegen einer Abweichung von {n} Cent gesperrt.",
        "Mahnung {ref}\nDer offene Betrag von {n} Euro wurde am {d} bereits überwiesen.",
        "Kostenstelle {ref} | {d}\nBitte die {n} Stunden für die Reparatur getrennt ausweisen.",
        "Zuordnung unklar für Buchung {ref}. Welche der {n} Positionen vom {d} betrifft die Korrektur?",
        "Anzahlung {ref} vom {d}\nIn der Schlussrechnung fehlen {n} Euro aus der ersten Rate.",
        "Monatsabschluss zu {ref}\nFür {n} Buchungen fehlen Belege. Bitte bis zum {d} ergänzen.",
        "Skontofrist für Rechnung {ref} endet am {d}. Sind die {n} Euro Abzug vereinbart?",
        "Abrechnung {ref}\nSeit dem {d} sind {n} Belege im falschen Stapel. Bitte die Zuordnung prüfen.",
    ],
    "projekt": [
        "Protokoll {ref} | {d}\nDas Team hat {n} Testfälle ergänzt. Die Freigabe steht aus.",
        "Abnahme zu {ref}\nVor dem Termin am {d} sind noch {n} Fehler zu klären.",
        "Testlauf {ref} vom {d}\nBei {n} Zeilen fehlt die Einheit. Die Schnittstelle hat sie abgewiesen.",
        "Umstellung {ref}\nAb dem {d} müssen {n} Berichte im neuen Format vorliegen.",
        "Schulung {ref} am {d}\nBitte für {n} Arbeitsplätze die Beispieldaten vorbereiten.",
        "Änderung {ref}\nDie Prüfung vom {d} hat {n} Unterschiede zur alten Version ergeben.",
        "Ressourcenplan {ref}\nFür den Start am {d} werden zusätzlich {n} Stunden benötigt.",
        "Zwischenstand {ref}\nBis zum {d} wollen wir {n} weitere Vorlagen übertragen. Gibt es Einwände?",
        "Freigabeantrag {ref}\nAm {d} wurden {n} Bauteile bemustert. Die Messwerte liegen bei.",
        "Übergabe {ref} vom {d}\nDie Checkliste umfasst {n} Punkte. Die letzte Version ersetzt alle Entwürfe.",
    ],
}
FIRST = [
    "Mira",
    "Jörg",
    "Ines",
    "Yusuf",
    "Marie-Luise",
    "Işık",
    "Jasmin",
    "Elif",
    "Max",
    "Anna-Lena",
    "Søren",
    "Leo",
    "Tanja",
    "Björn",
    "Nur",
    "Leïla",
    "Jan",
    "Kim",
    "André",
    "Lara",
]
LAST = [
    "Beispiel",
    "Muster",
    "Mühlengrund",
    "Testmann",
    "Feldbogen",
    "Nordacker",
    "Sommerfeld",
    "von",
    "Wiesen",
    "Kirsch-Berg",
    "Südhain",
]
# The Bundesnetzagentur reserves these five geographic ranges for fictional numbers.
LINES = [
    ("30", "23125"),
    ("69", "90009"),
    ("40", "66969"),
    ("221", "4710"),
    ("89", "99998"),
]
PROFILES = ["NE", "NT", "ET", "NET", ""]
FREE = {
    "NE": [
        "Bitte senden Sie {N} eine Kopie an {E}.",
        "{N} wartet unter {E} auf Ihre Rückmeldung.",
    ],
    "NT": [
        "Rufen Sie bei Fragen bitte {N} unter {T} an.",
        "{N} ist heute unter {T} erreichbar.",
    ],
    "ET": [
        "Bitte schreiben Sie an {E} oder rufen Sie unter {T} an.",
        "Sie erreichen uns unter {T}, schriftlich unter {E}.",
    ],
    "NET": [
        "Bei Fragen hilft {N} per Mail an {E} oder telefonisch unter {T}.",
        "Bitte melden Sie sich bei {N} unter {T}. Eine Kopie geht an {E}.",
    ],
    "": [
        "Bitte nennen Sie im Betreff die Vorgangsnummer.",
        "Für die Rückmeldung reicht die Referenz auf dem Beleg.",
    ],
}
LABEL = {"N": "Kontaktperson", "E": "E-Mail", "T": "Telefon"}
TYPE = {"N": "PERSON", "E": "EMAIL", "T": "PHONE"}


def numbers(i):
    a, b = LINES[(i // 25 + i % 5) % 5]
    c = f"{(137 * i + 43) % 1000:03d}"
    return [
        f"0{a} {b} {c}",
        f"+49 {a} {b}{c}",
        f"0{a}/{b}-{c}",
        f"0{a}{b}{c}",
        f"+49-{a}-{b}-{c}",
    ][(i // 5) % 5]


def generate():
    for g, (group, bodies) in enumerate(BODIES.items()):
        for j, body in enumerate(bodies):
            t = g * 10 + j
            for z, profile in enumerate(PROFILES):
                i = 5 * t + z
                ref = [
                    "BE-" + str(51000 + i),
                    "0" + str(7180000 + i),
                    "Q" + str(i + 100) + "-A",
                    "M/" + str(87400 + i),
                    str(952000 + i),
                ][(t + z) % 5]
                date = f"{1 + (7 * i) % 28:02d}.{1 + i % 12:02d}.2027"
                base = body.format(n=2 + (i * 19) % 47, d=date, ref=ref)
                values = {
                    "N": FIRST[(t + 7 * z) % 20]
                    + " "
                    + LAST[(t // 10 + t + z * 3) % 10],
                    "E": ["post.", "team+", "info-", "fall_", "kontakt."][(t + z) % 5]
                    + str(100 + i)
                    + "@"
                    + ["example.org", "example.com", "example.net"][i % 3],
                    "T": numbers(i),
                }
                for variant in ["fields", "prose"]:
                    tail = (
                        FREE[profile][t % 2]
                        if variant == "prose"
                        else (
                            "\n".join(LABEL[k] + ": {" + k + "}" for k in profile)
                            or "Rückmeldung: mit Vorgangsnummer"
                        )
                    )
                    text = base + "\n"
                    spans = []
                    for lit, key, _, _ in Formatter().parse(tail):
                        text += lit
                        if key:
                            start = len(text)
                            text += values[key]
                            spans.append(
                                {
                                    "kind": TYPE[key],
                                    "start": start,
                                    "end": len(text),
                                    "value": values[key],
                                }
                            )
                    yield {
                        "id": f"DE-{i + 1:03d}-{variant[0]}",
                        "pair": i + 1,
                        "template": t + 1,
                        "group": group,
                        "layout": variant,
                        "text": text,
                        "expected": spans,
                    }


if __name__ == "__main__":
    Path("cases.jsonl").write_text(
        "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in generate()),
        encoding="utf-8",
    )
