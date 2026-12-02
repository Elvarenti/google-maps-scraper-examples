#!/usr/bin/env sh
# List the MCP tools and their input schemas. tools/list works without credentials.
curl -s https://api.mapexporter.app/mcp/ \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
