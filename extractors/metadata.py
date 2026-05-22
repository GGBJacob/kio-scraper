from bs4 import BeautifulSoup

from extractors.patterns import PROTOKOLANT_RE


def extract_protokolant(text: str):
    match = PROTOKOLANT_RE.search(text)

    if not match:
        return None

    return match.group(1).strip()


def extract_regulations(html: str):
    soup = BeautifulSoup(html, "lxml")

    regulations = []

    referenced = soup.select_one("ol.referencedRegulations")

    if referenced:
        for li in referenced.select("li.referencedRegulation"):
            text = li.get_text(" ", strip=True)

            if text:
                regulations.append(text)

    return regulations
