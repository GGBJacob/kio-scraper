from bs4 import BeautifulSoup

from extractors.patterns import UZASADNIENIE_RE
from extractors.normalization import normalize_whitespace


def extract_sections(html: str) -> dict:
    soup = BeautifulSoup(html, "lxml")

    body = soup.select_one("div.body")

    if not body:
        return {
            "tresc": None,
            "uzasadnienie": None,
        }

    text = body.get_text("\n")

    match = UZASADNIENIE_RE.search(text)

    if not match:
        return {
            "tresc": normalize_whitespace(text),
            "uzasadnienie": None,
        }

    return {
        "tresc": normalize_whitespace(text[:match.start()]),
        "uzasadnienie": normalize_whitespace(text[match.end():]),
    }