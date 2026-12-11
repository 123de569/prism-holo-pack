/**
 * 日版宝可梦集换式卡牌 · 233 套正作卡包配置
 *
 * 卡表来自 src/jp-sets.js（由 scripts/ 下的构建脚本生成）：
 *   - 卡名 / 属性 / 画师 / 阶段：TCGdex cards-database（data-asia 日版）
 *   - 卡号 / 稀有度 / 卡图：CardOS 公开目录的日版扫描图，已下载到 assets/cards/
 * 每套收录该弹的全部卡牌，抽卡概率见各套的 `odds`（按年代整理的实包近似值）。
 */

import { JP_SETS } from './jp-sets.js';

export const RARITY_META = {
  common: { rank: 1, aura: 'rgba(180, 195, 220, 0.0)', shockColor: '#ffffff', autoFlip: true },
  rare: { rank: 2, aura: '#7c6bff', shockColor: '#9b8cff', autoFlip: false },
  holo: { rank: 3, aura: '#3ad8ff', shockColor: '#5ce6ff', autoFlip: false },
  ultra: { rank: 4, aura: '#ffbe2e', shockColor: '#ffd454', autoFlip: false },
  secret: { rank: 5, aura: '#ff5cd6', shockColor: '#ff7ae6', autoFlip: false },
};

// 日版稀有度代码 → 视觉档位 / 图标 / 标签
const RARITY_CODE = {
  C: { tier: 'common', mark: '◆', label: 'C · COMMON' },
  U: { tier: 'rare', mark: '◆◆', label: 'U · UNCOMMON' },
  R: { tier: 'holo', mark: '◆◆◆', label: 'R · RARE' },
  RR: { tier: 'holo', mark: '◆◆◆', label: 'RR · DOUBLE RARE' },
  RRR: { tier: 'holo', mark: '◆◆◆', label: 'RRR · TRIPLE RARE' },
  K: { tier: 'ultra', mark: '★★★', label: 'K · RADIANT' },
  AR: { tier: 'ultra', mark: '★★★', label: 'AR · ART RARE' },
  SR: { tier: 'ultra', mark: '★★★', label: 'SR · SUPER RARE' },
  CHR: { tier: 'ultra', mark: '★★★', label: 'CHR · CHARACTER RARE' },
  S: { tier: 'ultra', mark: '★★★', label: 'S · SHINY' },
  ACE: { tier: 'ultra', mark: '★★★', label: 'ACE · ACE SPEC' },
  PRISM: { tier: 'ultra', mark: '★★★', label: 'PRISM · PRISM RARE' },
  EX: { tier: 'ultra', mark: '★★★', label: 'EX · RARE HOLO EX' },
  LGD: { tier: 'ultra', mark: '★★★', label: 'LGD · LEGEND' },
  PIKA: { tier: 'ultra', mark: '★★★', label: 'PIKA · PIKACHU RARE' },
  PR: { tier: 'rare', mark: '◆◆', label: 'PR · PROMO' },
  SSR: { tier: 'secret', mark: '✦✦✦', label: 'SSR · SHINY ULTRA', gold: true },
  CSR: { tier: 'secret', mark: '✦✦✦', label: 'CSR · CHARACTER SUPER' },
  SAR: { tier: 'secret', mark: '✦✦✦', label: 'SAR · SPECIAL ART' },
  UR: { tier: 'secret', mark: '✦✦✦', label: 'UR · ULTRA RARE', gold: true },
  MHR: { tier: 'secret', mark: '✦✦✦', label: 'MHR · MEGA HYPER', gold: true },
  BWR: { tier: 'secret', mark: '✦✦✦', label: 'BWR · BLACK WHITE' },
  FUR: { tier: 'secret', mark: '✦✦✦', label: 'FUR · FUTURISTIC' },
  STAR: { tier: 'secret', mark: '✦✦✦', label: 'STAR · HOLO STAR' },
  MAR: { tier: 'secret', mark: '✦✦✦', label: 'MAR · MEGA ATTACK' },
  SUR: { tier: 'secret', mark: '✦✦✦', label: 'SUR · SUPER ULTRA' },
  UPC: { tier: 'secret', mark: '✦✦✦', label: 'UPC · ULTRA PREMIUM' },
  RGB: { tier: 'secret', mark: '✦✦✦', label: 'RGB · R/G/B' },
  MUR: { tier: 'secret', mark: '✦✦✦', label: 'MUR · MEGA ULTRA', gold: true },
  HR: { tier: 'secret', mark: '✦✦✦', label: 'HR · HYPER RARE', gold: true },
};

// 属性配色：卡面已是真卡扫描图，这里只用于图鉴底板与兜底
const TYPE_PALETTE = {
  Grass: { frameBg: 'linear-gradient(155deg,#dcebd9,#b1cfa9 48%,#76996f)', plaqueBg: 'linear-gradient(180deg,rgba(245,251,243,.94),rgba(226,239,222,.96))', edgeColor: '#63855d', textColor: '#142416' },
  Fire: { frameBg: 'linear-gradient(155deg,#59202b,#2e0f17 50%,#17070c)', plaqueBg: 'linear-gradient(180deg,rgba(40,14,21,.93),rgba(24,8,13,.96))', edgeColor: '#1f080e', textColor: '#fff0f2' },
  Water: { frameBg: 'linear-gradient(155deg,#184459,#0c2533 50%,#06131c)', plaqueBg: 'linear-gradient(180deg,rgba(13,35,48,.93),rgba(7,20,29,.96))', edgeColor: '#071722', textColor: '#e8faff' },
  Lightning: { frameBg: 'linear-gradient(155deg,#f7e9b8,#ddc069 48%,#a8862f)', plaqueBg: 'linear-gradient(180deg,rgba(255,250,232,.94),rgba(240,226,180,.96))', edgeColor: '#8a6f22', textColor: '#2a1f00' },
  Psychic: { frameBg: 'linear-gradient(155deg,#372975,#1b1440 50%,#0e0a24)', plaqueBg: 'linear-gradient(180deg,rgba(27,20,58,.93),rgba(15,11,34,.96))', edgeColor: '#110c2b', textColor: '#f2efff' },
  Fighting: { frameBg: 'linear-gradient(155deg,#efdccf,#d3b09a 48%,#9e7e6e)', plaqueBg: 'linear-gradient(180deg,rgba(252,246,242,.94),rgba(238,225,216,.96))', edgeColor: '#8c6d5e', textColor: '#231712' },
  Darkness: { frameBg: 'linear-gradient(155deg,#54206e,#260d38 50%,#12051c)', plaqueBg: 'linear-gradient(180deg,rgba(36,13,52,.93),rgba(19,6,29,.96))', edgeColor: '#160624', textColor: '#fcedff' },
  Metal: { frameBg: 'linear-gradient(135deg,#f4f7ff,#c5d6ff 26%,#fff 50%,#d8c7ff 74%,#dce8ff)', plaqueBg: 'linear-gradient(180deg,rgba(248,250,255,.94),rgba(232,238,252,.97))', edgeColor: '#7b8ec4', textColor: '#161d36' },
  Dragon: { frameBg: 'linear-gradient(155deg,#2b3f8c,#152052 48%,#0b102e)', plaqueBg: 'linear-gradient(180deg,rgba(18,28,68,.93),rgba(10,16,42,.96))', edgeColor: '#0c1336', textColor: '#edf3ff' },
  Colorless: { frameBg: 'linear-gradient(155deg,#dde7f2,#b3c7de 48%,#7891ad)', plaqueBg: 'linear-gradient(180deg,rgba(245,249,254,.94),rgba(225,234,245,.96))', edgeColor: '#647d99', textColor: '#14202e' },
  Trainer: { frameBg: 'linear-gradient(155deg,#f3ead8,#ddcba8 48%,#a8916b)', plaqueBg: 'linear-gradient(180deg,rgba(253,249,240,.94),rgba(238,228,208,.96))', edgeColor: '#8a7554', textColor: '#241d10' },
};

const FALLBACK_CHARACTER = {
  image: 'assets/characters/mascot.png',
  rigged: false,
  eyeLeft: { x: 37.5, y: 45.5, size: 7.4 },
  eyeRight: { x: 54.5, y: 44.5, size: 7.4 },
  mouth: { x: 46.2, y: 52.5, width: 7.2 },
};

// 卡包封面吉祥物（仅在没有实卡包装图时兜底使用）
export const RARITY_TIERS = Object.fromEntries(Object.entries(RARITY_CODE).map(([k, v]) => [k, v.tier]));

export const MASCOT_CONFIG = {
  image: 'assets/characters/mascot.png',
  eyeLeft: { x: 37.5, y: 45.5, size: 7.4 },
  eyeRight: { x: 54.5, y: 44.5, size: 7.4 },
  mouth: { x: 46.2, y: 52.5, width: 7.2 },
  sweat: { x: 63.0, y: 34.0, width: 6.2 },
};

function makeCard(set, row) {
  const palette = TYPE_PALETTE[row.type] || TYPE_PALETTE.Colorless;
  const rar = RARITY_CODE[row.rar] || RARITY_CODE.C;
  const trait = [row.stage, row.illus ? `illus. ${row.illus}` : ''].filter(Boolean).join(' · ');
  return {
    id: `${set.id}-${row.no}`,
    name: row.name,
    tag: row.tag,
    trait,
    serial: `${row.no}/${String(set.official).padStart(3, '0')}`,
    rarity: rar.tier,
    rarityCode: row.rar,
    rarityMark: rar.mark,
    rarityLabel: rar.label,
    isGold: Boolean(rar.gold),
    fullArtImage: row.img,
    character: FALLBACK_CHARACTER,
    ...palette,
  };
}

// 已下架的套组（礼盒 / 高级训练家盒 / 预组 / 起始卡组100 CoroCiao / 部分强化包）
// 只隐藏，不删文件；想恢复删掉对应 id 即可。
export const HIDDEN_SETS = new Set([
  'ma_ja',
  'mp1_ja',
  'swsh5i_ja',
  'swsh5r_ja',
  'smm_ja',
  'sm1p_ja',
  'sm2p_ja',
]);

export const SERIES = JP_SETS.filter((set) => !HIDDEN_SETS.has(set.id)).map((set) => ({
  id: set.id,
  code: set.code,
  name: set.name,
  nameCn: set.nameCn || set.name,
  nameEn: set.en,
  series: set.series,
  release: set.date,
  official: set.official,
  total: set.total,
  odds: set.odds,
  pack: set.pack,
  themes: [
    {
      name: set.code,
      code: set.code,
      color: set.colors[0],
      highlight: set.colors[1],
      shadow: set.colors[2],
    },
  ],
  cards: set.cards.map((row) => makeCard(set, row)),
}));

// 兼容旧入口
export const CARD_POOL = SERIES[0].cards;
export const PACK_BRAND = {
  logo: 'PRISM',
  seriesCode: SERIES[0].code,
  tearHint: '◀ TEAR SEAL ⟶',
  footerLeft: SERIES[0].code,
  footerRight: '5 CARDS',
  microSpec: 'POKÉMON CARD GAME · JP',
  backHeadline: SERIES[0].name,
  backSpec: SERIES[0].code,
};
export const PACK_THEMES = SERIES[0].themes;
