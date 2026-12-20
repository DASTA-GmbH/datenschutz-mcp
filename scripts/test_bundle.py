"""Integration check for the packaged bridge. Requires Docker, Node and the local image."""

import asyncio
import tempfile
from pathlib import Path
from zipfile import ZipFile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check():
    with tempfile.TemporaryDirectory() as work:
        entry = Path(work, "index.js")
        with ZipFile("datenschutz-mcp.mcpb") as archive:
            entry.write_bytes(archive.read("server/index.js"))
        cmd = StdioServerParameters(
            command="node", args=[str(entry)], env={"DASTA_INBOX": str(Path("examples").resolve())}
        )
        async with (
            stdio_client(cmd) as (read, write),
            ClientSession(read, write, read_timeout_seconds=45) as session,
        ):
            await session.initialize()
            assert len((await session.list_tools()).tools) == 4
            for name, args, field in [
                ("list_documents", {}, "documents"),
                ("scan_document", {"document": "local"}, "counts"),
                ("redact_document", {"document": "orders"}, "content"),
                ("pseudonymize_document", {"document": "ticket"}, "content"),
            ]:
                response = await session.call_tool(name, args)
                assert not response.is_error and field in response.structured_content
                assert "lina@example.org" not in str(response)
                print(name, "OK")
            result = await session.call_tool("redact_document", {"document": "local"})
            assert result.is_error and "night shift" not in str(result)
            print("Unapproved result blocked")


if __name__ == "__main__":
    asyncio.run(check())
