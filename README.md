# PRISM · 典藏全息拆包互动台（Native Web Tactile Card Pack）

> 零前端框架、零外部音效文件、零第三方运行时依赖的原生 Web 撕包抽卡交互实验（`HTML` + `CSS 3D` + `SVG` + `Canvas 2D` + `Web Audio API`）。

**在线体验（Live Demo）**

- 中文站（国内访问）：[https://simplemkt.cn/zh/lab/prism-holo-pack/](https://simplemkt.cn/zh/lab/prism-holo-pack/)
- International（Global）：[https://simplemkt.cc/en/lab/prism-holo-pack/](https://simplemkt.cc/en/lab/prism-holo-pack/)

灵感致敬海外设计工程师 Yash Bharadwaj 的网页交互实验 [`holo.yashb.xyz`](https://holo.yashb.xyz/)。由于原站未附带开源许可，本项目采用 Clean-room 洁净室方式从零重写，并扩展了双光效舞台、系列分类面板、96 段可控撕裂、炉石式悬念翻牌、3 包必金保底与 12 卡 3D 图鉴闭环。

## 实机演示（16:9 · 60fps · 原生实时声效）

https://github.com/user-attachments/assets/1a82c614-f6aa-4d55-92d9-b84697926f07

---

## 快速运行

本项目**零第三方依赖（无需 `npm install`）**，但因为使用了浏览器原生 `ES Module`，不能直接双击 `index.html`（`file://` 协议会被浏览器拦截），通过任意本地 HTTP 静态服务即可打开：

```bash
# 方式一（推荐）：使用内置 Node 零依赖服务（需 Node.js 18+）
node server.mjs
# 或 npm start

# 方式二：无 Node.js 时使用系统自带 Python 一行启动
python3 -m http.server 4180
```

终端启动后访问 `http://127.0.0.1:4180` 即可游玩（完整适配桌面鼠标与移动端触屏）。也可直接用 VS Code 的 `Live Server` 插件右键 `index.html` 打开。

如需用内置数学 SDF（有向距离场光线步进）脚本重新生成 `assets/characters/` 下的 12 张 3D 角色透明 PNG（需 Node.js 18+）：

```bash
npm run generate-assets
# 或 node scripts/generate-assets.mjs
```

## 底部控制台自适应

底栏按「**左侧状态 / 右侧操作**」分两组：左边是系列、典藏册、命中位出率、盒配进度，右边是连开、全高罕测试和主操作按钮（再来一包 / 一键翻开，绿色高亮）。宽度自适应：`≤1180px` 收紧间距并居中，`≤760px` 上下分行；系列名过长省略号截断，「命中位出率」只显示前 3 档（完整概率在悬停提示里）。1280 宽单栏 1200px 不溢出，手机 390 宽自动排成 3 行且无横向滚动。

## 后台常驻与外出访问

- **脱离 Agent 常驻**：双击 `start-hidden.vbs` 即可无窗口启动服务器；把它的快捷方式放进 `shell:startup`（Win+R 输入 `shell:startup`）就能开机自启，不依赖任何会话。电脑保持开机、不休眠，服务就一直在线。
- **同一 Wi-Fi**：手机/别的电脑访问 `http://<本机 IPv4>:4180`。
- **外网访问**（人在外面也能开）：
  1. **Tailscale（推荐，免费）**：电脑和手机都装 Tailscale、登录同一账号，手机浏览器打开 `http://<电脑的 Tailscale 名称>:4180`，任何网络都通，不暴露公网、不需要域名；
  2. **Cloudflare Tunnel**：`cloudflared tunnel --url http://localhost:4180` 可临时给一个公网 https 地址（每次重启会变）；固定域名需要 Cloudflare 账号 + 域名；
  3. **静态托管**：把整个目录传到 Cloudflare Pages 等平台，永久地址、无需常开电脑（注意 1.9 万张卡图，Pages 单项目文件数上限 2 万，可能刚好超）。

## 静态托管容量（2026-12 实测）

- 当前仓库：**20,507 个文件 / 730.9 MB**（卡图 19,988 张，约 720 MB）
- 下架的 7 套（ma / mp1 / swsh5i / swsh5r / smm / sm1p / sm2p）如果连图片一起删：**20,074 个文件**
- 再删掉分类面板缩略图（`assets/packs/t_*.webp`，233 张）：**19,841 个文件**

| 平台 | 限制 | 结论 |
| --- | --- | --- |
| Cloudflare Pages | 单次部署 20,000 文件 / 单文件 25 MiB | 现在**超 507 个**；删 7 套后仍超 74；再删缩略图才刚好过 |
| GitHub Pages | 站点约 1 GB、单文件 100 MB，无文件数上限 | **730.9 MB 可以直接放** |
| Netlify | 单次部署 20,000 文件 | 与 Pages 相同，需要瘦身 |

## 性能优化

- **空闲降帧**：舞台空闲时渲染循环降到 30fps，撕包/翻牌/连开时自动恢复满帧；
- **弹簧子步进上限**：240Hz 子步进最多 6 步，避免低帧时雪崩；
- **低特效自动模式**：连续 2 个检测窗口低于 45fps 自动加 `body.low-perf`（关闭毛玻璃、关掉光环与眩光、降低卡面全息），帧率恢复到 56fps 以上连续 3 个窗口自动退出；
- **离屏不渲染**：图鉴格子与分类卡包用 `content-visibility: auto`，滚动到哪渲染到哪；
- **分类面板缩略图**：卡包图另存 160×320 的 `assets/packs/t_*.webp`（约 13KB/张），面板加载量从 ~14MB 降到 ~3MB；
- 底栏毛玻璃由 20px 降到 10px。

卡图本身仍是 420×588 的 WebP，按需懒加载。

## 手机 / 电脑访问

本项目是纯静态站点，已内置 PWA（`manifest.webmanifest` + `sw.js`）：

```powershell
node server.mjs
# 本地访问:  http://127.0.0.1:4180
# 手机访问:  http://192.168.x.x:4180   ← 手机连同一 Wi-Fi 打开
```

- 电脑上用 `http://127.0.0.1:4180` 可以把站点「安装」成独立窗口应用；
- 手机上安装成 App 需要 https（部署到 Cloudflare Pages 等），iOS 用「添加到主屏幕」、安卓用「安装应用」；
- 详细步骤、公网部署与「为什么不做小程序」的说明见 [docs/DEPLOY.md](docs/DEPLOY.md)。

## 上手操作

1. **选包与切换**：点底部 `日版系列` 打开分类面板，按系列分组浏览全部卡包（带缩略图、卡数与收藏进度，支持代码/名称搜索）；可随时点 `全高罕测试` 切换全闪模式，或右上角切换 `暗房聚光 / 白昼展台`。
2. **控向撕包**：按住顶部 `◀ TEAR SEAL ⟶` 区域横向拖动即可控向撕开铝箔封条（撕到一半松手会弹性卷曲回弹），撕穿到底触发彩虹喷流并吐出 5 张卡牌。
3. **翻牌与图鉴**：点击卡背单翻或按住横扫连翻，再点正面进入 3D 激光全息放大检视；左下角 `典藏册` 支持点击已收录卡牌随时重温 3D 特效。

---

## 日版卡包系列（已构建 203 套 · 全卡收录）

控制台最左侧的「日版系列」按系列分组、新弹在前，可随时切换卡包；**每套收录该弹的全部卡牌**（含密卡），卡名、卡号、稀有度、属性、画师、卡图均按日版实卡呈现，图鉴进度按套组独立存档。

当前已构建 **203 套 / 19,405 张卡**，覆盖 18 个系列：Original、Gym、Neo、VS / Web、Vending、E-Card、ADV、PCG、Diamond & Pearl、Platinum、LEGEND、Black & White、XY、Sun & Moon、Sword & Shield、Scarlet & Violet、Mega Evolution。

完整的日版卡包清单（332 套，含卡组/周边）见 [docs/jp-expansions.md](docs/jp-expansions.md)。232 套正作里另有 11 套 CardOS 尚未收录卡表（m7、mg、sd100bc 等最新/特殊品），暂缺。

稀有度码沿用日版：`C / U / R / RR / RRR / AR / SR / CHR / CSR / SAR / UR / MHR / K / S / SSR`。其中 `AR·SR·CHR·K·S` 计入 ULTRA 档、`SAR·CSR·UR·MHR·SSR` 计入 SECRET 档，决定光环与全闪测试包的表现。

特殊印刷也单独成码，不再被误当成 `R`：

| 代码 | 含义 | 档位 |
| --- | --- | --- |
| `BWR` | Black White Rare（黑白闪，如黑之雷 ゼクロムex） | SECRET |
| `FUR` | Futuristic Rare（未来异画） | SECRET |
| `ACE` | ACE SPEC | ULTRA |
| `PRISM` | Prism Rare（棱镜） | ULTRA |
| `STAR` | Rare Holo ☆（金☆） | SECRET |
| `EX` | Rare Holo ex（旧 ex） | ULTRA |
| `LGD` | LEGEND | ULTRA |
| `MAR` | Mega Attack Rare | SECRET |
| `SUR` | Super Ultra Rare（极少见） | SECRET |
| `MUR` | Mega Ultra Rare（MEGA 时代金卡，如 M6 #113） | SECRET |
| `HR` | Hyper Rare（SM 时代金卡） | SECRET |
| `UPC` | Ultra-premium character | SECRET |
| `RGB` | R/G/B 单色印刷卡（如 30周年庆典 ミュウ 166–168） | SECRET |
| `PIKA` | Pikachu Rare | ULTRA |
| `PR` | Promo | COMMON 档 |

判定顺序：CardOS 的「特殊印刷」标签优先，其余以 TCGdex 的日版稀有度为准；特殊码也以低权重（约 0.6%）进入命中位抽取。

**手工补卡**：源站缺录的卡可以在 `scripts/emit-jp-sets.py` 的 `EXTRA_CARDS` 里补（图片放进 `assets/cards/<套组>/<编号>.webp`）。目前补了 30 周年庆典的 3 张 RGB 单色ミュウ（166–168），稀有度记为 `RGB`。

**金卡补判**：预组 / 特殊商品里源站把金卡也标成 `Common`，用 `scripts/detect-gold.py` 扫卡图（金色占比 + 秘密编号区）生成 `docs/gold-cards.json`，`emit-jp-sets.py` 再把它们提升为 `MUR`（MEGA 时代）或 `UR`。发现漏判可以直接往这个 JSON 里加套组和卡号。

**中文系列名**：203 套的中文名维护在 `scripts/set-names-zh.json`（官方中文名优先，其余按日文/英文标题译制），`emit-jp-sets.py` 会把它写进 `nameCn`，控制台下拉、卡背包面、图鉴标题都用中文名，原始日文名仍保留在数据里。

### 金卡与异画的区分

真正的「金卡」只有金边/金箔的档位：`UR / MUR / HR / MHR / SSR`（卡片数据里 `isGold = true`）。`AR / SR / CHR` 这些是艺术异画，不算金卡：

- 出货横幅：金卡显示「超稀有金光」，异画显示 `ART RARE HIT · <稀有度标签>`；
- 舞台光效：金卡金色闪光，异画改为青色 `impact-art`；
- 连开统计的 chip：金卡金色，`AR` 青蓝、`SR` 紫、`SAR` 粉，一眼能区分。

### 盒机制（30 包 / 盒）

日版原盒 30 包，社区统计的盒配是「每盒至少 1 张 SR 以上」，游戏里照此模拟：

- 每个套组独立记一盒的进度（`localStorage` 按套组存），控制台显示 `盒配保底 0/30 · SR+ 0`；
- 第 30 包如果本盒还没出过 SR+，命中位会强制提升到 SR 及以上（`SR / SAR / UR / CSR / MUR / HR…`，**AR / CHR / 光辉这类艺术异画不计入盒保底**）；
- 连开跨盒也按顺序结算，第 30 包照样触发；
- 点击这个控件可在 **盒配保底 / 纯随机** 之间切换（纯随机 = 每包独立按出率，方便对比）。

### 连开（3 / 5 / 10 连）

控制台「连开」有三个按钮 `×3 / ×5 / ×10`，点击后跳过撕包动画，一次性按当前套组的概率抽出 N 包（每包 5 张），在结果弹窗里分页展示：

- 按稀有度排序，**每页 20 张**，底部 `‹ 1 / 3 ›` 翻页，不会挤成一团；
- 顶部统计本批次的稀有度分布（C / U / R / SR+ / SAR+）与新收录张数；
- **点击任意卡面可放大查看**（Esc 或再点一下关闭），标题显示卡名 / 稀有度 / 编号；
- 新卡右上角标 `NEW`，全部计入图鉴与「已拆 N 包」；
- 「再来一次」按同样张数连开；关闭后舞台恢复一个未拆的新包；
- 「全高罕测试」装填时只作用于本批次的第一包。

### 卡面反光

卡面是真卡扫描图，所以全息层只保留很轻的一层（`.card.art-card` 规则）：彩虹 `soft-light` 10–14%、镜面高光 8%、去掉闪粉与清漆斜光，确保卡名、招式、编号都清晰；普通卡与高罕卡的闪光强度差异也做了收敛。只有「全高罕测试」包里仍保留较强的金色反光。

### 卡包外观

- **160 套**使用真实的日本官方商品图（`assets/packs/<套组 ID>.webp`）：从 [pokemon-card.com 商品档案](https://www.pokemon-card.com/products/) 的 `resultAPI.php` 抓取扩充包 / 预组 / 礼盒商品，按发售日 + 商品名匹配（同日冲突用名称相似度区分，每个商品只用一次）。
  - 补充包直接裁出包装主体（去背景 → 500×1000）；
  - 预组、礼盒、高级卡组这类非卡包商品，用**商品实拍图**放在模糊背景上（500×1000 商品卡），不再用合成的假卡包。
- **53 套**（Promo 特典卡、自动售卡机、以及源站无商品页的套组）仍用**套组 logo + 该弹高罕卡插画 + 5枚入り**合成卡包图。
- 所有图统一 500×1000、USM 锐化；脚本 `scripts/fix-packs.py`（`--all` 全量、`--synth` 只重做合成图）。

### 抽卡概率（模拟实包）

每包固定 5 张：**3 张 C + 1 张 U + 1 张命中位**，命中位按年代出率表抽取（写在 `scripts/emit-jp-sets.py` 的 `era_odds()`，按套组实际拥有的稀有度裁剪并归一化）：

| 年代 | R | RR | AR / CHR | SR | SAR / UR / MHR |
| --- | --- | --- | --- | --- | --- |
| Scarlet & Violet / Mega | 55% | 24% | 9% | 8% | 2.5–4% |
| Sword & Shield | 55% | 22% | CHR 4% | 12% | 5–6% |
| Sun & Moon / XY / BW 及更早 | 56–62% | 22–24% | — | 10–12% | 4–6% |

控制台中间的「命中位出率」实时显示当前套组的概率表（悬停看完整分布）；右下角「全高罕测试」只用于演示，不影响正常概率。

> 概率表只对「该弹真实有的稀有度」生效：缺失档位的权重全部并入最低档（例如没有 `R` 的套组并入 `RR`），不会被其余高罕等比放大；第 4 张遇到该弹没有 `U` 卡时，只在低罕池里抽，不会混入 SR/SAR。可用 `node scripts/simulate-odds.mjs <套组id>` 复核实际分布。

> 特典卡包（如 `XYP`、`SC1`）的某档稀有度可能只有 1~2 张，命中位会改为从整套卡池抽，避免出现「十连 10 张一模一样」；数据不足 5 张的套组（半卡组残留）不展示。

> 老弹（1996–2019）的卡池只有 C/U/R 时，没有 ULTRA/SECRET 档可用，「全高罕测试」会退到该弹最高的档位（例如 5 张全 R），不会再出现空包或普通卡混入。

### 卡图与数据来源

- 卡名 / 属性 / 画师 / 阶段：TCGdex `cards-database` 的日版数据（`data-asia`），覆盖到约 44% 的卡；其余回退到 CardOS 英文名（卡面本身仍是日文原卡）。
- 卡号 / 稀有度 / 卡图：CardOS 公开目录中的日版扫描图，压缩为 420×588 WebP，存放在 `assets/cards/<套组 ID>/<卡号>.webp`（19,824 张）。
- 源站有 9 张卡缺少卡面、只返回「卡背」图（bwp 153、m6a 119/121、sv1v 86/92、swsh4a 312/313、xyp 50/299），构建时按卡背模板相关性检出并剔除，`scripts/remove-card-backs.py` 可重复执行。
- 卡图版权归 Pokémon / Nintendo / Creatures / GAME FREAK 所有，此处仅作本地粉丝演示，请勿再分发。

### 构建 / 续建

```bash
python scripts/parse-tcgdex.py        # 解析 TCGdex 日版卡表（需要 cards-database.zip 在 %TEMP%）
python scripts/build-all-jp.py catalog  # 抓取每套完整卡表（增量、可续跑）
python scripts/build-all-jp.py images   # 下载卡图（增量、可续跑）
python scripts/build-packs.py           # 生成每套卡包图
python scripts/emit-jp-sets.py --complete   # 只输出「卡图已齐」的套组 → src/jp-sets.js
```

去掉 `--complete` 会输出全部 233 套（卡图未下完时会出现空图）。`build-all-jp.py images` 是增量的，重复执行会补齐缺失的卡图。

---

## 核心特性

- **镀铝复合膜卡包物理撕裂**：240Hz 子步进弹簧求解器驱动，支持封口横向控向撕裂（96 段锯齿断茬）、12 段级联卷曲铝箔内衬、松手弹性回弹、撕口实时金属火花、32 道矢量彩虹喷流，以及装填欧皇包时的 `360°` 炫金觉醒翻转。
- **实时程序化声效（`src/sound.js`）**：无任何外部 `.mp3` / `.wav` 文件，全部铝箔揉捏声、随撕裂速度变调的撕纸音、悬念感应风铃与五阶稀有度翻牌和弦均由 `Web Audio API` 实时运算合成。
- **暗房聚光 / 白昼展台双光效舞台**：搭载竖纹建筑光学玻璃景深舞台与胶片微噪点抑制暗部色带，右上角支持实时切换明暗光效。
- **分区全息典藏卡牌工艺**：SVG 玑镂星盘压纹卡背配合高罕呼吸光环；卡面采用选择性全息遮罩分层——虹彩与对旋激光折射仅作用于画窗与斜切金属框，下半部哑光铭牌独立成层确保排版高对比清晰。
- **完整可循环抽卡玩法**：
  - 5 卡展开后支持单点、**按住横扫连翻** 与 **一键翻开**，高罕翻牌触发三环扩散冲击波与舞台微震；
  - 内置**实包出率**（3C + 1U + 1 命中位）与「全高罕测试」拨杆，以及 `localStorage` 持久化的**按系列独立图鉴**（已收录卡牌可直接点击唤出 3D 检视）。

---

## 项目结构

```text
.
├── index.html                  # 页面结构：顶栏字标、三维舞台、底部控制台与图鉴弹窗
├── package.json                # 极简项目元信息与启动脚本（零依赖）
├── server.mjs                  # 零依赖本地静态预览服务（支持端口冲突自动顺延）
├── LICENSE                     # MIT 代码许可 + 品牌资产声明
├── assets/
│   ├── brand/                  # 舞台顶标与光学玻璃展厅底图（暗房/白昼双套）
│   ├── cards/                  # 日版实卡卡图（S11a / SV1S / SV3 / SV2D，共 442 张 WebP）
│   └── characters/             # 算法生成的 12 张立体角色与吉祥物透明 PNG
├── scripts/
│   ├── build-jp-sets.py        # 抓取卡表与卡图并生成 src/jp-sets.js
│   └── generate-assets.mjs     # 纯 Node 数学 SDF 光线步进渲染器
└── src/
    ├── cards-config.js         # 唯一数据入口：各弹元信息、实包出率与卡包配色
    ├── jp-sets.js              # 脚本生成：日版全卡表（卡名/属性/稀有度/卡图路径）
    ├── main.js                 # 物理引擎、撕裂几何、粒子/冲击波、抽卡状态机与 UI 联动
    ├── sound.js                # Web Audio API 实时音效合成器
    └── styles.css              # 舞台光影、铝箔材质、双面 3D 卡牌与全息着色样式
```

卡图位于 `assets/cards/`（按系列分目录，共 442 张 WebP，约 16 MB）。

---

## 自定义你自己的卡面（3 分钟改造）

所有卡池数据与视觉主题均集中在 `src/cards-config.js`：

1. **只换角色图**：修改对应卡牌对象的 `character.image` 指向透明背景 `PNG` / `WebP`；若不需要动态眼球跟随，设置 `character.rigged = false`。
2. **直接出整张完稿卡面**：在卡牌对象上添加 `fullArtImage: 'assets/your-card.png'`，系统会自动保留全息闪膜、卡背悬念翻牌、厚度斜切与 3D 视差倾斜。
3. **网站子目录静态部署**：项目内全部资源均为纯相对路径（`src/` 与 `assets/`），可直接将 `index.html`、`src/`、`assets/` 复制到任意静态站点子目录中（访问时保留结尾斜杠，如 `/demos/holo-pack/`）。

---

## 开源协议与品牌资产声明

- 本项目全部源代码（`index.html`、`src/`、`scripts/`、`server.mjs`）及 `assets/characters/` 下通过数学脚本生成的 12 张角色素材采用 **MIT License** 开源，详见 [`LICENSE`](LICENSE)。
- `assets/brand/` 目录下的 **SimpleMkt** 字标及建筑光学玻璃舞台背景图保留品牌版权，仅随原始演示版展示；如你 Fork 并用于自有产品或商业部署，请替换为自有品牌字标与背景素材。
