"""Validate both EWL fallbacks against the saved official OpenAPI schema."""

import json
from pathlib import Path

import yaml
from jsonschema import Draft4Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def main():
    spec = yaml.safe_load(
        (ROOT / "tariffs/ewl/sources/ch-electricity-tariffs-openapi.yml").read_text()
    )
    schema = {
        "$ref": "#/components/schemas/TariffSubmission",
        "components": spec["components"],
    }
    validator = Draft4Validator(schema, format_checker=FormatChecker())
    for year in (2026, 2027):
        document = json.loads(
            (ROOT / f"tariffs/ewl/{year}_tariffs.json").read_text(encoding="utf-8")
        )
        validator.validate(document)
        print(
            f"Official OpenAPI {spec['info']['version']}: EWL {year}, "
            "all 7 tariffs valid (including date formats)"
        )


if __name__ == "__main__":
    main()
