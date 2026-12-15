"""Offline source, schema, runtime and catalogue regressions for EWL fallbacks."""

import ast
from datetime import date, datetime, timedelta
from decimal import Decimal as D
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

from test_validate_schema import CONFIG_FLOW, REPO_ROOT, validate_schema
from test_year_change import tariffs
from test_year_coordinator import load_code

DSO = "EWL Genossenschaft"
URLS = {
    year: f"https://marcelloceschia.github.io/ha-ch-energy/tariffs/ewl/{year}_tariffs.json"
    for year in (2026, 2027)
}
OUTPUT_HASHES = {
    2026: "15d426ec7e409f24fc2c2c38d32420caf7589819d6353f7d280272ae38e168db",
    2027: "5d11a94a721d1165f2596e06989a818287a1e9c0cca6acc1742d0f1aeebc8198",
}
SOURCE_HASHES = {
    "2026/operator-2026.json": "74fc8de687add058472ff552906ec22f777d82dfe6e5831c0320ec9456a37b3d",
    "2026/elcom-2026.pdf": "0589fa96af542831418fffd0a5f5025fbadda2296b95b29ad35f64643c3f531d",
    "2027/elcom-2027.pdf": "a8dcea75a0f293902fa7b13e41a10770bcf8e80062d2f0cd1e9fef2757ac06ec",
    "ch-electricity-tariffs-openapi.yml": "34f53db1025bb5bd3f6cd03c604d969918109b66395bdcc2ef73b2931677d479",
}
GRID_VALUES = {
    2026: {
        "Basis NS": ("0.08", "0", "0", "2.5", 7),
        "Leistung NS": ("0.07", "9.5", "0.059", "25", 7),
        "Leistung MS": ("0.05", "8", "0.059", "25", 5),
    },
    2027: {
        "Basis NS": ("0.085", "0", "0.059", "2.5", 7),
        "Leistung NS": ("0.074", "9.5", "0.059", "25", 7),
        "Leistung MS": ("0.06", "8.5", "0.059", "25", 5),
    },
}
ELECTRICITY_VALUES = {
    "Energie Grundversorgung": ("0.105", "-01-01", "-03-31"),
    "Energie Grundversorgung (1)": ("0.075", "-04-01", "-09-30"),
    "Energie Grundversorgung (2)": ("0.105", "-10-01", "-12-31"),
}


def load_generator():
    path = REPO_ROOT / "scripts/generate_ewl_fallback.py"
    spec = importlib.util.spec_from_file_location("ewl_generator", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def document(year):
    return json.loads(
        (REPO_ROOT / f"tariffs/ewl/{year}_tariffs.json").read_text(encoding="utf-8")
    )


def by_name(year):
    return {item["tariffName"]: item for item in document(year)["tariffs"]}


def catalogue_namespace():
    tree = ast.parse(CONFIG_FLOW.read_text(encoding="utf-8"))
    nodes: list[ast.stmt] = [
        node
        for node in tree.body
        if (
            isinstance(node, ast.Assign)
            and any(
                isinstance(target, ast.Name) and target.id == "PREDEFINED_DSOS"
                for target in node.targets
            )
        )
        or (isinstance(node, ast.FunctionDef) and node.name == "available_dsos")
    ]
    namespace = {}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(CONFIG_FLOW), "exec"), namespace)
    return namespace


class EWLSourceAndSchemaTests(unittest.TestCase):
    def test_reproducible_generator_and_source_hashes(self):
        generator = load_generator()
        for year in (2026, 2027):
            with self.subTest(year=year):
                actual = (REPO_ROOT / f"tariffs/ewl/{year}_tariffs.json").read_bytes()
                self.assertEqual(actual, generator.serialized(year).encode())
                self.assertEqual(hashlib.sha256(actual).hexdigest(), OUTPUT_HASHES[year])
        for name, digest in SOURCE_HASHES.items():
            with self.subTest(source=name):
                content = (REPO_ROOT / "tariffs/ewl/sources" / name).read_bytes()
                self.assertEqual(hashlib.sha256(content).hexdigest(), digest)

    def test_identity_schema_and_reconstruction_labels(self):
        for year in (2026, 2027):
            with self.subTest(year=year):
                data = document(year)
                self.assertEqual(validate_schema(data), [])
                self.assertEqual(data["dsoName"], DSO)
                self.assertIs(type(data["dsoNumber"]), int)
                self.assertEqual(data["dsoNumber"], 10162012345)
                self.assertEqual(len(data["tariffs"]), 7)
                self.assertEqual(len(by_name(year)), 7)
                for item in data["tariffs"]:
                    self.assertTrue(item["comment"].startswith(f"PDF-Rekonstruktion {year}"))
                    self.assertEqual(item["tariffForm"], "constant")


class EWLContentTests(unittest.TestCase):
    def test_grid_prices_match_pdf_mapping(self):
        for year, groups in GRID_VALUES.items():
            items = by_name(year)
            for name, (energy, power, reactive, base, voltage) in groups.items():
                with self.subTest(year=year, name=name):
                    item = items[name]
                    prices = item["prices"]
                    self.assertEqual(item["tariffType"], "grid")
                    self.assertEqual(item["customerVoltageLevel"], voltage)
                    self.assertEqual(D(str(prices["energy"][0]["price"])), D(energy))
                    self.assertEqual(D(str(prices["power"][0]["price"])), D(power))
                    self.assertEqual(D(str(prices["reactivePower"][0]["price"])), D(reactive))
                    self.assertEqual(D(str(prices["base"]["price"])), D(base))
                    self.assertEqual(prices["base"]["priceUnit"], "CHF/M")

    def test_electricity_seasons_and_municipality_fee(self):
        for year in (2026, 2027):
            items = by_name(year)
            for name, (energy, start, end) in ELECTRICITY_VALUES.items():
                with self.subTest(year=year, name=name):
                    item = items[name]
                    self.assertEqual(item["tariffType"], "electricity")
                    self.assertEqual(D(str(item["prices"]["energy"][0]["price"])), D(energy))
                    self.assertEqual(D(str(item["prices"]["base"]["price"])), D("2.5"))
                    self.assertEqual(item["startDate"], f"{year}{start}")
                    self.assertEqual(item["endDate"], f"{year}{end}")
            tax = items["Gemeindeabgaben"]["prices"]["municipalityTaxes"][0]
            self.assertEqual((tax["municipalityNumber"], tax["municipalityName"]), (584, "Lauterbrunnen"))
            self.assertEqual(D(str(tax["municipalityEnergy"][0]["price"])), D("0.004"))

    def test_printed_totals_cross_check_detailed_sheets(self):
        # Totals also include levies absent from the original operator JSON structure.
        for year, levies, expected in (
            (2026, D("0.0303"), {"Basis NS": ("0.2193", "0.1893"), "Leistung NS": ("0.2093", "0.1793")}),
            (2027, D("0.0285"), {"Basis NS": ("0.2225", "0.1925"), "Leistung NS": ("0.2115", "0.1815")}),
        ):
            items = by_name(year)
            municipal = D("0.004")
            for name, (winter, summer) in expected.items():
                with self.subTest(year=year, name=name):
                    grid = D(str(items[name]["prices"]["energy"][0]["price"]))
                    self.assertEqual(D("0.105") + grid + levies + municipal, D(winter))
                    self.assertEqual(D("0.075") + grid + levies + municipal, D(summer))


class EWLRuntimeTests(unittest.TestCase):
    def test_year_boundaries_and_real_price_parser(self):
        namespace = load_code()
        for year in (2026, 2027):
            for item in document(year)["tariffs"]:
                start = date.fromisoformat(item["startDate"])
                end = date.fromisoformat(item["endDate"])
                with self.subTest(year=year, name=item["tariffName"]):
                    self.assertTrue(tariffs.covers(item, start))
                    self.assertTrue(tariffs.covers(item, end))
                    self.assertFalse(tariffs.covers(item, start - timedelta(days=1)))
                    self.assertFalse(tariffs.covers(item, end + timedelta(days=1)))
                    if item["tariffType"] in ("electricity", "grid"):
                        expected = item["prices"]["energy"][0]["price"]
                        for day in (start, end):
                            actual = namespace["get_current_price"](
                                item, datetime.combine(day, datetime.min.time()).replace(hour=12)
                            )
                            self.assertEqual(actual, expected)

    def test_seasonal_selection_never_uses_adjacent_season(self):
        for year in (2026, 2027):
            data = document(year)
            self.assertEqual(
                tariffs.select_tariff(data, "Energie Grundversorgung", date(year, 3, 31))["endDate"],
                f"{year}-03-31",
            )
            self.assertIsNone(tariffs.select_tariff(data, "Energie Grundversorgung", date(year, 4, 1)))
            self.assertEqual(
                tariffs.select_tariff(data, "Energie Grundversorgung (1)", date(year, 4, 1))["startDate"],
                f"{year}-04-01",
            )
            self.assertIsNone(tariffs.select_tariff(data, "Basis NS", date(year + 1, 1, 1)))


class EWLCatalogueTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.namespace = catalogue_namespace()
        self.source = self.namespace["PREDEFINED_DSOS"][DSO]

    def test_explicit_pages_urls_and_setup_availability(self):
        self.assertEqual(self.source, URLS)
        for year in (2026, 2027):
            with self.subTest(year=year):
                self.assertIn(DSO, self.namespace["available_dsos"](self.namespace["PREDEFINED_DSOS"], date(year, 1, 1)))
                self.assertEqual(tariffs.match_dso(URLS[year], self.namespace["PREDEFINED_DSOS"]), DSO)

    async def test_resolver_uses_exact_year_and_local_document(self):
        for year in (2026, 2027):
            for day in (date(year, 1, 1), date(year, 7, 1), date(year, 12, 31)):
                with self.subTest(day=day):
                    calls = []

                    async def fetch(candidate):
                        calls.append(candidate)
                        return document(year)

                    resolved_url, resolved_document = await tariffs.resolve_document(
                        self.source, day, fetch, validate_schema
                    )
                    self.assertEqual(resolved_url, URLS[year])
                    self.assertEqual(calls, [URLS[year]])
                    self.assertEqual(resolved_document, document(year))
                    self.assertEqual(validate_schema(resolved_document), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
