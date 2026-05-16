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



