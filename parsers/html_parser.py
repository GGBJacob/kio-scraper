from records.ExtractionReport import ExtractionReport
from extractors.sections import extract_sections
from extractors.metadata import extract_protokolant


def parse_document(html: str):
    sections = extract_sections(html)

    return {
        **sections,
        "protokolant": extract_protokolant(
            sections["tresc"]
        ),
    }


def build_report(judgment_id, parsed) -> ExtractionReport:
    warnings = []

    if not parsed.get("tresc"):
        warnings.append("missing_tresc")

    if not parsed.get("uzasadnienie"):
        warnings.append("missing_uzasadnienie")

    if not parsed.get("judges"):
        warnings.append("missing_judges")

    if not parsed.get("protokolant"):
        warnings.append("missing_protokolant")

    return ExtractionReport(
        judgment_id=judgment_id,
        ok=len(warnings) == 0,
        has_tresc=bool(parsed.get("tresc")),
        has_uzasadnienie=bool(parsed.get("uzasadnienie")),
        has_judges=bool(parsed.get("judges")),
        has_protokolant=bool(parsed.get("protokolant")),
        warnings=warnings,
    )
