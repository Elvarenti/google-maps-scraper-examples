# Google Maps Scraper API & MCP examples

Runnable Python and Node.js examples for the [MapExporter](https://mapexporter.app/) Google Maps API and MCP server: search businesses, page through reviews, get public photo URLs, connect Claude Code, Cursor, VS Code or Codex to the same tools over MCP, and import ready-made [n8n workflow templates](n8n/).

The examples use only the standard library (Python 3.9+) or built-in `fetch` (Node.js 18+). Nothing to install.

| What | Docs |
| --- | --- |
| Search places (name, address, phone, website, rating, hours, coordinates, Place ID, fid; optional emails and social profiles) | [Google Maps Scraper API](https://mapexporter.app/google-maps-scraper-api/) |
| Reviews by fid, with a cursor | [Google Maps Reviews API](https://mapexporter.app/google-maps-reviews-scraper-api/) |
| Public photo URLs by fid | [Google Maps Photos API](https://mapexporter.app/google-maps-photos-api/) |
| The same three tools for AI assistants | [Google Maps Scraper MCP](https://mapexporter.app/google-maps-scraper-mcp/) |
| Machine-readable spec | [openapi.json](https://mapexporter.app/openapi.json) |
| Importable n8n workflows (leads to Google Sheets, review alerts to Slack, MCP AI agent) | [`n8n/`](n8n/) · [n8n guide](https://mapexporter.app/guides/scrape-google-maps-n8n/) |

## 1. Get an API key

Sign in and generate a key on the [API dashboard](https://mapexporter.app/dashboard/api/). Keys start with `maps_`; each account has one key, and generating a new one revokes the old one.

The Free plan includes 20 requests per month. Every successful call to search, reviews or photos uses one request, whatever the page count or number of photos returned; failed calls are not counted. Paid plans are listed on the [pricing page](https://mapexporter.app/pricing/).

```sh
cp .env.example .env   # then paste your key into .env
```

## 2. Connect an MCP client

The MCP server is `https://api.mapexporter.app/mcp/` (Streamable HTTP, trailing slash required). It exposes `search_places`, `list_reviews` and `list_photos`. Clients that support OAuth open a MapExporter sign-in page on first use, so no key is needed in the config.

**Claude Code**

```sh
claude mcp add --transport http mapexporter https://api.mapexporter.app/mcp/
```

**Cursor** (`~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "mapexporter": {
      "url": "https://api.mapexporter.app/mcp/"
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`)

```json
{
  "servers": {
    "mapexporter": {
      "type": "http",
      "url": "https://api.mapexporter.app/mcp/"
    }
  }
}
```

**Codex**

```sh
codex mcp add mapexporter --url https://api.mapexporter.app/mcp/
codex mcp login mapexporter
```

**Clients without OAuth**: send the API key as a header instead.

```json
{
  "url": "https://api.mapexporter.app/mcp/",
  "headers": {
    "Authorization": "Bearer YOUR_API_KEY"
  }
}
```

Then ask in plain language, for example: *"Find dentists in Austin with a rating below 4, then show the five newest reviews of the first one."*

Non-developers using the Claude or ChatGPT apps can follow the [connector guide](https://mapexporter.app/guides/use-google-maps-data-in-claude-and-chatgpt/).

To see the tool schemas without an account:

```sh
sh mcp/list-tools.sh
```

## 3. Call the REST API

### Python

Prefer a package? The official Python SDK [Elvarenti/mapexporter-python](https://github.com/Elvarenti/mapexporter-python) wraps the same three endpoints with zero dependencies, follows review cursors for you and writes spreadsheet-safe CSV. The scripts below show the raw HTTP calls.

```sh
set -a; . ./.env; set +a
cd python
python search_places.py "coffee shop in Portland" --pages 2   # writes places.csv
python list_reviews.py "<fid from places.csv>" --sort 2         # writes reviews.jsonl
python list_photos.py "<fid>" --max 20
```

### Node.js

```sh
cd node
node --env-file=../.env search-places.mjs "coffee shop in Portland" 2   # writes places.json
node --env-file=../.env list-reviews.mjs "<fid>" 3 2                    # 3 pages, newest first
node --env-file=../.env list-photos.mjs "<fid>" 20
```

On a python.org install of Python for macOS, run `Install Certificates.command` once if you see `CERTIFICATE_VERIFY_FAILED`. If you write your own client with `urllib`, set a `User-Agent` header as `mapexporter.py` does: the default `Python-urllib` agent is rejected with HTTP 403.

`--env-file` needs Node.js 20.6+. On Node.js 18, export `MAPEXPORTER_API_KEY` in your shell instead.

### curl

```sh
curl https://api.mapexporter.app/api/external/maps/search \
  -H "Authorization: Bearer $MAPEXPORTER_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"q": "coffee shop in Portland", "page": 1}'
```

## 4. Import n8n workflow templates

The [`n8n/`](n8n/) folder has three workflow JSON files with setup sticky notes and no embedded credentials:

- [`google-maps-leads-emails-to-sheets.json`](n8n/google-maps-leads-emails-to-sheets.json): scrape Google Maps business leads and public website emails into Google Sheets, deduplicated on `place_id`.
- [`monitor-low-star-google-maps-reviews-to-slack.json`](n8n/monitor-low-star-google-maps-reviews-to-slack.json): check the newest reviews of a place every day with cursor pagination and alert Slack on recent low-star reviews without an owner reply.
- [`google-maps-ai-lead-research-mcp-agent.json`](n8n/google-maps-ai-lead-research-mcp-agent.json): an n8n AI Agent that calls `search_places`, `list_reviews` and `list_photos` through the MCP Client Tool.

In n8n, use **Import from URL…** with `https://raw.githubusercontent.com/Elvarenti/google-maps-scraper-examples/main/n8n/<file>.json` (also mirrored at `https://mapexporter.app/templates/n8n/<file>.json`) or **Import from File…**, then add a Header Auth credential (`Authorization: Bearer maps_YOUR_KEY`). See [n8n/README.md](n8n/README.md) and the [n8n guide](https://mapexporter.app/guides/scrape-google-maps-n8n/).

## Request and response reference

All three endpoints are `POST` with a JSON body and return `{code, data, msg}`. `code` `10000` means success.

| Endpoint | Body | `data` |
| --- | --- | --- |
| `/api/external/maps/search` | `q` (required), `page` 1–10 (pages to collect, about 20 places each; default 1), `hl` (default `en`), `ll` (`@lat,lng,zoom`), `extra` (default `false`) | `places[]`, `partial`, `warnings[]` |
| `/api/external/maps/reviews` | `fid` (required), `cursor`, `sort_by` 1 relevant / 2 newest / 3 highest / 4 lowest, `hl` | `reviews[]`, `next_cursor` (null on the last page) |
| `/api/external/maps/photos` | `fid` (required), `max_results` (default 200) | `photos[{url}]`, `returned_count`, `reported_total`, `status`, `reason` |

Notes from the API contract:

- `extra=true` visits each business website to add `emails` and `medias` (social profiles). It makes the search slower; set client timeouts to a few minutes, as these examples do.
- `fid` looks like `0x89c259af...:0x5b...` and is returned by search. For a single place URL, the free [Place ID Finder](https://mapexporter.app/tools/place-id-finder/) extracts it in the browser.
- When you pass `cursor` back, keep `fid`, `sort_by` and `hl` the same as the previous call.
- Photos are a partial delivery by design: `status` is always `partial`, `reason` explains where it stopped, and `reported_total` is the count Google reports (or `null`), not a verified album size.
- An invalid or missing key returns HTTP 401. Other errors return HTTP 200 with a non-10000 `code` and a readable `msg`, for example `31201` when the monthly quota is used up and `999` for invalid parameters.

Full field lists are in the [OpenAPI spec](https://mapexporter.app/openapi.json).

## Related

- [mapexporter-python](https://github.com/Elvarenti/mapexporter-python): official zero-dependency Python SDK and CLI.
- [google-maps-scraper-mcp](https://github.com/Elvarenti/google-maps-scraper-mcp): stdio MCP server and CLI for clients without Streamable HTTP.
- [How to scrape Google Maps with Python](https://mapexporter.app/guides/scrape-google-maps-python/): step-by-step guide with pagination, CSV export and troubleshooting.
- [How to scrape Google Maps with n8n](https://mapexporter.app/guides/scrape-google-maps-n8n/): HTTP Request, reviews cursor loop and MCP Client Tool walkthrough for the templates in `n8n/`.

## Related free tools

- [Bulk Keywords Generator](https://mapexporter.app/tools/bulk-keywords-generator/): build keyword × city query lists for batch searches.
- [Merge CSV Files Online](https://mapexporter.app/tools/merge-csv-files-online/): combine several `places.csv` exports.
- [Review Link Generator](https://mapexporter.app/tools/review-link-generator/): turn a Maps place URL into a direct review link.

Prefer a UI? The [Chrome extension](https://mapexporter.app/extension/) and the cloud [Online Scraper](https://mapexporter.app/online-scraper/) export the same data to CSV without code.

## License

MIT. MapExporter is not affiliated with Google. Use the data in line with applicable law and the [MapExporter Terms](https://mapexporter.app/terms/).
