// Minimal MapExporter REST client (Node.js 18+, no dependencies).

const API_BASE = 'https://api.mapexporter.app/api/external/maps'
const SUCCESS = 10000
// Search with extra=true, reviews and photos can take a few minutes server-side.
const TIMEOUT_MS = 200_000

export async function call(endpoint, body) {
  const apiKey = process.env.MAPEXPORTER_API_KEY
  if (!apiKey) throw new Error('Set MAPEXPORTER_API_KEY (see .env.example).')
  const response = await fetch(`${API_BASE}/${endpoint}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(TIMEOUT_MS)
  })
  // 401 (bad key) and business errors (HTTP 200) both use the {code, data, msg} envelope.
  const payload = await response.json()
  if (payload.code !== SUCCESS) throw new Error(`${endpoint}: code=${payload.code} msg=${payload.msg}`)
  return payload.data
}
