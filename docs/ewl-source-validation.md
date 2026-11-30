# EWL Genossenschaft: Quellenprüfung 2026/2027

Stand: 30.11.2026, unabhängiger Abruf 08:14 UTC, Basis `1ee7db0`.
**Kein verifizierter Quellenfix.** Katalog, Defektstatus und Laufzeitcode bleiben
unverändert. Kein PDF wird als JSON-Quelle eingetragen.

## Ergebnis je Jahr

| Tarifjahr | Konfigurierte Quelle | Befund mit explizitem User-Agent | Entscheidung |
|---|---|---|---|
| 2026 | https://www.ewl.ch/media/filer/2025/20250828_tariffs.json | 404, text/html, 153 Byte; nicht JSON | Keine Ersatzquelle bestätigt; unverändert lassen bis Entscheidung |
| 2027 | https://www.ewl.ch/media/filer/2026/20260831_tariffs.json | 404, text/html, 153 Byte; nicht JSON | Keine Ersatzquelle bestätigt; PDFs nur manueller Fallback |

Die vollständigen Antwort-Hashes sind pro URL in der JSON-Evidenz erfasst.
Das konkrete 404-HTML liegt als `tests/fixtures/ewl_404.html` vor.
Die Zuordnung der ausgefallenen JSON-Dateien zu Anbieter/Jahr ist mangels Inhalt
nicht in diesen Dateien belegbar; sie stammt aus Katalog und SEC-Verzeichnis:

- https://sec-energy.ch/tools-daten/maschinenlesbare-tarifdaten/versorger/ewl-genossenschaft/2026/h4/standard
- https://sec-energy.ch/tools-daten/maschinenlesbare-tarifdaten/versorger/ewl-genossenschaft/2027/c5/standard

Diese SEC-Seiten wurden vom Recherche-Vorgänger gelesen, nicht erneut in der
56-URL-Prüfung abgerufen. Dort widersprechen sich „Lesbar“ in der Zusammenfassung
und „Nicht ladbar“ im Tarifabschnitt. Direkter Abruf ist hier ausschlaggebend.

## Kandidaten und tatsächlicher Inhalt

Alle **56 eindeutigen URLs** des Recherche-Vorgängers wurden erneut abgerufen,
mit `User-Agent: HomeAssistant-SEC-Energy/1.0` (wie die Integration),
TLS-Verifikation, Weiterleitungen und JSON-Decode-Versuch unabhängig vom MIME.
Ergebnis: **41 HTTP 200, 13 HTTP 404, 2 HTTP 403; 0 parsebare JSON-Dokumente**.
`ewl-source-check-2026-11-30.json` enthält die vollständige URL-Liste mit
UTC-Zeit, finaler URL, HTTP-Status, MIME, Größe und SHA-256 je Antwort.
Die meisten URLs sind Recherche-/Navigationsseiten, keine Tarifkandidaten.

- Alte JSON-URLs mit und ohne `www`: 404 HTML (ohne `www` Weiterleitung).
- Alte 2026-PDFs `privat-_und_gewerbekunden_2026.pdf` (ohne www),
  `gewerbekunden_2026.pdf`, `netznutzung_2026.pdf` unter `/media/filer/2025/`:
  404 HTML; kein vollständiger 2026-Fallback bestätigt.
- Alte 2027-PDFs `privat-_und_gewerbekunden_2027.pdf` (ohne www),
  `gewerbekunden_2027.pdf`, `netznutzung_2027.pdf` unter `/media/filer/2026/`:
  404 HTML.
- Alte `/energie/`, `/energie/stromtarife/`, `/genossenschaft/publikationen/`:
  404 HTML; Verzeichnislisten `/media/filer/2025/` und `/media/filer/2026/`: 403.
- Aktuelle Tarifseite https://www.ewl.ch/liefern/tarife/: 200 HTML,
  kein SEC-JSON. HTML mit HTTP 200 ist kein erfolgreicher Tarifabruf.

### Erreichbare offizielle 2027-PDFs (kein maschinenlesbarer Ersatz)

Fundseite: https://www.ewl.ch/liefern/tarife/

| Datei | Größe | SHA-256 |
|---|---:|---|
| [Privat/Gewerbe](https://www.ewl.ch/media/filer/2026/ewl_stromtarife_2027_privat_und_gewerbekunden_1.pdf) | 48 512 | `c54dc308ad71191dd972401df993385c89f182b6e1cc5f0b6fe7340ef03ca50a` |
| [Gewerbe](https://www.ewl.ch/media/filer/2026/ewl_stromtarife_2027_gewerbekunden_1.pdf) | 48 449 | `c79b6d12fa3f9c5eceaf63e7565562ef8882c38f480a22ac304a302d05ba8079` |
| [Netznutzung](https://www.ewl.ch/media/filer/2026/ewl_stromtarife_2027_netznutzung_1.pdf) | 48 260 | `364addc7518513176c2f2a7eae7de0c3478d82e622f014b01cf6b8be4615d622` |

Jeweils HTTP 200, application/pdf, `%PDF`-Signatur, gesamter Text mit pypdf
extrahiert und gelesen. Inhalt: „STROMTARIFE 2027“, „Gültig ab 1. Januar 2027“;
Fußzeile **EWL Genossenschaft, Äschmad 220, CH-3822 Lauterbrunnen**.
Nicht mit ewl Luzern verwechseln. Anbieter auch über
https://www.ewl.ch/uber-uns/impressum/ zugeordnet.

Offener Inhaltswiderspruch: Gewerbe-PDF nennt für Leistung NS 7.40 Rp./kWh,
Netznutzungs-PDF in der entsprechenden Spalte 8.50. Keine Normalisierung oder
Rekonstruktion durchgeführt. Vor einer möglichen späteren Rekonstruktion klären.

## Schema- und Parserkompatibilität

Es gibt **kein heruntergeladenes JSON**, auf das eine offizielle SEC-Schemaprüfung
sinnvoll anwendbar wäre. Daher weder Schema-Konformität noch positive
Laufzeitkompatibilität für irgendeine EWL-Jahresquelle behauptet.
Offizielle Prüfreferenz für einen künftigen Kandidaten:
https://tariffconverter.strom.ch/ch-electricity-tariffs-openapi.yml.

Der bestehende `config_flow.fetch_document` prüft HTTP 200 und ruft dann
`json.loads` auf; es gibt keinen PDF-Importer. Die echte HTML-Antwort scheitert
am JSON-Decode und HTTP 404 bereits am Status-Gate. Auch ein PDF unter HTTP 200
ist kein gültiger Eingang. Offline-Tests extrahieren **die unveränderte echte
Fetch-Funktion** per AST und prüfen diese Ablehnungen. Der PDF-Marker im Test ist
bewusst synthetisch, keine vorgetäuschte Tarif-Fixture. Es wird kein Parserfix
benötigt oder behauptet. Nach Entdeckung einer JSON-Quelle wären Anbieter,
Tarif-Gültigkeitsgrenzen aller Einträge, offizielles Schema, Projektvalidator und
Jahresauswahl mit dem Laufzeitparser separat zu prüfen.

## Reproduzieren

```bash
# Vollständigen, begrenzten URL-Bestand mit User-Agent neu abrufen:
python3 scripts/probe_ewl_sources.py
# Konkreten historischen JSON-Kandidaten inklusive Fehlerbody abrufen:
curl -L -A 'HomeAssistant-SEC-Energy/1.0' -i \
  https://www.ewl.ch/media/filer/2025/20250828_tariffs.json
curl -L -A 'HomeAssistant-SEC-Energy/1.0' -i \
  https://www.ewl.ch/media/filer/2026/20260831_tariffs.json
# Offline-Prüfungen:
PYTHONPATH=tests python3 -m unittest discover -s tests -p test_ewl_sources.py -v
python3 tests/test_validate_schema.py
PYTHONPATH=tests python3 -m unittest discover -s tests
```

Das Probe-Skript ist ein reiner Evidenzsammler, kein Health-/Schema-Gütesiegel:
Exit 0 heißt Abrufe ohne Transportfehler, nicht „DSO gesund“; HTTP 404 wird als
Evidenz erfasst. Es verändert weder Katalog noch gespeicherte Evidenz. Neue
JSON-Antworten sind manuell zu prüfen, nicht automatisch freizugeben.

## Grenzen und PM-Entscheidung

Websitewechsel vom 24.11.2026 laut
https://www.ewl.ch/uber-uns/news/a/6-die-ewl-zeigt-sich-neu/;
Zusammenhang mit JSON-Ausfall ist plausibel, nicht kausal bewiesen.
Keine vollständige Dateinamenssuche, kein vollständiges Browser-Netzwerk-Audit;
nicht verlinkte Quellen oder spätere Wiederherstellung bleiben möglich.

Nutzerimpact: Neueinrichtung/erneuter Download für beide Jahre kann scheitern;
PDFs reparieren weder Konfiguration noch Sensoren. Keine Aussage über den
Cachezustand einer konkreten HA-Instanz.

Empfehlung: offiziellen Kontakt nach öffentlichen JSON-URLs für 2026/2027 bzw.
Wiederherstellung fragen (kein Kontakt ausgelöst). **Marcello entscheidet**, ob
EWL vorübergehend als defekt markiert werden soll und ob eine separate
PDF-Rekonstruktion erwünscht ist. Dieser PR dokumentiert und testet den Befund,
behebt aber den externen Ausfall nicht. Kein Merge, keine Release-Publikation.
