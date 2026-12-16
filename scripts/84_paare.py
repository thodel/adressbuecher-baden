"""84_paare.py — dieselbe Person 1900 und 1910, als Paare für «Vernetzte Schweiz».

    python scripts/84_paare.py        # nach 81_baende.py und 83_geprueft.py

Vernetzte Schweiz bündelt Einträge nur über höchstens fünf Jahre; zwischen den Badener Bänden liegen zehn. Dieses Skript
wählt aus web/baende.csv die Paare aus, die auch über zehn Jahre tragen, und schreibt data/csv/33_paare.csv:

- beide Einträge stehen im Einwohnerverzeichnis derselben Gemeinde und sind gegenseitig der beste Treffer,
- der Vorname passt, und dazu stimmt der **Beruf** oder der **Allianzname**. Vorname und Strasse allein genügen nicht:
  «Laube, Joseph, Bäckermeister, Bruggerstrasse» und «Laube, Joseph, Seminarist, Bruggerstr. 55» sind zwei Personen.

Dazu kommen die Paare einer am HLS-Artikel geprüften Person (10_authority_links.csv).
Stichprobe am Text der Einträge (16.12.2026): siehe README.
"""
from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from pathlib import Path

CSV_DIR = Path("data/csv")
OUT = CSV_DIR / "33_paare.csv"
WIDOW = re.compile(r"\b(Wwe|Ww|Witwe)\b", re.I)
FIELDS = ["entry_id", "other_id", "tier", "evidence"]


def mutual(rows: list[dict]) -> dict[tuple[str, str], dict]:
    best = {r["entry_id"]: r for r in rows if "-einwohner-" in r["entry_id"] and "-einwohner-" in r["other_id"]}
    return {(a, r["other_id"]): r for a, r in best.items()
            if a < r["other_id"] and best.get(r["other_id"], {}).get("other_id") == a}


def keeps(r: dict, text_a: str, text_b: str) -> bool:
    if bool(WIDOW.search(text_a)) != bool(WIDOW.search(text_b)):
        return False  # «Gottlieb, Schneider» und «Gottlieb, Wwe., Schneiderin»: seine Witwe
    ev = r["evidence"].split(";")
    return r["tier"] in ("sicher", "wahrscheinlich") and ev[0].startswith("vorname") and bool({"beruf", "allianz"} & set(ev))


def reviewed(links: list[dict]) -> set[tuple[str, str]]:
    """Je geprüfte Person der erste Einwohner-Eintrag jedes Bandes, mit dem des nächsten Bandes verbunden."""
    by = defaultdict(dict)
    for r in sorted(links, key=lambda r: r["entry_id"]):
        if r["hls_check"].startswith("bestätigt") and r["kind"] == "einwohner":
            by[r["qid"]].setdefault(r["volume"], r["entry_id"])
    out = set()
    for vols in by.values():
        ids = [vols[v] for v in sorted(vols)]
        out |= set(zip(ids, ids[1:]))
    return out


def main() -> None:
    def read(p):
        return list(csv.DictReader(Path(p).open(encoding="utf-8")))
    text = {r["entry_id"]: r["text"] for r in read(CSV_DIR / "04_entries.csv")}
    out = {k: {"entry_id": k[0], "other_id": k[1], "tier": r["tier"], "evidence": r["evidence"]}
           for k, r in mutual(read("web/baende.csv")).items() if keeps(r, text[k[0]], text[k[1]])}
    hls = reviewed(read(CSV_DIR / "10_authority_links.csv"))
    for a, b in hls:
        out[(a, b)] = {"entry_id": a, "other_id": b, "tier": "sicher", "evidence": "person geprüft"}
    for side in (0, 1):  # ein Eintrag steht höchstens in einem Paar
        twice = [k for k, n in Counter(k[side] for k in out).items() if n > 1]
        if twice:
            raise SystemExit(f"mehrfach gepaart: {twice}")
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out[k] for k in sorted(out))
    print(len(out), "Paare:", dict(Counter(r["tier"] for r in out.values())), "· davon geprüfte Personen:", len(hls))


if __name__ == "__main__":
    main()
