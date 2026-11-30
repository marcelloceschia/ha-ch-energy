"""EWL negative-response regression; offline, no Home Assistant imports."""
import ast
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from test_validate_schema import CONFIG_FLOW, FIXTURES

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('probe_ewl', ROOT / 'scripts/probe_ewl_sources.py')
assert spec is not None and spec.loader is not None
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)
HTML = (FIXTURES / 'ewl_404.html').read_bytes()


class Response:
    def __init__(self, status, body):
        self.status, self.body = status, body
        self.response = self
    def get(self, *args, **kwargs):
        return self.response
    async def __aenter__(self):
        return self
    async def __aexit__(self, *args):
        pass
    async def text(self):
        return self.body.decode()


class EWLFetchTests(unittest.IsolatedAsyncioTestCase):
    async def fetch(self, status, body):
        tree = ast.parse(CONFIG_FLOW.read_text())
        function = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef)
                        and n.name == 'fetch_document')
        response = Response(status, body)
        session = Response(200, b'')
        session.response = response
        namespace = {'json': json, 'aiohttp': SimpleNamespace(
            ClientSession=lambda **kwargs: session,
            ClientTimeout=lambda **kwargs: None, ClientError=ConnectionError)}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(CONFIG_FLOW), 'exec'), namespace)
        return await namespace['fetch_document']('https://www.ewl.ch/test')

    async def test_real_404_body_is_not_json(self):
        with self.assertRaises(json.JSONDecodeError):
            json.loads(HTML)
        with self.assertRaisesRegex(OSError, 'HTTP 404'):
            await self.fetch(404, HTML)

    async def test_soft_200_html_is_rejected(self):
        with self.assertRaises(json.JSONDecodeError):
            await self.fetch(200, HTML)

    async def test_pdf_is_not_a_runtime_json_source(self):
        # Deliberately synthetic format marker; not fabricated EWL tariff data.
        with self.assertRaises(json.JSONDecodeError):
            await self.fetch(200, b'%PDF-1.7\n')


class EWLProbeTests(unittest.TestCase):
    def test_probe_preserves_http_error_body_and_explicit_user_agent(self):
        import io
        import urllib.error
        from email.message import Message
        headers = Message()
        headers['Content-Type'] = 'text/html'
        error = urllib.error.HTTPError('https://www.ewl.ch/test', 404, 'Not Found',
                                       headers, io.BytesIO(HTML))
        with patch.object(probe.urllib.request, 'urlopen', side_effect=error) as open_url:
            result = probe.probe('https://www.ewl.ch/test')
        self.assertEqual(open_url.call_args.args[0].get_header('User-agent'), probe.UA)
        self.assertEqual(result['status'], 404)
        self.assertEqual(result['size'], len(HTML))
        self.assertFalse(result['json'])
        self.assertFalse(result['pdf_signature'])

    def test_evidence_inventory_is_complete_and_has_no_verified_json(self):
        rows = json.loads(probe.INVENTORY.read_text())
        self.assertEqual(len(rows), 56)
        self.assertEqual(len({r['url'] for r in rows}), 56)
        self.assertFalse(any(r['json'] for r in rows))
        for year, filename in ((2026, '2025/20250828'), (2027, '2026/20260831')):
            with self.subTest(year=year):
                row = next(r for r in rows if r['url'] == f'https://www.ewl.ch/media/filer/{filename}_tariffs.json')
                self.assertEqual(row['status'], 404)
        pdfs = [r for r in rows if r['content_type'] == 'application/pdf']
        self.assertEqual(len(pdfs), 3)
        self.assertTrue(all(r['status'] == 200 and r['pdf_year_2027'] and
                            r['pdf_lauterbrunnen'] for r in pdfs))


if __name__ == '__main__':
    unittest.main()
