from dataclasses import dataclass


@dataclass
class ExtractionReport:
    judgment_id: str | int
    ok: bool

    has_tresc: bool
    has_uzasadnienie: bool
    has_judges: bool
    has_protokolant: bool

    warnings: list[str]