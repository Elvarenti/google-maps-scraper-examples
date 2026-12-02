// Usage: node --env-file=../.env list-reviews.mjs <fid> [maxPages] [sortBy]
// sortBy: 1 relevant (default), 2 newest, 3 highest, 4 lowest. Each page is one API request.
import { appendFileSync, writeFileSync } from 'node:fs'
import { call } from './mapexporter.mjs'

const [fid, maxPages = '3', sortBy = '1'] = process.argv.slice(2)
if (!fid) throw new Error('Usage: node list-reviews.mjs <fid> [maxPages] [sortBy]')

writeFileSync('reviews.jsonl', '')
let cursor = null
let total = 0
for (let i = 0; i < Number(maxPages); i++) {
  // Keep fid, sort_by and hl identical when passing the cursor back.
  const page = await call('reviews', { fid, sort_by: Number(sortBy), ...(cursor && { cursor }) })
  for (const review of page.reviews) appendFileSync('reviews.jsonl', JSON.stringify(review) + '\n')
  total += page.reviews.length
  cursor = page.next_cursor
  if (!cursor) break
}
console.log(`Saved ${total} reviews to reviews.jsonl`)
