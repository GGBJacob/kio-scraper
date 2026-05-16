import re

UZASADNIENIE_RE = re.compile(
    r'U\s*z\s*a\s*s\s*a\s*d\s*n\s*i\s*e\s*n\s*i\s*e',
    re.IGNORECASE
)

PROTOKOLANT_RE = re.compile(
    r'Protokolant(?:ci)?\s*:\s*(.+)',
    re.IGNORECASE
)