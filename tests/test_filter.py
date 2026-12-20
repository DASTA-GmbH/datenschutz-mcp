import pytest

from datenschutz_mcp.filter import Filter


@pytest.mark.parametrize(
    ("value", "kind"),
    [
        ("alex+s@example.org", "EMAIL"),
        ("übung@beispiel.de", "EMAIL"),
        ("+49 (0) 30 0000-0000", "PHONE"),
        ("0621 0000000", "PHONE"),
        ("0041 00 000 00 00", "PHONE"),
        ("DE00 0000 0000 0000 0000 00", "IBAN"),
        ("AT00 0000 0000 0000 0000", "IBAN"),
        ("CH00 0000 0000 0000 0000 0", "IBAN"),
        ("192.0.2.5", "IP"),
        ("2001:db8::1", "IP"),
        ("::1", "IP"),
        ("::ffff:192.0.2.2", "IP"),
        ("198.51.100.84", "IP"),
    ],
)
def test_fields(value, kind):
    engine = Filter("pseudonymize", [])
    assert engine.apply(f"From {value}.") == f"From [{kind}_1]."
    assert engine.counts == {kind: 1}


@pytest.mark.parametrize(
    "label",
    [
        "Name",
        "Ansprechpartnerin",
        "Full Name",
        "Contact person",
        "Adresse",
        "Address",
        "Geburtsdatum",
        "Kunden-Nr.",
        "Personalnummer",
        "date of birth",
        "Tax ID",
        "Customer ID",
    ],
)
def test_labels(label):
    assert Filter("redact", []).apply(f"{label}: Alex Example; next") == f"{label}: [REDACTED]; next"


def test_overlap_merged():
    assert Filter("redact", ["Alex", "example.org team"]).apply("Alex@example.org team") == "[REDACTED]"


def test_custom_literal_and_casefold():
    assert Filter("redact", ["A+B", "Straße"]).apply("a+b und STRASSE") == "[REDACTED] und [REDACTED]"


def test_context():
    assert (
        Filter("redact", []).apply("Total 126.00 EUR, 2026-04-21, 14:30.")
        == "Total 126.00 EUR, 2026-04-21, 14:30."
    )


def test_scope():
    a = "a@example.org"
    b = "b@example.org"
    engine = Filter("pseudonymize", [])
    assert engine.apply(f"{a} {b} {a}") == "[EMAIL_1] [EMAIL_2] [EMAIL_1]"
    assert Filter("pseudonymize", []).apply(b) == "[EMAIL_1]"


def test_no_guessing():
    assert Filter("redact", []).apply("Alex Example called.") == "Alex Example called."
