# Eschlikon 2026 fixture

- Provider: Technische Werke Eschlikon
- DSO number: `10011012345`
- Official operator URL: https://www.eschlikon.ch/public/upload/assets/5485/preise-2026-tweschlikon_maschinenlesbar.json
- Live verification: 2026-12-14 with User-Agent `HomeAssistant-SEC-Energy/1.0`
- HTTP result: 200, `application/json`, no redirect, 43,831 bytes
- SHA-256: `cbae257f076e8a6d75cb4ec75853923a6a8f00563d5ea76d2d1d7842caf67c6e`
- Document: 49 tariffs; every tariff is valid from `2026-01-01` through `2026-12-31`
- Production processing: `validate_schema` returned no errors and `resolve_document` selected this URL for 2026

The JSON bytes are the unmodified response preserved in parent task
`t_626dc069`. Tests in `test_sec_source_regressions.py` use only this local
fixture and simulated fetch failures; they never access the network. The live
result above is evidence for the fixture, not a live health check performed by
the unit test suite.
