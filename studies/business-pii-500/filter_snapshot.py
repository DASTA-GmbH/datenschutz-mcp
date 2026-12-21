"""Find sensitive spans and replace the union of overlaps in one pass."""

import ipaddress
import unicodedata
from collections import Counter
from time import monotonic

import regex


class InputError(ValueError):
    """Only fixed messages, safe to show to the client."""


# Labels consume the rest of their field deliberately. A false positive is
# preferable to leaking a surname or the second half of a street address.
RULES = {
    "PERSON": r"\b(?:name|full name|vorname|nachname|ansprechpartner(?:in)?|contact person|kontaktperson|mitarbeiter(?:in)?)\b",
    "ADDRESS": r"\b(?:anschrift|adresse|straße|strasse|address|street)\b",
    "BIRTH": r"\b(?:geburtsdatum|geboren am|date of birth|dob)\b",
    "ID": r"\b(?:kunden(?:nummer|[- ]?nr\.?)|personalnummer|customer[ -]?(?:id|number)|employee[ -]?id|steuer[- ]?id|tax id|versicherungsnummer)(?!\w)",
}
FLAGS = regex.IGNORECASE | regex.VERSION1
LABELS = {
    category: regex.compile(prefix + r"[ \t]*[:=][ \t]*+(?P<value>[^;|\r\n]+)", FLAGS)
    for category, prefix in RULES.items()
}
PATTERNS = {
    "EMAIL": r"(?<![\w.+%-])[\w.!#$%&'*+/=?^_`{|}~-]++@[\w-]++(?:\.[\w-]++)+",
    "IBAN": r"(?<!\w)(?:DE(?:[ -]?\d){20}|AT(?:[ -]?\d){18}|CH(?:[ -]?\d){7}(?:[ -]?[A-Z0-9]){12})(?!\w)",
    "IP": r"(?<![\w.:])(?:\d{1,3}\.){3}\d{1,3}(?!\w)|(?<![\w:])(?:[a-f0-9]{0,4}:){2,8}[a-f0-9:.]{0,39}(?!\w)",
    "PHONE": r"(?<![\w.])(?:\+|00|0|\(0)(?:[\t ()./\-]{0,4}\d){6,20}(?!\d)",
}
COMPILED = {key: regex.compile(value, FLAGS) for key, value in PATTERNS.items()}


def normalized(text: str) -> str:
    return unicodedata.normalize("NFC", text)


class Filter:
    def __init__(self, mode: str, terms: list[str]):
        self.mode = mode
        self.counts = Counter()
        self.tokens = {}
        self.seq = Counter()
        self.deadline = monotonic() + 4
        self.patterns = COMPILED.copy()
        if terms:
            self.patterns["CUSTOM"] = regex.compile(r"\L<terms>", FLAGS, terms=terms)

    def remaining(self):
        left = self.deadline - monotonic()
        if left <= 0:
            raise TimeoutError
        return left

    def spans(self, text):
        for kind, rule in LABELS.items():
            for match in rule.finditer(text, timeout=self.remaining()):
                yield (*match.span("value"), kind)
        for kind, rule in self.patterns.items():
            for match in rule.finditer(text, overlapped=kind == "CUSTOM", timeout=self.remaining()):
                end = match.end()
                if kind == "IP":
                    value = match.group().rstrip(".")
                    try:
                        ipaddress.ip_address(value)
                    except ValueError:
                        continue
                    end = match.start() + len(value)
                yield (match.start(), end, kind)

    def replace(self, value, kind):
        self.counts[kind] += 1
        if self.mode != "pseudonymize":
            return "[REDACTED]"
        key = kind, value
        if key not in self.tokens:
            self.seq[kind] += 1
            self.tokens[key] = f"[{kind}_{self.seq[kind]}]"
        return self.tokens[key]

    def apply(self, text: str) -> str:
        hits = []
        for start, end, kind in sorted(self.spans(text)):
            if hits and start < hits[-1][1]:
                a, b, first = hits[-1]
                # Never expose a suffix when another rule crosses this boundary.
                hits[-1] = (a, max(b, end), first if end <= b else "COMBINED")
            else:
                hits.append((start, end, kind))
        parts = []
        pos = 0
        for start, end, kind in hits:
            parts.extend((text[pos:start], self.replace(text[start:end], kind)))
            pos = end
        parts.append(text[pos:])
        return "".join(parts)
