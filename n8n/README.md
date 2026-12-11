# n8n workflow templates for Google Maps data

Three ready-to-import [n8n](https://n8n.io/) workflows built on the [MapExporter Google Maps API](https://mapexporter.app/google-maps-scraper-api/) and its Streamable HTTP MCP server. Every file is a standard n8n workflow export with sticky notes that explain setup, quota rules and customization. No credentials, API keys or spreadsheet IDs are included.

| Template | What it does | Trigger | Destination |
| --- | --- | --- | --- |
| [`google-maps-leads-emails-to-sheets.json`](google-maps-leads-emails-to-sheets.json) | Scrape Google Maps business leads with public website emails and social links, deduplicated on `place_id` | Form (business type + location) | Google Sheets |
| [`monitor-low-star-google-maps-reviews-to-slack.json`](monitor-low-star-google-maps-reviews-to-slack.json) | Read the newest reviews of a place with cursor pagination and alert on recent low-star reviews without an owner reply | Daily schedule | Slack |
| [`google-maps-ai-lead-research-mcp-agent.json`](google-maps-ai-lead-research-mcp-agent.json) | Chat with an AI Agent that calls `search_places`, `list_reviews` and `list_photos` through the MCP Client Tool | Chat message | n8n chat |

## Import a template

1. In n8n, create an empty workflow and open the `⋯` menu → **Import from URL…**, then paste one of these links:
   - `https://raw.githubusercontent.com/Elvarenti/google-maps-scraper-examples/main/n8n/google-maps-leads-emails-to-sheets.json`
   - `https://raw.githubusercontent.com/Elvarenti/google-maps-scraper-examples/main/n8n/monitor-low-star-google-maps-reviews-to-slack.json`
   - `https://raw.githubusercontent.com/Elvarenti/google-maps-scraper-examples/main/n8n/google-maps-ai-lead-research-mcp-agent.json`

   The same files are mirrored at `https://mapexporter.app/templates/n8n/<file>.json`. You can also download a file from this folder and use **Import from File…**.
2. Create a free API key on the [API dashboard](https://mapexporter.app/dashboard/api/) (keys start with `maps_`).
3. In n8n, create a **Header Auth** credential with Name `Authorization` and Value `Bearer maps_YOUR_KEY`, and select it in each MapExporter HTTP Request or MCP Client Tool node.
4. Connect the destination credentials the template uses (Google Sheets, Slack or OpenAI) and follow the yellow sticky note on the canvas.

## API details the templates rely on

- Endpoints: `POST https://api.mapexporter.app/api/external/maps/search`, `/reviews` and `/photos`; MCP at `https://api.mapexporter.app/mcp/` (trailing slash required, Server Transport **HTTP Streamable**).
- Responses are `{code, data, msg}`. Only `code` `10000` is success; other business errors come back with HTTP 200, so each template checks `code` in an IF node. HTTP 401 and network errors leave the HTTP node through its error output.
- HTTP Request and MCP Client Tool timeouts are `200000` ms: review and photo calls can use a 180-second media budget, and `extra: true` email enrichment adds up to 25 seconds to a search.
- `page` (1–10) is the number of result pages one search collects, about 20 places each. It is not an offset, so do not loop it.
- Reviews use `sort_by` 1 relevant, 2 newest, 3 highest, 4 lowest, and need a hexadecimal `fid` (`0x…:0x…`) from a search result, not a `ChIJ…` Place ID. Pass `data.next_cursor` back as `cursor` with the same `fid`, `sort_by` and `hl`.
- Each successful call or MCP tool call uses one request from the monthly quota (Free plan: 20 requests). Failed calls are not counted.

## Check the files

```sh
python3 n8n/validate_templates.py
```

The script checks that each file is valid JSON with the n8n top-level keys, that every connection points at an existing node, that no credentials or secrets are embedded, and that nodes and sticky notes do not overlap on the canvas.

## Learn more

- [How to scrape Google Maps with n8n](https://mapexporter.app/guides/scrape-google-maps-n8n/): step-by-step guide for the HTTP Request path, the reviews cursor loop and the MCP Client Tool.
- [Google Maps Scraper API](https://mapexporter.app/google-maps-scraper-api/): fields, pricing and limits.
- [Google Maps Scraper MCP](https://mapexporter.app/google-maps-scraper-mcp/): MCP server setup for other clients.
