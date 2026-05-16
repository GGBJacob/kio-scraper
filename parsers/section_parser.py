import re
from bs4 import BeautifulSoup


UZASADNIENIE_RE = re.compile(
    r'U\s*z\s*a\s*s\s*a\s*d\s*n\s*i\s*e\s*n\s*i\s*e',
    re.IGNORECASE
)


def normalize_text(text: str) -> str:
    text = re.sub(r'\r', '', text)
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n+', '\n', text)
    return text.strip()


def extract_sections(html: str) -> dict:
    soup = BeautifulSoup(html, 'lxml')

    body = soup.select_one('div.body')
    if not body:
        return {
            "tresc": None,
            "uzasadnienie": None,
        }

    text = body.get_text("\n")

    match = UZASADNIENIE_RE.search(text)

    if not match:
        return {
            "tresc": normalize_text(text),
            "uzasadnienie": None,
        }

    tresc = text[:match.start()]
    uzasadnienie = text[match.end():]

    return {
        "tresc": normalize_text(tresc),
        "uzasadnienie": normalize_text(uzasadnienie),
    }