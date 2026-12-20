import csv
import io
import json
import os

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from datenschutz_mcp.app import list_documents, pseudonymize_document, redact_document, scan_document
from datenschutz_mcp.documents import MAX_INPUT, run


@pytest.fixture
def inbox(tmp_path, monkeypatch):
    monkeypatch.setenv("DATENSCHUTZ_INBOX", str(tmp_path))
    return tmp_path


def config(root, **spec):
    data = {"documents": {"test": {"file": "hidden.txt", **spec}}}
    (root / ".dasta.json").write_text(json.dumps(data))


def test_default_deny(inbox):
    (inbox / "hidden.txt").write_text("Sensitive context alex@example.org")
    config(inbox)
    assert list_documents() == {"documents": ["test"]}
    result = scan_document("test")
    assert result["counts"] == {"EMAIL": 1}
    for secret in ["Sensitive", "alex", "hidden.txt", "sha256", 'content":']:
        assert secret not in json.dumps(result)
    for tool in [redact_document, pseudonymize_document]:
        with pytest.raises(ToolError, match="not approved"):
            tool("test")


def test_change_invalidates_review(inbox):
    f = inbox / "hidden.txt"
    f.write_text("Call alex@example.org")
    config(inbox)
    digest = run("test", "redact", local_preview=True)["approval_sha256"]
    config(inbox, approved={"redact": digest})
    result = redact_document("test")
    assert result["content"] == "Call [REDACTED]" and "approval_sha256" not in result
    with pytest.raises(ToolError):
        pseudonymize_document("test")
    f.write_text("Call alex@example.org now")
    with pytest.raises(ToolError, match="not approved"):
        redact_document("test")


@pytest.mark.parametrize(
    "name",
    [
        "../hidden.txt",
        "/etc/passwd",
        "sub/hidden.txt",
        ".dasta.json",
        "hidden.PDF",
        "foo\\bar.txt",
        "x.txt\x00",
    ],
)
def test_unsafe_policy(inbox, name):
    config(inbox, file=name)
    with pytest.raises(ToolError):
        list_documents()


@pytest.mark.parametrize("arg", ["hidden.txt", "../test", "local", "Test", "/root"])
def test_unknown_alias(inbox, arg):
    config(inbox)
    with pytest.raises(ToolError):
        scan_document(arg)


@pytest.mark.parametrize("raw", [b"\xff", b"\x00", b"x" * (MAX_INPUT + 1)])
def test_bad_files(inbox, raw):
    config(inbox)
    (inbox / "hidden.txt").write_bytes(raw)
    with pytest.raises(ToolError):
        scan_document("test")


@pytest.mark.parametrize("link", ["symlink", "hardlink", "fifo"])
def test_links(inbox, link):
    config(inbox)
    target = inbox / "private.txt"
    target.write_text("confidential")
    f = inbox / "hidden.txt"
    if link == "symlink":
        f.symlink_to(target)
    elif link == "hardlink":
        f.hardlink_to(target)
    else:
        os.mkfifo(f)
    with pytest.raises(ToolError) as err:
        scan_document("test")
    assert "private" not in str(err.value)


@pytest.mark.parametrize(
    "bad",
    [
        "{}",
        '{"documents":{},"documents":{}}',
        '{"terms":["SECRET"]',
        '{"documents":{"test":{"file":"a.txt","share":true}}}',
    ],
)
def test_policy(inbox, bad):
    (inbox / ".dasta.json").write_text(bad)
    with pytest.raises(ToolError) as err:
        list_documents()
    assert "SECRET" not in str(err.value)


def test_csv(inbox):
    config(inbox, file="x.csv", filter_columns=["note"])
    (inbox / "x.csv").write_text('private,note\nAlex,"One, alex@example.org"\nBea, =1+2\n')
    result = run("test", "pseudonymize", local_preview=True)
    rows = list(csv.reader(io.StringIO(result["content"])))
    assert rows == [["column_1", "column_2"], ["[REDACTED]", "One, [EMAIL_1]"], ["[REDACTED]", "' =1+2"]]
    assert result["counts"] == {"COLUMN": 2, "EMAIL": 1}


def test_csv_all_suppressed(inbox):
    config(inbox, file="x.csv")
    (inbox / "x.csv").write_text("name,task\nSensitive,secret\n")
    assert run("test", "redact", local_preview=True)["content"].count("[REDACTED]") == 2


@pytest.mark.parametrize("data", ["a,a\na,b", "a,b\na", "a,b\n1,2,3", 'a,b\n"oops', "c,d\n1,2", ""])
def test_bad_csv(inbox, data):
    config(inbox, file="x.csv", filter_columns=["a"])
    (inbox / "x.csv").write_text(data)
    with pytest.raises(ToolError):
        scan_document("test")


def test_missing_inbox(monkeypatch):
    monkeypatch.delenv("DATENSCHUTZ_INBOX", raising=False)
    with pytest.raises(ToolError):
        list_documents()
