// Node 24, offline. Run with PRIVATE_DIRECTORY NEW_PRIVATE_OUTPUT_FILE.
// The resulting dates, controls and time series stay with the source archive.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const projects = ['en', 'es', 'de'];
const hour = 3_600_000;
const day = 24 * hour;
const weekHours = 7 * 24;
const origin = Date.UTC(2016, 0);
const start = Date.UTC(2017, 0);
const stop = Date.UTC(2026, 0);
const date = ms => new Date(ms).toISOString().slice(0, 10);
const utf8 = new TextDecoder('utf-8', { fatal: true });
const read = (dir, file) => utf8.decode(readFileSync(join(dir, file)));

// The archived HTML uses a div with id mw-pages containing list items.
// Restrict extraction to that section, ignoring navigation and other links.
function listing(html) {
  const open = /<div\b[^>]*\bid="mw-pages"[^>]*>/i.exec(html);
  if (!open) throw Error('Missing listing');
  const body = html.slice(open.index + open[0].length);
  let depth = 1;
  for (const tag of body.matchAll(/<\/?div\b[^>]*>/gi)) {
    depth += tag[0][1] === '/' ? -1 : 1;
    if (!depth) return body.slice(0, tag.index);
  }
  throw Error('Unclosed listing');
}

export function enumerate(dir) {
  const pages = readdirSync(dir).filter(file => /^category-\d+\.html$/.test(file));
  const seen = new Set();
  const days = new Set();
  if (pages.length === 0) throw Error('No listings');
  for (let i = 0; i < pages.length; i++) {
    const body = listing(read(dir, 'category-' + i + '.html'));
    const next = /<a\b[^>]*\bhref="[^"]*pagefrom=[^"]*"[^>]*>\s*next page\s*<\/a>/i.test(body);
    if (next !== (i + 1 < pages.length)) throw Error('Incomplete page sequence');
    for (const [, href] of body.matchAll(/<li>\s*<a\b[^>]*?\bhref="([^"]+)"/gi)) {
      const path = decodeURIComponent(href.split(/[?#]/, 1)[0].replaceAll('&amp;', '&'));
      if (seen.has(path)) continue;
      const prefix = /^\/wiki\/Incidents\/(\d{4})(-?)(\d{2})\2(\d{2})/.exec(path);
      if (!prefix) continue;
      const [, year, , month, dom] = prefix;
      const iso = [year, month, dom].join('-');
      if (year < '2017' || year > '2025' || date(Date.UTC(+year, +month - 1, +dom)) !== iso) continue;
      seen.add(path);
      days.add(iso);
    }
  }
  if (!days.size) throw Error('No valid index dates');
  return { pages: seen.size, days: [...days].sort() };
}

export function pair(days) {
  const listed = new Set(days);
  const taken = new Set();
  const pairs = {};
  for (const anchor of days) {
    const year = anchor.slice(0, 4);
    if (year === '2022') continue;
    const t = Date.parse(anchor + 'T00:00:00Z');
    for (const offset of [-7, 7, -14, 14, -21, 21, -28, 28]) {
      const candidate = t + offset * day;
      const key = date(candidate);
      if (!key.startsWith(year) || taken.has(key)) continue;
      if ([-day, 0, day].some(dt => listed.has(date(candidate + dt)))) continue;
      pairs[anchor] = key;
      taken.add(key);
      break;
    }
  }
  return pairs;
}

// Enumerate physical UTC positions rather than assuming rows are ordered,
// continuous or unique. An ambiguous timestamp slot stays unusable.
function timeline() {
  const index = new Map();
  for (let ms = origin; ms < stop; ms += hour) {
    const key = new Date(ms).toISOString().slice(0, 13).replace(/[-T]/g, '');
    index.set(key, (ms - origin) / hour);
  }
  return index;
}

function numeric(key, value, context) {
  if (key !== 'views') return value;
  // Validate the JSON token too, since a fractional token can round to an integer.
  return Number.isSafeInteger(value) && /^(0|[1-9]\d*)$/.test(context.source) ? BigInt(value) : null;
}

function series(dir, project, index) {
  const values = new Array(index.size);
  for (let year = 2016; year < 2026; year++) {
    const data = JSON.parse(read(dir, project + '-' + year + '.json'), numeric);
    if (!Array.isArray(data?.items)) throw Error('Missing items');
    for (const row of data.items) {
      const key = row?.timestamp;
      const slot = index.get(key);
      if (slot === undefined || !key.startsWith(String(year))) continue;
      const valid = values[slot] === undefined &&
        row.project === project + '.wikipedia' && row.agent === 'user' &&
        row.access === 'all-access' && row.granularity === 'hourly' &&
        typeof row.views === 'bigint';
      values[slot] = valid ? row.views : null;
    }
  }
  return values;
}

// Level is the largest strict threshold crossed, in tenths. -1 means unresolved.
export function level(values, slot) {
  const count = values[slot];
  if (count == null) return -1;
  const reference = [1, 2, 3, 4].map(k => values[slot - weekHours * k]);
  if (reference.some(x => x == null)) return -1;
  reference.sort((x, y) => x < y ? -1 : x > y ? 1 : 0);
  const twiceMedian = reference[1] + reference[2];
  if (!twiceMedian) return -1;
  const gap = 10n * (twiceMedian - 2n * count);
  if (gap > 3n * twiceMedian) return 3;
  if (gap > 2n * twiceMedian) return 2;
  if (gap > twiceMedian) return 1;
  return 0;
}

const rules = [
  ['20-2', 2, 2], ['20-1', 2, 1], ['20-3', 2, 3], ['10-2', 1, 2], ['30-2', 3, 2],
];

export function daily(hours, cutoff, required) {
  let possible = false;
  for (const levels of hours) {
    const definite = levels.filter(x => x >= cutoff).length;
    if (definite >= required) return 'Y';
    if (definite + levels.filter(x => x < 0).length >= required) possible = true;
  }
  return possible ? 'U' : 'N';
}

export function evaluate(dir) {
  const { days } = enumerate(dir);
  const pairs = pair(days);
  const index = timeline();
  const records = projects.map(p => series(dir, p, index));
  const hourly = Object.fromEntries(projects.map(p => [p, '']));
  const signals = Object.fromEntries(rules.map(([key]) => [key, '']));
  for (let midnight = start; midnight < stop; midnight += day) {
    const hours = [];
    for (let h = 0; h < 24; h++) {
      const slot = (midnight - origin) / hour + h;
      const levels = records.map(values => level(values, slot));
      hours.push(levels);
      levels.forEach((v, i) => { hourly[projects[i]] += v < 0 ? 'U' : v >= 2 ? 'Y' : 'N'; });
    }
    for (const [key, cutoff, required] of rules) {
      signals[key] += daily(hours, cutoff, required);
    }
  }
  return { days, pairs, hourly, signals };
}

if (import.meta.main) {
  if (process.argv.length !== 4) {
    console.error('Usage: node independent.mjs PRIVATE OUTPUT');
    process.exitCode = 2;
  } else {
    try {
      const result = evaluate(process.argv[2]);
      writeFileSync(process.argv[3], JSON.stringify(result) + '\n', { mode: 0o600, flag: 'wx' });
    } catch (error) {
      // Avoid disclosing archive paths or snippets of source data in diagnostics.
      console.error('Could not evaluate the archive or create a new output file.', error.code ?? error.name);
      process.exitCode = 1;
    }
  }
}
