# n8n Creator Hub submission copy

Ready-to-paste titles, categories and descriptions for submitting the three templates in this folder at [creators.n8n.io](https://creators.n8n.io/). Upload or paste the matching JSON file for each one.

---

## 1. google-maps-leads-emails-to-sheets.json

**Title:** Scrape Google Maps Business Leads & Website Emails to Google Sheets

**Categories:** Lead Generation, Sales

**Description:**

### Who's it for
Agencies, SDRs and local-service marketers who need a clean list of businesses from Google Maps with phone numbers, websites, public emails and social profiles, without running a headless browser.

### How it works
1. A Form Trigger asks for a business type (for example `dental clinic`) and a location (for example `Austin, TX`).
2. An HTTP Request node calls the MapExporter Google Maps API (`POST /api/external/maps/search`) with `extra: true`, which adds public emails and social links found on each business website on a best-effort basis.
3. An IF node continues only when the response `code` is `10000`; HTTP errors and business errors go to an error branch.
4. Split Out turns `data.places` into one item per business, and Edit Fields flattens emails, categories and social links into text columns.
5. Google Sheets appends new rows or updates existing ones, matched on `place_id`, so reruns do not create duplicates.

### How to set up
1. Create a free API key at https://mapexporter.app/dashboard/api/ (100 requests per month, no card).
2. Create a Header Auth credential in n8n: Name `Authorization`, Value `Bearer maps_YOUR_KEY`, and select it in the **Search Google Maps** node.
3. Create a Google Sheet with the header row `name, categories, phone, website, emails, social_links, full_address, rating, reviews, google_maps_url, place_id, fid`.
4. Connect Google Sheets in **Save Leads to Google Sheets** and choose the document and sheet.
5. Open the form test URL and submit a search.

### Requirements
- MapExporter API key (free plan available; paid plans add more monthly requests)
- Google Sheets account

### How to customize
- Raise `page` (1–10) in the JSON body to collect more result pages in the same single request.
- Add `ll` (`@lat,lng,zoom`) to focus on a map area, or change `hl` for another language.
- Replace Google Sheets with Airtable, HubSpot or another CRM node.

---

## 2. monitor-low-star-google-maps-reviews-to-slack.json

**Title:** Monitor Low-Star Google Maps Reviews with Cursor Pagination to Slack

**Categories:** Marketing, Customer Support

**Description:**

### Who's it for
Business owners, reputation managers and agencies who want to react quickly when a place receives a new low-star Google Maps review that nobody has answered.

### How it works
1. A Schedule Trigger runs every day at 9:00.
2. **Monitor Settings** holds the place `fid`, the star threshold (`max_rating`, default 2), a look-back window and a page cap.
3. An HTTP Request node calls the MapExporter Reviews API (`POST /api/external/maps/reviews`) with `sort_by: 2` (newest first), up to 60 reviews per page.
4. After an IF check on `code === 10000`, one branch splits out `data.reviews`, keeps reviews at or below the threshold with no owner reply inside the window, and posts each one to Slack with rating, text, author and time.
5. A parallel branch reads `data.next_cursor` and loops back through a pass-through **Loop State** node while the page still reaches into the window and the page cap is not hit.

### How to set up
1. Create a free API key at https://mapexporter.app/dashboard/api/ and a Header Auth credential in n8n (Name `Authorization`, Value `Bearer maps_YOUR_KEY`). Select it in **Fetch Newest Reviews**.
2. Get the place `fid` (`0x…:0x…`) from a search result or with the free Place ID Finder at https://mapexporter.app/tools/place-id-finder/, and paste it into **Monitor Settings**.
3. Connect Slack in **Send Slack Alert** and pick a channel.
4. Run the workflow once, then activate it.

### Requirements
- MapExporter API key (free plan includes 100 requests/month; each review page is 1 request, so daily checks of one place use about 30 requests a month)
- Slack workspace

### How to customize
- Change `max_rating`, `lookback_hours` or `max_pages` in **Monitor Settings**.
- Send alerts to email, Microsoft Teams or a ticketing tool instead of Slack.
- Duplicate the workflow, or feed `fid` values from Google Sheets through Loop Over Items, to watch several places.

---

## 3. google-maps-ai-lead-research-mcp-agent.json

**Title:** Research Google Maps Leads with AI Agent, MCP & Google Sheets

**Categories:** AI, Lead Generation, Market Research

**Description:**

### Who's it for
Sales, SDR and market-research teams who want to research local businesses in plain language—such as "find specialty coffee roasters in Portland rated 4.6+ with a website, check their newest reviews for wholesale mentions, and save the shortlist"—and automatically write qualified leads and review insights into Google Sheets.

### How it works
1. **When chat message received** opens the n8n chat panel.
2. **Research Budget & Filters** sets default guardrails (`min_rating: 4.5`, `max_search_pages: 1`, `max_review_places: 3`) without editing a long system prompt.
3. **Lead Research Agent** plans the research with **OpenAI Chat Model** and **Window Buffer Memory**, calls `search_places`, `list_reviews` and `list_photos` over the **MapExporter MCP** remote server (`https://api.mapexporter.app/mcp/`, HTTP Streamable, 200,000 ms timeout), and returns `{ summary, shortlisted_leads[] }` via **Structured Lead Output**.
4. **Has Shortlisted Leads?** branches on whether any businesses matched:
   - **Save branch:** splits out `output.shortlisted_leads`, formats flat columns (`place_id` falls back to `fid` when Google omits a Place ID), appends or updates **Google Sheets** matched on `place_id`, aggregates the saved rows, and replies in chat with the Markdown insights plus saved-row count.
   - **Chat-only branch:** returns the Markdown summary directly when the user asks a follow-up question that saves no new rows.

### How to set up
1. Create a free API key at https://mapexporter.app/dashboard/api/ (100 requests per month, no card).
2. Create a Header Auth credential (Name `Authorization`, Value `Bearer maps_YOUR_KEY`) and select it in **MapExporter MCP**.
3. Add your OpenAI credential to **OpenAI Chat Model** (or swap in another chat model supporting structured outputs).
4. Create a Google Sheet with headers `name, categories, rating, reviews, phone, website, emails, social_links, full_address, review_highlights, google_maps_url, place_id, fid, researched_at`, then select the document and sheet in **Save Shortlist to Google Sheets**.
5. Click **Open chat** and send a research prompt.

### Requirements
- An n8n version whose MCP Client Tool supports the HTTP Streamable transport
- MapExporter API key (each successful tool call is 1 request; free plan includes 100 requests/month, failed calls cost 0)
- OpenAI API key (or another chat model) and a Google Sheets account

### How to customize
- Adjust `min_rating`, `max_search_pages` or `max_review_places` in **Research Budget & Filters**.
- Swap **Save Shortlist to Google Sheets** for Airtable, Notion, HubSpot or another CRM node.
- Restrict **Tools to include** in **MapExporter MCP** to `search_places` only for single-call runs.
