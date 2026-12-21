"""Offline catalogue regressions with the verified 2026/2027 operator feeds.

Snapshots downloaded on 2026-12-21 from the exact catalogue URLs. Both are
single yearless documents containing two complete calendar-year tariff sets.
"""
from datetime import date
import json
import unittest

from test_birwinken_catalogue import catalogue_namespace
from test_validate_schema import REPO_ROOT, validate_schema
from test_year_change import tariffs

CASES = {
    "Elektra Aristau (VNB)": {
        "url": "https://www.strompreisvergleich.ch/tarife/data/10678012345/tarife.json",
        "fixture": "elektra_aristau_2026_2027.json",
        "dso_name": "Elektra Aristau",
        "dso_number": "10678012345",
        "count": 18,
        "rollover_name": "Haushalt, Gewerbe, Landwirtschaft, öffentliche Einrichtungen 1",
    },
    "Technische Betriebe Oberentfelden": {
        "url": "https://strompreisvergleich.ch/tarife/data/10247012345/tarife.json",
        "fixture": "oberentfelden_2026_2027.json",
        "dso_name": "Technische Betriebe Oberentfelden",
        "dso_number": "10247012345",
        "count": 11,
        "rollover_name": "NE7-H (E)",
    },
}


class YearlessMultiYearCatalogueTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.namespace = catalogue_namespace()
        cls.documents = {
            name: json.loads((REPO_ROOT / "tests/fixtures" / case["fixture"]).read_text())
            for name, case in CASES.items()
        }

    def test_catalogue_uses_verified_yearless_source_and_keeps_identity(self):
        sources = self.namespace["PREDEFINED_DSOS"]
        for name, case in CASES.items():
            with self.subTest(dso=name):
                self.assertEqual(sources[name], case["url"])
                self.assertEqual(tariffs.match_dso(case["url"], sources), name)
                for year in (2026, 2027):
                    self.assertIn(name, self.namespace["available_dsos"](sources, date(year, 1, 1)))

    def test_real_documents_have_expected_identity_counts_and_boundaries(self):
        for name, case in CASES.items():
            document = self.documents[name]
            with self.subTest(dso=name):
                self.assertEqual(document["dsoName"], case["dso_name"])
                self.assertEqual(document["dsoNumber"], case["dso_number"])
                self.assertEqual(validate_schema(document), [])
                self.assertEqual(len(document["tariffs"]), 2 * case["count"])
                for year in (2026, 2027):
                    current = [t for t in document["tariffs"] if tariffs.covers(t, date(year, 7, 1))]
                    self.assertEqual(len(current), case["count"])
                    self.assertTrue(all(t["startDate"] == f"{year}-01-01" for t in current))
                    self.assertTrue(all(t["endDate"] == f"{year}-12-31" for t in current))
                    self.assertEqual(len({t["tariffName"] for t in current}), case["count"])

    async def test_resolver_and_selection_cover_every_tariff_at_year_boundaries(self):
        for name, case in CASES.items():
            document = self.documents[name]
            for year in (2026, 2027):
                for day in (date(year, 1, 1), date(year, 12, 31)):
                    with self.subTest(dso=name, day=day):
                        calls = []

                        async def fetch(url):
                            calls.append(url)
                            return document

                        url, resolved = await tariffs.resolve_document(
                            case["url"], day, fetch, validate_schema)
                        self.assertEqual(url, case["url"])
                        self.assertEqual(calls, [case["url"]])
                        for tariff in document["tariffs"]:
                            if tariff["startDate"] == f"{year}-01-01":
                                self.assertIs(
                                    tariffs.select_tariff(resolved, tariff["tariffName"], day), tariff)

    async def test_effective_tariff_switches_at_2026_2027_rollover(self):
        for name, case in CASES.items():
            document = self.documents[name]
            with self.subTest(dso=name):
                old = tariffs.select_tariff(document, case["rollover_name"], date(2026, 12, 31))
                new = tariffs.select_tariff(document, case["rollover_name"], date(2027, 1, 1))
                self.assertEqual((old["startDate"], old["endDate"]), ("2026-01-01", "2026-12-31"))
                self.assertEqual((new["startDate"], new["endDate"]), ("2027-01-01", "2027-12-31"))
                self.assertNotEqual(old["prices"]["energy"], new["prices"]["energy"])

    async def test_unsupported_years_are_rejected(self):
        for name, case in CASES.items():
            document = self.documents[name]
            for day in (date(2025, 1, 1), date(2028, 1, 1)):
                with self.subTest(dso=name, day=day):
                    async def fetch(url):
                        return document

                    with self.assertRaisesRegex(ValueError, "No valid tariff source"):
                        await tariffs.resolve_document(case["url"], day, fetch, validate_schema)

    async def test_2027_document_is_never_selected_for_2026(self):
        for name, case in CASES.items():
            document = self.documents[name]
            future_only = dict(document, tariffs=[
                t for t in document["tariffs"] if t["startDate"] == "2027-01-01"])
            with self.subTest(dso=name):
                self.assertEqual(len(future_only["tariffs"]), case["count"])
                for day in (date(2026, 6, 30), date(2026, 12, 31)):
                    self.assertIsNone(tariffs.select_tariff(
                        future_only, case["rollover_name"], day))

                async def fetch(url):
                    return future_only

                # Outside Q4 there is neither a current tariff nor a prefetch.
                with self.assertRaisesRegex(ValueError, "No valid tariff source"):
                    await tariffs.resolve_document(
                        case["url"], date(2026, 6, 30), fetch, validate_schema)

                # Q4 may prefetch next year's document, never its current price.
                url, prefetched = await tariffs.resolve_document(
                    case["url"], date(2026, 12, 31), fetch, validate_schema)
                self.assertEqual(url, case["url"])
                self.assertIs(prefetched, future_only)
                self.assertIsNone(tariffs.select_tariff(
                    prefetched, case["rollover_name"], date(2026, 12, 31)))

    async def test_expired_2026_document_is_rejected_at_2027_rollover(self):
        for name, case in CASES.items():
            document = self.documents[name]
            expired_only = dict(document, tariffs=[
                t for t in document["tariffs"] if t["startDate"] == "2026-01-01"])
            with self.subTest(dso=name):
                self.assertEqual(len(expired_only["tariffs"]), case["count"])

                async def fetch(url):
                    return expired_only

                with self.assertRaisesRegex(ValueError, "No valid tariff source"):
                    await tariffs.resolve_document(
                        case["url"], date(2027, 1, 1), fetch, validate_schema)


if __name__ == "__main__":
    unittest.main()
