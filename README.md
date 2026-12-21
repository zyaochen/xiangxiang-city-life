# 想想的城市运转与生活社会馆

[![六馆首页](https://img.shields.io/badge/🏠-六馆首页-f5d8b5?style=flat-square)](https://zyaochen.github.io/xiangxiang/)

> 献给**想想妈妈**和**想想**的 3–6 岁城市社会与社区公民启蒙绘本馆：**12 座社区建筑实拍 WebP**（消防局 / 医院 / 图书馆 / 地铁 / 派出所 / 邮局 / 菜市场 / 公园 / 学校 / 加油站 / 火车站 / 银行） + **36 位亲切职业叔叔阿姨**（消防员 / 医生 / 警察 / 教师 / 司机 / 邮递员 / 环卫工人 / 农民 / 建筑工人...） + **24 道周末 3 步免开火亲子食谱** + **30 张「城市小为什么」好奇心问答卡**，配备护眼零广告的 **[想想的城市生活 PWA 游乐场](https://zyaochen.github.io/xiangxiang-city-life/playground/)**（社区地图 · 职业闪卡 · 小小商店找零 · 彩虹餐盘 · 食谱月历 · A4 打印中心）。

- **在线电子书（推荐收藏在手机 / iPad 随时翻阅）**：<https://zyaochen.github.io/xiangxiang-city-life/>
- **想想的城市生活游乐场（社区地图 · 职业猜人 · 小小商店找零 · 彩虹餐盘 · 食谱月历 · A4 打印）**：<https://zyaochen.github.io/xiangxiang-city-life/playground/>
- **从总览开始翻阅**：[`book/README.md`](book/README.md) ｜ **结构化数据**：[`data/life.json`](data/life.json) ｜ **图片署名清单**：[`CREDITS.md`](CREDITS.md)
- **姐妹馆**：🌿 [想想的自然万物大百科](https://zyaochen.github.io/xiangxiang-encyclopedia/) ｜ 🎠 [想想的 3–6 岁成长手账](https://zyaochen.github.io/xiangxiang-3to6/) ｜ 🌍 [想想的世界地图](https://zyaochen.github.io/xiangxiang-atlas/) ｜ 🎨 [名画古典乐手作馆](https://zyaochen.github.io/xiangxiang-art-music/) ｜ 🏮 [中国文化时间长河馆](https://zyaochen.github.io/xiangxiang-culture-time/)

![想想的城市运转与生活社会馆全景路线](book/assets/svg/00-city-life-overview.svg)

## 这套馆里有什么

1. **七大分卷 + 指南（LIFE-01 ~ 12，共 13 篇）**：
   - 卷零 LIFE-01：家长使用全攻略（每周逛社区 / 3 个公共手机号 / 免开火必做 5 件事）
   - 卷一 LIFE-02/03/04：12 座社区建筑（安全守护 + 生活便利两类）
   - 卷二 LIFE-05/06/07：36 位亲切职业人（安全与文化 + 生活便利 + 交通与自然）
   - 卷三 LIFE-08：三颗透明小罐罐的金钱课
   - 卷四 LIFE-09：彩虹餐盘食育启蒙
   - 卷五 LIFE-10/11：24 道周末 3 步免开火快手餐
   - 卷六 LIFE-12：30 张「城市小为什么」好奇心问答卡
2. **每一件小宝贝都配齐 3 层口播**：3 岁指着看 / 4 岁为什么 / 5-6 岁小科学家，加一句「哇！冷知识」和 1 分钟亲子互动。
3. **「想想的城市生活游乐场」七件套**：
   - **社区地图**：12 座社区守护者的家（消防局 / 医院 / 图书馆 / 派出所 / 邮局...），去过哪了都能涂满 5 颗星
   - **职业猜猜**：36 位亲切的叔叔阿姨，既能按安全 / 文化 / 生活 / 交通 / 自然分类，也能组成孩子自己的「职业朋友网」
   - **城市小为什么**：30 张好奇心卡片，让 5-6 岁的孩子懂得「世界为什么如此运转」
   - **小小商店找零**：孩子手里握 0 元，帮妈妈付菜钱，通过「1 / 5 / 10」三种面值闯过妈妈的关卡
   - **彩虹餐盘**：每天 5 种颜色，能否坚持一周？能，赢得专属小贴纸！
   - **周末食谱**：24 道 3 步免开火快手餐，孩子参与做菜全过程，用手用嘴吃出彩虹！
   - **A4 打印中心**：12 位英雄闪卡 / 社区 Bingo / 玩具纸币切割卡
   - 全套无波点暖纸 / 暖杏护眼 / 柔和暗夜三色温 + 三档字号 + 15 分钟护眼提醒

## 安全与隐私底线

- 本书所有 12 张建筑照片与全部插画都是开放许可（CC0 / PD / CC BY / CC BY-SA），本地 WebP 静态打包，无商用与裂图风险，逐条署名见 [`CREDITS.md`](CREDITS.md)。
- 建筑与职业信息以 2026 年的常见常识为准，不传授具体公司运营细节，也不替代家校安全课。
- 想想每天在社区学到什么、最喜欢哪个职业卡，全部只存自家本机（`localStorage` + `IndexedDB`），支持一键导出完整 JSON 备份，绝不上传任何服务器。
- 3–6 岁建议每次只看 2 座建筑或回答 1 道城市小为什么，严禁长时间连续观看。

## 本地预览与校验

```bash
pip install -r docs-site/requirements.txt
python3 tools/seed_life.py              # 重建 12 建筑 + 36 职业 + 24 食谱 + 30 城市小问答 SSOT
uv run --with pillow python3 tools/fetch_media.py   # 重新抓取 12 张社区建筑 WebP
python3 tools/build_figures.py            # 重建 10 幅城市美育水彩手绘 SVG
python3 tools/sync_data.py                # 同步 13 篇 book/*.md 与 playground/data.js
mkdocs serve                              # 本地预览 "电子书 + 游乐场"

# 与 GitHub Actions 完全一致的全量门禁：
ruff check tools docs-site && ruff format --check tools docs-site
python -m unittest discover -s tools && python -m unittest discover -s docs-site
node --check playground/data.js && node --check playground/app.js && node --check playground/sw.js
python tools/build_figures.py --check
python tools/fetch_xx_reader.py --check
python tools/check_book.py                # 整书一致性
```
