# NationsDocs Agent Data

<!-- mcp-name: io.github.MWAJID555/nationsdocs-agent-data -->

MCP server exposing the NationsDocs clerical document-drafting catalogue
(56 services: USA, UK, Canada, Pakistan, 14 each) to AI agents, so an
agent helping a user can find the right document service, stated price,
included documents and order page at [nationsdocs.com](https://nationsdocs.com).

Data: `data/services.json` (prices live-verified 10 Dec 2026; the live
site is the truth). Own catalogue data, no bank details, no personal
data. NationsDocs is a non-attorney clerical service, not legal advice;
every response carries that disclaimer.

## Tools

- `search_services(query, country, limit)` — e.g. query "invoice",
  country "UK"
- `get_service(service_id)` — e.g. `uk-4`, `pakistan-14`
- `catalogue_stats()` — counts by country and currency

## Run

```bash
python3 server.py          # MCP over stdio, zero dependencies
python3 tests/test_server.py
```

MCP client config:

```json
{"mcpServers": {"nationsdocs-agent-data": {"command": "python3", "args": ["server.py"]}}}
```

License: MIT
