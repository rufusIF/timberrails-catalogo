#!/usr/bin/env python3
"""Controllo del catalogo dei set di TimberRails (stesse regole di SetCatalog nell'app).

    python3 check.py catalog-v1.json

Esce con 1 se il file o un set verrebbe scartato dall'app. Il controllo completo (prova che i
pezzi chiudano un giro) è `solver-cli catalog check` nel repo dell'app.
"""
import json
import re
import sys

SCHEMA = 1
MAX_BYTES = 256 * 1024
MAX_SETS = 500
MAX_COUNT = 200
MAX_TEXT = 80
ID = re.compile(r"^r-[a-z0-9][a-z0-9-]{0,39}$")
CODE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .-]{0,19}$")
BRANDS = {"BRIO", "IKEA", "LUPILU"}

# gli id dei set scritti nell'app: un set scaricato non può riusarli
BASE_SETS = {
    "exp11", "exp16", "exp36099", "exp33307", "pack50", "deluxe36030", "safari", "redtrain", "anniv65",
    "station", "farm", "switching", "christmas", "steam", "pullback", "cargo", "railwaydeluxe",
    "mountain", "dino", "spiral", "layout", "lillabo20", "lillabo45",
    "lupilu19", "lupilu27", "lupilu42",
}

# i pezzi che l'app conosce (BrioCompatibleCatalog.known); un test nel repo dell'app li tiene allineati
KNOWN_PIECES = {
    "S54", "S72", "S108", "S144", "S216", "C182", "C90", "RAMP216", "RAMP216D", "SW144", "X116",
    "BUF40", "S54MM", "S54FF", "S108MM", "S108FF", "S144MM", "S144FF", "RAMP216MM", "C182D", "C90D",
    "SWP150", "SWP144", "SWP3", "X108", "X45", "XC182", "SW3", "K216", "D216", "SW108", "SWY90",
    "SW5", "BUF40M", "T216", "X216", "END54", "END54M", "SW144M", "SW3M", "SWP150M", "SWY90M", "SW108M", "T216F",
    "C182U", "C182U14", "C182U16", "C182U17", "C182DN", "C182DN14", "C182DN16", "C182DN17", "BRG432",
}


def texts(obj, required):
    if not isinstance(obj, dict):
        return False
    values = []
    for key in ("it", "en"):
        if key in obj:
            if not isinstance(obj[key], str):
                return False
            values.append(obj[key])
    if any(len(v) > MAX_TEXT for v in values):
        return False
    return not required or any(v.strip() for v in values)


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def problem(s, revision, taken):
    sid = s.get("id")
    if not isinstance(sid, str):
        return "manca id"
    if not ID.match(sid):
        return "id non valido (serve r- e poi lettere minuscole, cifre, trattini)"
    if sid in BASE_SETS:
        return "id già nella base"
    if sid in taken:
        return "id ripetuto"
    if s.get("brand") not in BRANDS:
        return "marca sconosciuta: %s" % s.get("brand")
    if not texts(s.get("name"), True):
        return "name: serve almeno un testo, al massimo %d caratteri" % MAX_TEXT
    if s.get("note") is not None and not texts(s["note"], False):
        return "note non valida"
    pieces = s.get("pieces")
    if not isinstance(pieces, dict) or not pieces:
        return "manca pieces"
    for pid, n in pieces.items():
        if pid not in KNOWN_PIECES:
            return "pezzo sconosciuto: %s (serve una nuova versione dell'app)" % pid
        if not is_int(n) or not 1 <= n <= MAX_COUNT:
            return "quantità non valida per %s: %r" % (pid, n)
    if "added" in s and (not is_int(s["added"]) or not 1 <= s["added"] <= revision):
        return "added deve stare tra 1 e revision"
    if "minApp" in s and not is_int(s["minApp"]):
        return "minApp non valido"
    if "hidden" in s and not isinstance(s["hidden"], bool):
        return "hidden non valido"
    if "code" in s and not (isinstance(s["code"], str) and CODE.match(s["code"])):
        return "code non valido (lettere, cifre, spazi, punti, trattini; al massimo 20)"
    return None


def main(path):
    raw = open(path, "rb").read()
    if len(raw) > MAX_BYTES:
        print("file scartato: troppo grande")
        return 1
    try:
        root = json.loads(raw.decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print("file scartato: JSON non valido: %s" % e)
        return 1
    if not isinstance(root, dict) or root.get("schema") != SCHEMA:
        print("file scartato: schema mancante o diverso da %d" % SCHEMA)
        return 1
    revision = root.get("revision")
    if not is_int(revision) or revision < 0:
        print("file scartato: revision mancante o negativa")
        return 1
    sets = root.get("sets")
    if not isinstance(sets, list) or len(sets) > MAX_SETS:
        print("file scartato: sets mancante o troppo lungo")
        return 1
    bad = 0
    taken = set()
    for i, s in enumerate(sets):
        if not isinstance(s, dict):
            print("NO  #%d: non è un oggetto" % (i + 1))
            bad += 1
            continue
        why = problem(s, revision, taken)
        if why:
            print("NO  %s: %s" % (s.get("id", "#%d" % (i + 1)), why))
            bad += 1
        else:
            taken.add(s["id"])
            print("ok  %s %s" % (s["id"], s["name"].get("it") or s["name"].get("en")))
    print("revisione %d: %d set validi, %d scartati" % (revision, len(taken), bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "catalog-v1.json"))
