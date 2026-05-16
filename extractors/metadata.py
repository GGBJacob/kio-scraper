from extractors.patterns import PROTOKOLANT_RE


def extract_protokolant(text: str):
    match = PROTOKOLANT_RE.search(text)

    if not match:
        return None

    return match.group(1).strip()