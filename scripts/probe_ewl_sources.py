#!/usr/bin/env python3
"""Recheck the bounded EWL URL inventory; report evidence, never edit the catalogue.

Run from the repository root: python3 scripts/probe_ewl_sources.py
Output is JSON on stdout. No third-party dependencies or repository writes.
This is a transport/JSON gate, NOT an official schema validator. Any newly
parseable JSON requires provider/year, official schema and runtime review.
"""
import concurrent.futures
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.error
import urllib.request

INVENTORY = Path(__file__).resolve().parents[1] / 'docs/ewl-source-check-2026-11-30.json'
UA = 'HomeAssistant-SEC-Energy/1.0'


def probe(url):
    result = {'url': url, 'retrieved_at': datetime.now(timezone.utc).isoformat(),
              'user_agent': UA}
    try:
        request = urllib.request.Request(url, headers={'User-Agent': UA})
        try:
            response = urllib.request.urlopen(request, timeout=40)
        except urllib.error.HTTPError as exc:
            response = exc
        with response:
            raw = response.read()
            result.update(status=response.status, final_url=response.url,
                          content_type=response.headers.get('Content-Type'),
                          size=len(raw), sha256=hashlib.sha256(raw).hexdigest())
        try:
            json.loads(raw)
        except (ValueError, UnicodeError):
            result['json'] = False
        else:
            result['json'] = True
        result['pdf_signature'] = raw.startswith(b'%PDF')
    except (OSError, ValueError) as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    return result


def main():
    urls = sorted({row['url'] for row in json.loads(INVENTORY.read_text())})
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(probe, urls))
    print(json.dumps(results, indent=2, ensure_ascii=False))
    # JSON discovery is a review signal, not proof that a replacement is valid.
    return 1 if any(row.get('error') for row in results) else 0


if __name__ == '__main__':
    raise SystemExit(main())
