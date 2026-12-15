# EWL Genossenschaft – PDF-basierte Tarif-Fallbacks 2026/2027

Stand: 15.12.2026. Die veröffentlichten Dateien sind **rekonstruierte Tarifdaten,
keine offiziellen JSON-Feeds der EWL Genossenschaft**. Sie ersetzen die nach dem
Websitewechsel nicht mehr abrufbaren Betreiber-URLs durch eine kontrollierte,
versionierte GitHub-Pages-Quelle. Sobald EWL seine JSON-Feeds wiederherstellt,
soll erneut geprüft und vorzugsweise auf die offizielle Quelle zurückgewechselt
werden.

## Live-Befund der bisherigen Quellen

Abruf am 15.12.2026 mit `User-Agent: HomeAssistant-SEC-Energy/1.0`:

| Quelle | Ergebnis |
|---|---|
| https://www.ewl.ch/media/filer/2025/20250828_tariffs.json | HTTP 404, HTML |
| https://www.ewl.ch/media/filer/2026/20260831_tariffs.json | HTTP 404, HTML |
| https://www.ewl.ch/liefern/tarife/ | HTTP 200; drei 2027-PDFs und Web-Tariftabelle |
| https://sec-energy.ch/tools-daten/maschinenlesbare-tarifdaten/versorger/ewl-genossenschaft/2026/h4/standard | HTTP 200; „Nicht ladbar“, alter JSON-Link, zusätzlich ElCom-PDF 2026 |
| https://sec-energy.ch/tools-daten/maschinenlesbare-tarifdaten/versorger/ewl-genossenschaft/2027/h4/standard | HTTP 200; „Nicht ladbar“, alter JSON-Link |
| https://sec-energy.ch/tools-daten/maschinenlesbare-tarifdaten/versorger/ewl-genossenschaft/2027/c5/standard | HTTP 200; „Nicht ladbar“, zusätzlich ElCom-PDF 2027 |

Die SEC-Seiten liefern mit den ElCom-Dokumentlinks eine neue, belastbare
PDF-Quelle auch für 2026. Die früheren Recherchen hatten nur die nicht mehr
abrufbaren EWL-Pfade gefunden.

## Quellennachweis und gesicherte Dateien

### Offizielle ElCom-Tarifblätter

Fundseiten sind die oben verlinkten SEC-Detailseiten. Direktabruf am 15.12.2026
jeweils HTTP 200 mit `%PDF`-Signatur; die HTTP-API meldet
`application/octet-stream` und den Dateinamen im Content-Disposition-Header.

| Jahr | Offizielle ElCom-URL | Seiten | SHA-256 |
|---|---|---:|---|
| 2026 | https://www.strompreis.elcom.admin.ch/api/download-operator-document/4622a04980b4d80b192e7cc22eac2143_9280a2b99057c584d3a9801d7ec6238ee38decb842e14c3c93a4c015a3e209d9db94bc7f | 3 | `0589fa96af542831418fffd0a5f5025fbadda2296b95b29ad35f64643c3f531d` |
| 2027 | https://www.strompreis.elcom.admin.ch/api/download-operator-document/9ce5569f89cfef92e3a3c0fa6a9c2b43_d8bf7d841a98fb4854d70419e8564c920e4fb5da89dd9804bd39def339bc773433d24978 | 3 | `a8dcea75a0f293902fa7b13e41a10770bcf8e80062d2f0cd1e9fef2757ac06ec` |

Alle Seiten nennen EWL Genossenschaft, Äschmad 220, 3822 Lauterbrunnen,
„Stromtarife“ des jeweiligen Jahres und Preise gültig ab 1. Januar. Die drei
Seiten enthalten Privat-/Gewerbekunden, Gewerbekunden und Netznutzung. Alle
übernommenen Preise sind exkl. MWST.

### Archivierte Betreiber-JSON für Identität und Struktur

- CDX-Nachweis: https://web.archive.org/cdx/search/cdx?url=www.ewl.ch/media/filer/2025/20250828_tariffs.json&output=json&filter=statuscode:200&filter=mimetype:application/json&fl=timestamp,original,statuscode,mimetype,digest,length&collapse=digest
- Snapshot vom 16.10.2025, 13:01:04 UTC: https://web.archive.org/web/20251016130104id_/https://www.ewl.ch/media/filer/2025/20250828_tariffs.json
- Abruf 15.12.2026: HTTP 200, `application/json`, 5'674 Byte; SHA-256
  `74fc8de687add058472ff552906ec22f777d82dfe6e5831c0320ec9456a37b3d`.
- Dabei belegt: `dsoName = EWL Genossenschaft`, `dsoNumber = 10162012345`,
  Gemeinde Lauterbrunnen Nr. 584, sieben Tarife und ihre ursprünglichen Namen,
  Kundengruppen, Spannungsebenen sowie saisonalen Gültigkeitsgrenzen.
- Für 2027 enthielt die CDX-Abfrage auch ohne MIME-Filter keinen
  HTTP-200-Snapshot. Die 2027er-Datei ist daher vollständig als PDF-
  Rekonstruktion gekennzeichnet.

Die archivierte Datei liefert **keine ungeprüft übernommenen Preise**, sondern
nur Identität und Struktur. Ihre ursprüngliche Fassung besteht die offizielle
OpenAPI-Prüfung ebenfalls ohne Fehler.

### Offizielles Schema

- https://tariffconverter.strom.ch/ch-electricity-tariffs-openapi.yml
- Abruf 15.12.2026: OpenAPI 1.0.1, SHA-256
  `34f53db1025bb5bd3f6cd03c604d969918109b66395bdcc2ef73b2931677d479`.
- Gesichert als `tariffs/ewl/sources/ch-electricity-tariffs-openapi.yml`.

## Mapping

Die ursprünglichen Tarifnamen bleiben erhalten, damit gespeicherte
Home-Assistant-Konfigurationen ihre Auswahl wiederfinden.

| Tarif | Feld | 2026 | 2027 | Quelle |
|---|---|---:|---:|---|
| Basis NS (`grid`, NE 7) | base | 2.50 CHF/M | 2.50 CHF/M | PDF S. 1/3: 30 CHF/Jahr |
| | energy | 0.080 CHF/kWh | 0.085 CHF/kWh | PDF S. 1/3 |
| | power | 0 | 0 | PDF: keine Wirkleistung |
| | reactivePower | 0 | 0.059 CHF/kVarh | PDF S. 1/3 |
| Leistung NS (`grid`, NE 7) | base | 25.00 CHF/M | 25.00 CHF/M | PDF S. 2/3: 300 CHF/Jahr |
| | energy | 0.070 CHF/kWh | 0.074 CHF/kWh | PDF S. 2; 2027 zusätzlich Web-Tabelle |
| | power | 9.50 CHF/kW/M | 9.50 CHF/kW/M | PDF S. 2/3 |
| | reactivePower | 0.059 CHF/kVarh | 0.059 CHF/kVarh | PDF S. 2/3 |
| Leistung MS (`grid`, NE 5) | base | 25.00 CHF/M | 25.00 CHF/M | PDF S. 3: 300 CHF/Jahr |
| | energy | 0.050 CHF/kWh | 0.060 CHF/kWh | PDF S. 3 |
| | power | **8.00 CHF/kW/M** | 8.50 CHF/kW/M | PDF S. 3 |
| | reactivePower | 0.059 CHF/kVarh | 0.059 CHF/kVarh | PDF S. 3 |
| Gemeindeabgaben (`regional_fees`) | municipalityEnergy | 0.004 CHF/kWh | 0.004 CHF/kWh | PDF S. 1–3 |
| Energie Grundversorgung | base | 2.50 CHF/M | 2.50 CHF/M | PDF S. 1/2: 30 CHF/Jahr |
| | Winter Jan.–März/Okt.–Dez. | 0.105 CHF/kWh | 0.105 CHF/kWh | PDF S. 1/2 |
| | Sommer Apr.–Sept. | 0.075 CHF/kWh | 0.075 CHF/kWh | PDF S. 1/2 |

Die saisonalen Tarife heissen unverändert `Energie Grundversorgung`, `… (1)`
und `… (2)` und gelten 01.01.–31.03., 01.04.–30.09. bzw. 01.10.–31.12. des
jeweiligen Jahres.

## Quellenabweichungen – ausdrücklich dokumentiert

1. **2026 Leistung MS, Wirkleistung:** Die archivierte Betreiber-JSON nennt
   8.50 CHF/kW/M, das offizielle ElCom-PDF Seite 3 nennt 8.00. Der Fallback
   verwendet den PDF-Wert 8.00 und kennzeichnet die Datei als Rekonstruktion;
   die Archivdatei wird nicht stillschweigend als Preisquelle überschrieben.
2. **2027 Leistung NS, Arbeitspreis:** Das detaillierte Gewerbeblatt Seite 2
   und https://www.ewl.ch/liefern/tarife/ nennen 7.40 Rp./kWh. Die Totals
   21.15 Rp. Winter und 18.15 Rp. Sommer bestätigen 7.40 rechnerisch:
   `10.50/7.50 + 7.40 + 0.19 + 0.17 + 0.19 + 2.30 + 0.40`.
   Die Netznutzungs-Übersicht Seite 3 nennt demgegenüber 8.50 und ausserdem
   `< 50'000 kWh` in allen drei Spalten, während die Detailblätter Basis NS
   `< 50'000` und Leistung NS `> 50'000` ausweisen. Der Fallback verwendet
   7.40. Diese redaktionelle Auflösung ist keine schriftliche Bestätigung
   durch EWL; ein wiederhergestellter offizieller Feed hat Vorrang.

## Rechenprüfung und Abgrenzung

Die Regressionen prüfen die auf den Detailblättern gedruckten Totals:

| Gruppe | Jahr | Winter | Sommer |
|---|---:|---:|---:|
| Basis NS | 2026 | 21.93 Rp./kWh | 18.93 Rp./kWh |
| Leistung NS | 2026 | 20.93 Rp./kWh | 17.93 Rp./kWh |
| Basis NS | 2027 | 22.25 Rp./kWh | 19.25 Rp./kWh |
| Leistung NS | 2027 | 21.15 Rp./kWh | 18.15 Rp./kWh |

Dazu werden SDL, Stromreserve, solidarisierte Kosten und gesetzliche
Förderabgabe nur als **externe Prüfposten** addiert: 2026 insgesamt 3.03
Rp./kWh, 2027 2.85 Rp./kWh. Wie die ursprüngliche Betreiber-JSON enthält der
Fallback keine eigenen Tarife für diese Bundeskomponenten oder das Messwesen.
`grid.energy` ist deshalb nur der Netz-Arbeitspreis, nicht der volle
Netzpreis. Messtarif, Wirk-/Blindleistung und Zuschläge werden nicht zu einem
vollständigen Gesamtpreis-Sensor addiert. Die Integration wählt weiterhin
einen Tarif aus; die Dateien implementieren keine neue Gesamtpreisfunktion.

## Reproduktion und Prüfungen

```sh
python3 scripts/generate_ewl_fallback.py
python3 tests/test_validate_schema.py
PYTHONPATH=tests python3 -m unittest tests.test_ewl_fallback -v
PYTHONPATH=tests python3 -m unittest discover -s tests
uv venv .venv
uv pip install --python .venv/bin/python pyyaml jsonschema
.venv/bin/python scripts/validate_ewl_fallback.py
```

SHA-256 der generierten JSON-Dateien:

- 2026: `15d426ec7e409f24fc2c2c38d32420caf7589819d6353f7d280272ae38e168db`
- 2027: `5d11a94a721d1165f2596e06989a818287a1e9c0cca6acc1742d0f1aeebc8198`

Die Offline-Suite prüft Quellen- und Ergebnis-Hashes, Reproduzierbarkeit,
Projektvalidator, exakte PDF-Werte, Totals, Jahres- und Saison-Grenzen, den
realen Preisparser, Katalogzuordnung und Jahresauflösung. Die separate
OpenAPI-Prüfung validiert beide Dokumente inklusive Datumsformate.

## Katalog und Veröffentlichung

Ziel-Feeds auf GitHub Pages:

- https://marcelloceschia.github.io/ha-ch-energy/tariffs/ewl/2026_tariffs.json
- https://marcelloceschia.github.io/ha-ch-energy/tariffs/ewl/2027_tariffs.json

`PREDEFINED_DSOS["EWL Genossenschaft"]` verweist für 2026/2027 auf diese
jahresspezifischen URLs. Hosting, Katalog-Merge und Release bleiben getrennte
Schritte.

**Live-Nachprüfung 15.12.2026:** Beide URLs liefern mit dem
Integrations-User-Agent HTTP 200, `application/json`, sieben Tarife und exakt
die oben genannten SHA-256-Hashes. Beide Live-Dokumente bestehen zusätzlich die
offizielle OpenAPI-1.0.1-Prüfung inklusive Datumsformaten sowie den
Projektvalidator ohne Fehler. Pages-Deployment: `gh-pages` Commit `9a5f1e0`.
