# Adressbücher Baden 1900 und 1910

Einträge der Adressbücher von Baden (Aargau), maschinell gelesen. Quelle für
[Vernetzte Schweiz 1860–1914](https://thodel.github.io/vernetzte-schweiz/), wo sie mit den
Telefonbüchern und den anderen Adressbüchern verknüpft werden.

| Band | Seiten | Einwohner | Berufsregister | Gemeinden |
|---|---:|---:|---:|---|
| Adressbuch Baden 1900 inkl. Ennetbaden | 62 | 1 136 | 743 | Baden, Ennetbaden |
| Adressbuch für Stadt und Bezirk Baden 1910 | 212 | 6 534 | 1 754 | Bezirk Baden, 29 Gemeinden |

## Seite

- Suche über alle Bände (Liste, Karte, Facetten Band/Teil/Gemeinde/Strasse/Beruf, Zeitstrahl) mit Seite je Eintrag:
  https://thodel.github.io/adressbuecher-baden/ (`python scripts/89_suche.py --out _site` mit dem gemeinsamen
  `scripts/site_search.py`; im Pages-Bau als letzter Schritt).
- Korrekturmodus: Kontrollseite mit allen Einträgen, Filtern nach Band, Gemeinde, Konfidenz und Hinweis und
  Flagging je Zeile (wie bei [Aarau](https://thodel.github.io/adressbuecher-aarau/) und
  [Basel](https://thodel.github.io/adressbuecher-basel/)): https://thodel.github.io/adressbuecher-baden/korrektur/
- `python scripts/90_seite.py --out web/index.html` baut die Kontrollseite lokal aus `data/csv/`; GitHub Actions
  (`.github/workflows/pages.yml`) baut alles nach `_site/` (Kontrollseite unter `korrektur/`) und veröffentlicht es
  bei jedem Push, der die Daten oder die Skripte ändert. `web/index.html` und `_site/` sind nicht eingecheckt.
- Karte: `python scripts/92_karte.py --out web/karte.html` (Kreise je Gemeinde und Strasse).
- Verknüpfungen in `web/`, mit den Skripten erzeugt und eingecheckt, damit der Bau ohne Netz und ohne
  vernetzte-schweiz läuft:
  - `telefon.csv` (`scripts/80_telefon.py --vs …`): Einträge mit ☎ → PTT-Telefonbuch (gedruckte Nummer + Name,
    sonst Verknüpfung von Vernetzte Schweiz), mit Link auf die Person und das Seitenbild; Commit in `telefon_source.txt`.
  - `baende.csv` (`scripts/81_baende.py`): dieselbe Person im anderen Band. Seit 18.12.2026 prüft `scripts/baende_netz.py` jeden
    Verweis (wie in Zürich, braucht numpy): 658 → 578; `data/csv/33_paare.csv` ist noch aus den alten Verweisen (Vernetzte Schweiz ist darauf gepinnt).
  - `normdaten.csv` (`scripts/82_normdaten.py --vs …`): geprüfte Verknüpfungen (aus `10_authority_links.csv`) und
    ungeprüfte Kandidaten aus HLS und Wikidata; die Stufe sagt, was es ist.
  - `geo/` (`scripts/10_geo.py`): Strassen nach OpenStreetMap (Nominatim, Cache in `geo/nominatim_cache.json`), Gemeinden aus den Telefonbuch-Daten.
  - Je Zeile ausserdem ein Link auf die Siegfriedkarte des Jahres (swisstopo Zeitreise).
- Flags von der Seite: CSV exportieren, `python scripts/91_merge_flags.py <datei.csv>`, committen;
  die Seite zeigt sie danach als «gemeldet».
- Seitenbilder zeigt die Seite keine (siehe Lizenz).

## Dateien

Schema wie [adressbuecher-aarau](https://github.com/thodel/adressbuecher-aarau), dazu die
Spalten `municipality` (Gemeinde zum Stand 1914) und `qa_flags`.

- `data/csv/04_entries.csv`: Einwohnerverzeichnisse.
- `data/csv/04_berufe.csv`: Berufsregister; der Beruf steht in `heading`.
- `data/csv/03_sections.csv`: welche Seiten in welchen Teil gehen, und ab welcher Stelle welche
  Gemeinde gilt.
- `data/csv/00_volumes.csv`: die Bände mit Prüfsumme des PDFs.
- `data/csv/32_hls_check.csv`: Urteile über Personen (bestätigt, plausibel, falsch), jede am HLS-Artikel gelesen, mit Grund.
- `data/csv/10_authority_links.csv`: daraus mit `python scripts/83_geprueft.py --vs …`, die geprüften Verknüpfungen
  mit Wikidata, HLS und GND; «Vernetzte Schweiz» übernimmt sie.
- `data/csv/33_paare.csv`: dieselbe Person 1900 und 1910, mit `python scripts/84_paare.py` aus `web/baende.csv` (Vorname und
  Beruf oder Allianzname stimmen); «Vernetzte Schweiz» bündelt damit über die zehn Jahre. Am 16.12.2026 am Text der
  Einträge durchgesehen, nicht am Seitenbild: von 94 Paaren der Stufe «wahrscheinlich» war eines falsch (Witwe, seither
  ausgeschlossen) und eines unsicher (Meier, Briefträger); von 40 «sicheren» war keines falsch.
- `data/qwen/<Jahr>/`: die Lesung, wie sie vom Modell kam (`entries.csv`, je Seite `pages.csv`).

`python scripts/convert.py` erzeugt `data/csv/` aus `data/qwen/`; `python -m unittest discover -s tests`
prüft Ort- und Gemeindezuordnung.

## Wie gelesen

- **Modell:** `qwen3.8-27b` auf GPUStack der Universität Bern, Seitenbild 2× vergrössert,
  Ausgabe als JSON-Zeilen (Familienname, Allianzname, Vorname, Beruf, Strasse, Hausnummer,
  Telefon). Alle Seiten endeten sauber.
- **Stichprobe, von Hand am Seitenbild:** Baden 1900 154 von 161 Einträgen voll korrekt (96 %),
  Baden 1910 127 von 136 (93 %). «Voll korrekt» heisst: Text zeichengenau und Felder richtig getrennt.
- **Allianznamen nach einem Strich:** Das Modell erbte in Zeilen wie «— Nathan, Charles E. L.» nach «Brown-Kronmeier»
  den Allianznamen der Zeile darüber. `convert.py` nimmt seit 16.12.2026 nur noch den Namen der eigenen Zeile.
- Keine Nachkorrektur. `qa_flags` markiert Verdachtsfälle (seltene Strasse, Trennstrich,
  zusammengesetzter Name); solche Einträge haben `parse_confidence = medium`.

## Gemeinden

- **1900:** Einwohner und Berufsregister der Stadt (S. 19–56), dann Ennetbaden (S. 57–59, nach
  Berufen geordnet).
- **1910:** Einwohner der Stadt (S. 33–64), dann die Gemeinden des Bezirks bis S. 116. Jede beginnt
  mit einem Kopf «… m über Meer. — … Einwohner»; daran ist die Gemeinde festgemacht. Ortsteile
  gehören zu ihrer Gemeinde von 1914 (Rütihof → Dättwil, Vogelsang → Gebenstorf,
  Staretschwil → Oberrohrdorf).
- **Berufsregister 1910:** gilt für den ganzen Bezirk; die Gemeinde kommt aus dem Ende des Eintrags
  («…, Haselstr. 27, Baden»). 22 von 1 754 Einträgen nennen keinen erkennbaren Ort und bleiben ohne
  Gemeinde.

## Lücken

- **Im Scan von 1910 fehlen Blätter** zwischen S. 64 und 65: die Stadt Baden ab «Rü…», Bellikon
  ganz und Bergdietikon bis «P». Bellikon erscheint darum nur im Berufsregister.
- **1910, S. 69 und 70** liegen im Scan vor S. 71–74; S. 69 gehört zu Ennetbaden, S. 70 zu Fislisbach.
- **Nicht übernommen:** Inserate, Vorspann, Behörden-, Vereins- und Reglementsseiten.

## Lizenz

Die Bücher sind vor 1914 erschienen; ihr Inhalt ist gemeinfrei (URG Art. 2 Abs. 1, Art. 29 Abs. 2).
Die Daten in `data/` stehen unter [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/),
der Code unter MIT. Die Scans selbst liegen nicht in diesem Repo.
