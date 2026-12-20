import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[1]
ENV = {"DATENSCHUTZ_INBOX": str(ROOT / "examples"), "PYTHONPATH": str(ROOT / "src")}


def test_cli():
    p = subprocess.run(
        [sys.executable, "-m", "datenschutz_mcp.app", "redact", "local"],
        capture_output=True,
        env={**os.environ, **ENV},
        check=True,
    )
    data = json.loads(p.stdout)
    assert "Alex" not in data["content"]
    assert "night shift" in data["content"]
    assert len(data["approval_sha256"]) == 64


def test_stdio():
    async def check():
        cmd = StdioServerParameters(command=sys.executable, args=["-m", "datenschutz_mcp.app"], env=ENV)
        async with (
            stdio_client(cmd) as (read, write),
            ClientSession(read, write, read_timeout_seconds=15) as session,
        ):
            await session.initialize()
            tools = (await session.list_tools()).tools
            assert len(tools) == 4 and all(t.annotations.read_only_hint for t in tools)
            listing = await session.call_tool("list_documents", {})
            assert listing.structured_content["documents"] == ["local", "orders", "ticket"]
            counts = await session.call_tool("scan_document", {"document": "ticket"})
            assert counts.structured_content["counts"] == {"CUSTOM": 2, "PHONE": 1, "EMAIL": 2}
            for alias in ["ticket", "orders"]:
                for tool in ["redact_document", "pseudonymize_document"]:
                    result = await session.call_tool(tool, {"document": alias})
                    assert not result.is_error
                    assert "lina@example" not in str(result).lower()
                    assert "approval_sha256" not in str(result)
                    content = result.structured_content["content"]
                    assert ("[EMAIL_1]" in content) == tool.startswith("pseudo")
                    if alias == "ticket" and tool.startswith("pseudo"):
                        assert content.count("[EMAIL_1]") == 2
            for alias in ["local", "../ticket", "ticket.txt"]:
                result = await session.call_tool("redact_document", {"document": alias})
                assert result.is_error
                assert "night shift" not in str(result)

    asyncio.run(check())
