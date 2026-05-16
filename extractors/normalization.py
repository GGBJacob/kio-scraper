import re


def normalize_whitespace(text: str) -> str:
    text = re.sub(r'\r', '', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{2,}', '\n\n', text)
    return text.strip()


def normalize_header_spacing(text: str) -> str:
    return re.sub(
        r'(?<=\b\w)\s+(?=\w\b)',
        '',
        text
    )
