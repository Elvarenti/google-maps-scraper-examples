// Usage: node --env-file=../.env search-places.mjs "coffee shop in Portland" [pages] [--extra]
import { writeFileSync } from 'node:fs'
import { call } from './mapexporter.mjs'

const args = process.argv.slice(2)
const extra = args.includes('--extra')
const [q, pages = '1'] = args.filter((a) => a !== '--extra')
if (!q) throw new Error('Usage: node search-places.mjs "<query>" [pages] [--extra]')

const data = await call('search', { q, page: Number(pages), extra })
if (data.partial) console.log('Partial result:', data.warnings)
for (const p of data.places.slice(0, 5)) {
  console.log(`${p.name} | ${p.average_rating} (${p.review_count}) | ${p.phone} | fid=${p.fid}`)
}
writeFileSync('places.json', JSON.stringify(data.places, null, 2))
console.log(`Saved ${data.places.length} places to places.json`)
