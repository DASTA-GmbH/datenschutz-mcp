FROM python:3.13-slim AS build
WORKDIR /build
COPY pyproject.toml README.md LICENSE NOTICE ./
COPY src/datenschutz_mcp/*.py ./src/datenschutz_mcp/
RUN pip install --no-cache-dir --prefix=/install .

FROM python:3.13-slim
LABEL io.modelcontextprotocol.server.name="io.github.DASTA-GmbH/datenschutz-mcp" org.opencontainers.image.source="https://github.com/DASTA-GmbH/datenschutz-mcp" org.opencontainers.image.version="0.1.0" org.opencontainers.image.licenses="Apache-2.0"
RUN mkdir /inbox
COPY --from=build /install/ /usr/local/
ENV DATENSCHUTZ_INBOX=/inbox PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
ENTRYPOINT ["datenschutz-mcp"]
