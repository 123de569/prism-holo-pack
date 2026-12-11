import { SERIES, RARITY_TIERS } from '../src/cards-config.js';

const set = SERIES.find((s) => s.id === (process.argv[2] || 'sv3_ja'));
const codes = set.cards.map((c) => c.rarityCode);
const tier = (code) => RARITY_TIERS[code] || 'common';
const byTier = (t) => set.cards.filter((c) => tier(c.rarityCode) === t);
const poolCommon = byTier('common');
const poolUncommon = byTier('rare');
const byCode = (code) => set.cards.filter((c) => c.rarityCode === code);

function pickFrom(pool, used) {
  const fresh = pool.filter((c) => !used.has(c.id));
  const src = fresh.length ? fresh : pool;
  const c = src[Math.floor(Math.random() * src.length)];
  used.add(c.id);
  return c;
}

function rollOdds(odds) {
  const total = odds.reduce((a, [, w]) => a + w, 0);
  let r = Math.random() * total;
  for (const [k, w] of odds) {
    r -= w;
    if (r <= 0) return k;
  }
  return odds[odds.length - 1][0];
}

function pickByCode(code, used) {
  const pool = byCode(code);
  if (!pool.length) return pickFrom(set.cards, used);
  const weight = (set.odds && set.odds[code]) || 0;
  if (pool.length < 3 && weight >= 10) return pickFrom(set.cards, used);
  return pickFrom(pool, used);
}

function onePack() {
  const used = new Set();
  const odds = Object.entries(set.odds || { R: 100 });
  const hit = rollOdds(odds);
  const lowPool = set.cards.filter((c) => tier(c.rarityCode) === 'common' || tier(c.rarityCode) === 'rare');
  const basePool = lowPool.length ? lowPool : set.cards;
  const commons = poolCommon.length ? poolCommon : basePool;
  const uncommons = poolUncommon.length ? poolUncommon : basePool;
  return [
    pickFrom(commons, used),
    pickFrom(commons, used),
    pickFrom(commons, used),
    pickFrom(uncommons, used),
    pickByCode(hit, used),
  ].map((c) => c.rarityCode);
}

function run(batches, packsPerBatch) {
  const counts = {};
  for (let b = 0; b < batches; b++) {
    for (let p = 0; p < packsPerBatch; p++) {
      for (const code of onePack()) counts[code] = (counts[code] || 0) + 1;
    }
  }
  const total = Object.values(counts).reduce((a, b) => a + b, 0);
  return { counts, total };
}

const single = run(5000, 1);
const multi = run(500, 10);

const keys = [...new Set([...Object.keys(single.counts), ...Object.keys(multi.counts)])].sort();
console.log(`set=${set.id} ${set.nameCn} cards=${set.cards.length}`);
console.log('code\t鍗曞寘%\t杩炲紑%');
for (const k of keys) {
  const a = ((single.counts[k] || 0) / single.total) * 100;
  const b = ((multi.counts[k] || 0) / multi.total) * 100;
  console.log(`${k}\t${a.toFixed(2)}\t${b.toFixed(2)}`);
}

