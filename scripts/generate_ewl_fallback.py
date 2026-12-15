"""Build EWL 2026/2027 fallbacks from official PDFs and the archived feed.

The archived operator JSON supplies identity and tariff structure only. Prices
come from the official ElCom PDF tariff sheets; all amounts exclude VAT.
"""

from copy import deepcopy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "tariffs/ewl/sources"
TEMPLATE = SOURCES / "2026/operator-2026.json"
ARCHIVE_URL = (
    "https://web.archive.org/web/20251016130104id_/"
    "https://www.ewl.ch/media/filer/2025/20250828_tariffs.json"
)
PDF_URLS = {
    2026: "https://www.strompreis.elcom.admin.ch/api/download-operator-document/"
    "4622a04980b4d80b192e7cc22eac2143_9280a2b99057c584d3a9801d7ec6238ee38decb842e14c3c93a4c015a3e209d9db94bc7f",
    2027: "https://www.strompreis.elcom.admin.ch/api/download-operator-document/"
    "9ce5569f89cfef92e3a3c0fa6a9c2b43_d8bf7d841a98fb4854d70419e8564c920e4fb5da89dd9804bd39def339bc773433d24978",
}
WEB_TABLE = "https://www.ewl.ch/liefern/tarife/"
TARIFF_NAMES = {
    "Basis NS",
    "Leistung NS",
    "Leistung MS",
    "Gemeindeabgaben",
    "Energie Grundversorgung",
    "Energie Grundversorgung (1)",
    "Energie Grundversorgung (2)",
}

# energy CHF/kWh, power CHF/kW/M, reactivePower CHF/kVarh.
GRID_VALUES = {
    2026: {
        "Basis NS": (0.08, 0.0, 0.0),
        "Leistung NS": (0.07, 9.5, 0.059),
        # The archived operator JSON says 8.50; the official PDF says 8.00.
        "Leistung MS": (0.05, 8.0, 0.059),
    },
    2027: {
        "Basis NS": (0.085, 0.0, 0.059),
        # Detailed business sheet, web table and printed totals say 7.40 Rp.
        "Leistung NS": (0.074, 9.5, 0.059),
        "Leistung MS": (0.06, 8.5, 0.059),
    },
}
SEASONAL_VALUES = {
    "Energie Grundversorgung": 0.105,
    "Energie Grundversorgung (1)": 0.075,
    "Energie Grundversorgung (2)": 0.105,
}


def _comment(year, name):
    text = (
        f"PDF-Rekonstruktion {year}, kein offizieller JSON-Feed. "
        f"Quelle: {PDF_URLS[year]}; Struktur und DSO-Identität aus {ARCHIVE_URL}. "
        "Alle Preise exkl. MWST."
    )
    if year == 2026 and name == "Leistung MS":
        text += (
            " Wirkleistung nach PDF Seite 3: 8.00 CHF/kW/M; die archivierte "
            "Betreiber-JSON nennt abweichend 8.50."
        )
    if year == 2027 and name == "Leistung NS":
        text += (
            f" Arbeitspreis nach Gewerbeblatt Seite 2 und {WEB_TABLE}: "
            "7.40 Rp./kWh, bestätigt durch die Totals 21.15/18.15; die "
            "Netznutzungs-Übersicht Seite 3 nennt abweichend 8.50."
        )
    return text


def generate(year):
    if year not in PDF_URLS:
        raise ValueError(f"Unsupported EWL tariff year: {year}")
    document = deepcopy(json.loads(TEMPLATE.read_text(encoding="utf-8")))
    assert document["dsoName"] == "EWL Genossenschaft"
    assert document["dsoNumber"] == 10162012345
    assert {item["tariffName"] for item in document["tariffs"]} == TARIFF_NAMES

    for tariff in document["tariffs"]:
        name = tariff["tariffName"]
        for field in ("startDate", "endDate"):
            tariff[field] = tariff[field].replace("2026", str(year))
        tariff["comment"] = _comment(year, name)
        prices = tariff["prices"]
        if name in GRID_VALUES[year]:
            energy, power, reactive = GRID_VALUES[year][name]
            prices["energy"][0]["price"] = energy
            prices["power"][0]["price"] = power
            prices["reactivePower"][0]["price"] = reactive
        elif name in SEASONAL_VALUES:
            prices["energy"][0]["price"] = SEASONAL_VALUES[name]
        elif name == "Gemeindeabgaben":
            tax = prices["municipalityTaxes"][0]
            assert (tax["municipalityNumber"], tax["municipalityName"]) == (
                584,
                "Lauterbrunnen",
            )
            tax["municipalityEnergy"][0]["price"] = 0.004
        else:  # The template assertion above makes this unreachable.
            raise AssertionError(name)
    return document


def serialized(year):
    return json.dumps(generate(year), ensure_ascii=False, indent=2) + "\n"


def main():
    for year in PDF_URLS:
        output = ROOT / f"tariffs/ewl/{year}_tariffs.json"
        output.write_text(serialized(year), encoding="utf-8")
        print(f"{output}: 7 PDF-derived tariffs written")


if __name__ == "__main__":
    main()
