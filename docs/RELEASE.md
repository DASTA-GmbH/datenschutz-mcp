## DASTA Datenschutz MCP 0.1.0

Review the exact output locally before sharing it with an MCP client. Start with the fictional ticket and CSV examples. Detection is rule-based and can miss sensitive information.

[English guide](https://github.com/DASTA-GmbH/datenschutz-mcp/blob/v0.1.0/README.md) · [Deutsche Anleitung](https://github.com/DASTA-GmbH/datenschutz-mcp/blob/v0.1.0/README.de.md)

### Install the Linux AMD64 Docker image

Download the image archive and SHA256SUMS to the same folder and run the following commands on Linux.

```sh
grep '  datenschutz-mcp-0.1.0-linux-amd64.tar.gz$' SHA256SUMS | sha256sum -c -
docker load -i datenschutz-mcp-0.1.0-linux-amd64.tar.gz
docker run --rm --network=none dasta-datenschutz-mcp:0.1.0 --help
```

The optional unsigned MCPB bundle launches the local Docker image through Node.js. Extract the source archive for the examples, including the hidden policy file. Select only a dedicated directory and keep it outside the client’s other file permissions. No hosted endpoint. The Python wheel needs Python 3.12+ on Linux and its dependencies.
