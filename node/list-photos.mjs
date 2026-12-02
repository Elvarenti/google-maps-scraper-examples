// Usage: node --env-file=../.env list-photos.mjs <fid> [maxResults]
// Delivery is partial by design: read returned_count and reason.
import { call } from './mapexporter.mjs'

const [fid, maxResults = '50'] = process.argv.slice(2)
if (!fid) throw new Error('Usage: node list-photos.mjs <fid> [maxResults]')

const data = await call('photos', { fid, max_results: Number(maxResults) })
for (const photo of data.photos) console.log(photo.url)
// reported_total is what Google reports (may be null), not a verified album size.
console.log(`returned=${data.returned_count} reported_total=${data.reported_total} reason=${data.reason}`)
