from dataclasses import dataclass


@dataclass
class ExtractionReport:
    judgment_id: str | int
    ok: bool
    warnings: list[str]


FIELD_RULES = {
    "id": None,
    "url": None,
    "typ": None,
    "sygnatury": None,
    "data_orzeczenia":None,
    "sklad_sedziowski":None,
    "przewodniczacy":None,
    "protokolant":None,
    "tresc": {
        "wyrok": "missing_tresc",
        "uzasadnienie": "missing_uzasadnienie"
    },
    "przepisy":None
}


def validate(parsed):
    warnings = []

    for field, subfields in FIELD_RULES.items():

        value = parsed.get(field)

        if value is None:
            warnings.append(f"missing_{field}")
            continue

        # handle nested fields
        if isinstance(subfields, dict):

            for subfield, warning in subfields.items():

                if not value.get(subfield):
                    warnings.append(warning)

    return warnings


def build_report(judgment_id, parsed) -> ExtractionReport:
    warnings = validate(parsed)

    return ExtractionReport(
        judgment_id=judgment_id,
        ok=len(warnings) == 0,
        warnings=warnings,
    )
