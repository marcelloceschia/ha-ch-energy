"""Offline regressions for the SEC mirror removal investigated on 2026-12-14.

The catalogue assertions preserve the last verified assignments; they do not
claim that the sec-energy.ch/tarifdaten URLs are currently reachable. The only
real document fixture is the independently verified Eschlikon 2026 operator
file. Live retrieval checks are deliberately kept out of this test module.
"""
import ast
from datetime import date
import hashlib
import json
import unittest

from test_validate_schema import CONFIG_FLOW, FIXTURES, validate_schema
from test_year_change import tariffs


def load_catalog():
    tree = ast.parse(CONFIG_FLOW.read_text(encoding="utf-8"))
    node = next(
        node for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "PREDEFINED_DSOS"
                for target in node.targets)
    )
    return ast.literal_eval(node.value)


CATALOG = load_catalog()
ESCHLIKON = "Technische Werke Eschlikon"
ESCHLIKON_2026_URL = (
    "https://www.eschlikon.ch/public/upload/assets/5485/"
    "preise-2026-tweschlikon_maschinenlesbar.json"
)
EXPECTED_SOURCES = {
    "Arbon Energie AG": {
        2026: "https://sec-energy.ch/tarifdaten/arbon/Tarifdaten_2026_Arbon_Energie_AG.json",
        2027: "https://sec-energy.ch/tarifdaten/arbon/tariffs-10047012345-arbon-energie-ag-2027.json",
    },
    "Elektra Horn AG": {
        2026: "https://sec-energy.ch/tarifdaten/horn/Tarifdaten_2026_Elektra_Horn_AG.json",
        2027: "https://sec-energy.ch/tarifdaten/horn/tariffs-10839012345-elektra-horn-ag-2027.json",
    },
    "Stadtwerke Wetzikon": {
        2026: "https://sec-energy.ch/tarifdaten/wetzikon/Tarifdaten_2026_Stadtwerke_Wetzikon.json",
        2027: "https://sec-energy.ch/tarifdaten/wetzikon/tariffs-10675012345-stadtwerke-wetzikon-2027.json",
    },
    ESCHLIKON: {
        2026: ESCHLIKON_2026_URL,
        2027: "https://sec-energy.ch/tarifdaten/eschlikon/tariffs-10011012345-technische-werke-eschlikon-2027.json",
    },
    "Werke Horgen": {
        2026: "https://sec-energy.ch/tarifdaten/horgen/Tarifdaten_2026_Werke_Horgen.json",
        2027: "https://sec-energy.ch/tarifdaten/horgen/tariffs-10297012345-werke-horgen-2027.json",
    },
}


class SecSourceCatalogueTests(unittest.TestCase):
    def test_provider_and_year_assignments_remain_explicit(self):
        for provider, expected in EXPECTED_SOURCES.items():
            with self.subTest(provider=provider):
                source = CATALOG[provider]
                self.assertEqual(source, expected)
                for year, url in expected.items():
                    with self.subTest(provider=provider, year=year):
                        self.assertEqual(tariffs.source_candidates(
                            source, date(year, 7, 1))[0], url)
                        self.assertEqual(tariffs.match_dso(url, CATALOG), provider)

    def test_eschlikon_2026_remains_on_operator_host(self):
        self.assertEqual(CATALOG[ESCHLIKON][2026], ESCHLIKON_2026_URL)
        self.assertTrue(ESCHLIKON_2026_URL.startswith("https://www.eschlikon.ch/"))


class Eschlikon2026DocumentTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.fixture_bytes = (FIXTURES / "eschlikon_2026.json").read_bytes()
        self.document = json.loads(self.fixture_bytes)
        self.source = CATALOG[ESCHLIKON]

    def test_real_document_identity_count_and_year_boundaries(self):
        self.assertEqual(
            hashlib.sha256(self.fixture_bytes).hexdigest(),
            "cbae257f076e8a6d75cb4ec75853923a6a8f00563d5ea76d2d1d7842caf67c6e",
        )
        self.assertEqual(self.document["dsoName"], ESCHLIKON)
        self.assertEqual(self.document["dsoNumber"], 10011012345)
        self.assertEqual(validate_schema(self.document), [])
        self.assertEqual(len(self.document["tariffs"]), 49)
        self.assertEqual(
            {(tariff["startDate"], tariff["endDate"])
             for tariff in self.document["tariffs"]},
            {("2026-01-01", "2026-12-31")},
        )

    async def test_real_document_resolves_and_selects_all_49_tariffs(self):
        for day in (date(2026, 1, 1), date(2026, 7, 1), date(2026, 12, 31)):
            with self.subTest(day=day):
                calls = []

                async def fetch(url):
                    calls.append(url)
                    self.assertEqual(url, ESCHLIKON_2026_URL)
                    return self.document

                resolved = await tariffs.resolve_document(
                    {2026: ESCHLIKON_2026_URL}, day, fetch, validate_schema)
                self.assertEqual(resolved, (ESCHLIKON_2026_URL, self.document))
                self.assertEqual(calls, [ESCHLIKON_2026_URL])
                for tariff in self.document["tariffs"]:
                    self.assertTrue(tariffs.covers(tariff, day))
                    self.assertIsNotNone(tariffs.select_tariff(
                        self.document, tariff["tariffName"], day))

    async def test_expired_2026_document_does_not_satisfy_2027(self):
        calls = []

        async def fetch(url):
            calls.append(url)
            if url == self.source[2027]:
                raise OSError("Offline fixture: 2027 source is unavailable")
            return self.document

        with self.assertRaisesRegex(ValueError, "No valid tariff source"):
            await tariffs.resolve_document(
                self.source, date(2027, 1, 1), fetch, validate_schema)
        self.assertEqual(calls, [self.source[2027], ESCHLIKON_2026_URL])


if __name__ == "__main__":
    unittest.main(verbosity=2)
