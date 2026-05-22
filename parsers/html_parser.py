from records.ExtractionReport import ExtractionReport
from extractors.sections import extract_sections
from extractors.metadata import *


def parse_document(html: str):
    sections = extract_sections(html)
    przepisy = extract_regulations(html)
    protokolant = extract_protokolant(sections["tresc"])

    return {
        **sections,
        "przepisy":przepisy,
        "protokolant": protokolant,
    }



