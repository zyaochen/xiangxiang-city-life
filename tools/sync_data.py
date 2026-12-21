#!/usr/bin/env python3
"""Sync data/life.json + media manifest into 12 book/*.md chapters + playground/data.js."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from life_enrich import template_enrichment

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BOOK_DIR = ROOT / "book"
PG_DIR = ROOT / "playground"

CHAPTER_SPEC = [
    (
        "02-emergency-numbers.md",
        "LIFE-02",
        "安全守护",
        "3 个公共手机号：110 / 119 / 120",
        "safety",
        "01-three-emergency-numbers.svg",
    ),
    (
        "03-city-buildings.md",
        "LIFE-03",
        "城市建筑馆",
        "消防局 · 医院 · 图书馆 · 地铁站 · 派出所：12 座社区守护者的家",
        "building:安全守护",
        "00-city-life-overview.svg",
    ),
    (
        "04-city-buildings-2.md",
        "LIFE-04",
        "城市建筑馆",
        "邮局 · 菜市场 · 公园 · 学校 · 加油站 · 火车站 · 银行：12 座生活伙伴的家",
        "building:生活便利,文化成长,自然休憩,交通出行",
        "00-city-life-overview.svg",
    ),
    (
        "05-heroes.md",
        "LIFE-05",
        "职业人物馆",
        "城市安静的守护者：消防员 · 医生 · 警察 · 环卫工...",
        "occupation:安全守护",
        "02-city-heroes.svg",
    ),
    (
        "06-heroes-2.md",
        "LIFE-06",
        "职业人物馆",
        "文化成长与生活便利：老师 · 农民 · 图书管理员 · 建筑工人...",
        "occupation:文化成长,生活便利",
        "02-city-heroes.svg",
    ),
    (
        "07-transport.md",
        "LIFE-07",
        "职业人物馆",
        "上班和下班：司机 · 邮递员 · 快递员...",
        "occupation:交通出行,自然休憩",
        "03-three-transport.svg",
    ),
    (
        "08-money-lesson.md",
        "LIFE-08",
        "财商启蒙",
        "三颗透明小罐罐：孩子自己的第一堂「金钱课」",
        "quiz:财商",
        "05-money-play-game.svg",
    ),
    (
        "09-rainbow-plate.md",
        "LIFE-09",
        "食育启蒙",
        "彩虹餐盘：每一天都有 5 种颜色的小食物",
        "recipe:肉+菜",
        "07-rainbow-plate.svg",
    ),
    (
        "10-recipes-spring-summer.md",
        "LIFE-10",
        "亲子食谱",
        "春夏篇：12 道 3 步免开火快手餐",
        "recipe:春,夏",
        "09-recipe-calendar.svg",
    ),
    (
        "11-recipes-autumn-winter.md",
        "LIFE-11",
        "亲子食谱",
        "秋冬篇：12 道 3 步免开火快手餐",
        "recipe:秋,冬",
        "09-recipe-calendar.svg",
    ),
    (
        "12-city-quiz.md",
        "LIFE-12",
        "城市小为什么",
        "30 张好奇心问答卡：孩子要的世界运转为什么",
        "quiz:all",
        "04-life-six-rules.svg",
    ),
]


def _qa_block(qa: dict) -> str:
    opts = qa.get("options") or []
    if len(opts) != 3:
        return ""
    ans_idx = qa.get("answer", 0)
    letters = ["A", "B", "C"]
    lines = [f'\n??? tip "亲子小问答：{qa.get("q", "")}"']
    options_str = " ｜ ".join(f"{letters[i]}. {o}" for i, o in enumerate(opts))
    lines.append(f"    选项：{options_str}\n")
    correct = opts[ans_idx]
    lines.append(
        f"    **答案**：**{letters[ans_idx]}. {correct}** — {qa.get('explain', '')}"
    )
    return "\n".join(lines)


def _chapter_index_table(items: list[dict], kind: str) -> str:
    if not items:
        return ""
    if kind == "building":
        rows = [
            f"## 本卷速查表（共 {len(items)} 座）\n",
            "| 编号 | 名称 | 类别 |",
            "|---|---|---|",
        ]
        for b in items:
            rows.append(f"| {b['code']} | **{b['name']}** | {b['category']} |")
    elif kind == "occupation":
        rows = [
            f"## 本卷速查表（共 {len(items)} 位）\n",
            "| 编号 | 名称 | 类别 | 工作场所 |",
            "|---|---|---|---|",
        ]
        for o in items:
            rows.append(
                f"| {o['code']} | {o['emoji']} **{o['name']}** | {o['category']} | {o['building_id']} |"
            )
    else:
        rows = [
            f"## 本卷速查表（共 {len(items)} 道）\n",
            "| 编号 | 名称 | 食材 |",
            "|---|---|---|",
        ]
        for r in items:
            rows.append(
                f"| {r['code']} | **{r['name']}** | {'、'.join(r['ingredients'][:4])}... |"
            )
    return "\n".join(rows) + "\n\n---\n"


def _chapter_tail(items: list[dict], kind: str) -> str:
    if not items:
        return ""
    a, b = (items + items)[0], (items + items)[1] if len(items) > 1 else items[0]
    if kind == "building":
        qa1 = {
            "q": f"如果你在「{a['name']}」需要帮助，应该对里面穿什么制服的工作人员说「请帮帮我」？",
            "options": ["扫地的清洁工", "穿制服的岗位工作人员", "送外卖的骑手"],
            "answer": 1,
            "explain": f"答对啦！在「{a['name']}」里，穿制服的工作人员是最可靠的帮手。",
        }
        qa2 = {
            "q": f"「{b['name']}」里最温柔的一句问候是什么？",
            "options": ["大声嚷嚷", "说「您好，谢谢您」", "喊爸爸妈妈名字"],
            "answer": 1,
            "explain": f"答对啦！在「{b['name']}」里保持礼貌的问候是 3-6 岁孩子最好的礼物。",
        }
    elif kind == "occupation":
        qa1 = {
            "q": f"在路上遇到{a['emoji']}「{a['name']}」该如何打招呼？",
            "options": ["躲到妈妈身后", "挥手说「您好，谢谢」", "大叫「喂」"],
            "answer": 1,
            "explain": f"答对啦！向{a['name']}微笑并说「谢谢」是孩子的温柔礼物。",
        }
        qa2 = {
            "q": f"「{b['name']}」最有代表性的工具是什么？",
            "options": [b["emoji"], "📚", "🍉"],
            "answer": 0,
            "explain": f"答对啦！{b['emoji']} 是「{b['name']}」最显著的标志。",
        }
    else:
        qa1 = {
            "q": f"做《{a['name']}》时，3-6 岁孩子能独立完成哪一步？",
            "options": ["开火煮 5 分钟", "切菜与控制火候", "洗、撕、摆盘"],
            "answer": 2,
            "explain": "答对啦！3-6 岁孩子只参与洗 / 撕 / 摆盘的零火工序，刀与火由成人完成。",
        }
        qa2 = {
            "q": f"《{b['name']}》的食材里，哪个颜色最鲜艳？",
            "options": [b["ingredients"][0], "白色", "灰色"],
            "answer": 0,
            "explain": f"答对啦！《{b['name']}》里 {b['ingredients'][0]} 是最上镜的颜色。",
        }
    return (
        "---\n\n"
        "## 🌙 章末睡前 3 分钟\n\n"
        + _qa_block(qa1).replace('??? tip "亲子小问答', '??? tip "章末亲子问答 1')
        + "\n\n"
        + _qa_block(qa2).replace('??? tip "亲子小问答', '??? tip "章末亲子问答 2')
        + "\n\n### 安静读 1 分钟\n\n"
        "合上书，爸爸妈妈与孩子各自闭上眼睛 20 秒——回想今天最打动的一张画面，"
        "用 1 句话告诉对方「为什么它被记住了」。"
    )


def render_building(
    b: dict, m: dict, buildings_by_id: dict[str, dict] | None = None
) -> str:
    author = m.get("author", "Wikimedia Commons")
    lic = m.get("license", "Open License")
    en = template_enrichment(b, "building")
    mag_lines = "\n".join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    if looks and buildings_by_id:
        names = [
            buildings_by_id.get(x, {}).get("name", x)
            for x in looks
            if x in buildings_by_id
        ]
        looks_str = (
            "、".join(f"《{n}》" for n in names) if names else "（本卷内对照待补全）"
        )
    else:
        looks_str = "（本卷内对照待补全）"
    return f"""## {b["code"]} · {b["name"]}

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill">{b["category"]}</span>
</div>

![{b["name"]}](assets/photos/{b["id"]}.webp)

> **🌏 城市氛围**：{en["habitat"]}
> **📜 时代背景**：{en["era_background"]}

- **👶 3 岁指着看**：{b["age3"]}
- **🤔 4 岁为什么**：{b["age4"]}
- **🔬 5–6 岁小科学家**：{b["age5"]}
- **✨ 哇！冷知识**：{b["fun_fact"]}
- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 古诗古话**：{en["poem_or_song"]}
- **🎨 亲子手工**：{en["hands_on"]}
- **👀 同类场所对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🏠 亲子互动**：{b["interaction"]}
- **🌱 小区里的小提醒**：{b["neighborhood_cue"]}
- **🛡️ 安全与城市文明**：{en["safety_tip"]}
- *图源：{author}（{lic}）*
</div>
{_qa_block(en.get("parent_qa", {}))}
"""


def render_occupation(o: dict, occ_by_id: dict[str, dict] | None = None) -> str:
    en = template_enrichment(o, "occupation")
    mag_lines = "\n".join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    if looks and occ_by_id:
        names = [occ_by_id.get(x, {}).get("name", x) for x in looks if x in occ_by_id]
        looks_str = (
            "、".join(f"《{n}》" for n in names) if names else "（本卷内对照待补全）"
        )
    else:
        looks_str = "（本卷内对照待补全）"
    return f"""## {o["code"]} · {o["name"]}（{o["emoji"]}）

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill">{o["category"]}</span>
  <span class="enc-pill enc-pill-warm">📍 {o["building_id"]}</span>
</div>

> **🌏 工作现场**：{en["habitat"]}
> **📜 时代背景**：{en["era_background"]}

- **👶 3 岁指着看**：{o["age3"]}
- **🤔 4 岁为什么**：{o["age4"]}
- **🔬 5–6 岁小科学家**：{o["age5"]}
- **✨ 哇！冷知识**：{o["fun_fact"]}
- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 古诗古话**：{en["poem_or_song"]}
- **🎨 亲子手工**：{en["hands_on"]}
- **👀 同业对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🌱 亲子互动**：{o["interaction"]}
- **🛡️ 礼貌与文明**：{en["safety_tip"]}
</div>
{_qa_block(en.get("parent_qa", {}))}
"""


def render_recipe(r: dict, recipes_by_id: dict[str, dict] | None = None) -> str:
    en = template_enrichment(r, "recipe")
    ingredients = "、".join(r["ingredients"])
    mag_lines = "\n".join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    if looks and recipes_by_id:
        names = [
            recipes_by_id.get(x, {}).get("name", x) for x in looks if x in recipes_by_id
        ]
        looks_str = (
            "、".join(f"《{n}》" for n in names) if names else "（本卷内对照待补全）"
        )
    else:
        looks_str = "（本卷内对照待补全）"
    return f"""## {r["code"]} · {r["name"]}（{r["age_label"]}）

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill">{r["season"]}</span>
  <span class="enc-pill enc-pill-warm">🥕 {r["age_label"]}+</span>
</div>

> **🌏 餐桌温情**：{en["habitat"]}
> **📜 食育小史**：{en["era_background"]}

**食材**：{ingredients}

1. {r["steps"][0]}
2. {r["steps"][1]}
3. {r["steps"][2]}

- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 古诗古话**：{en["poem_or_song"]}
- **🎨 亲子动作**：{en["hands_on"]}
- **👀 同款食谱对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🛡️ 安全与卫生**：{en["safety_tip"]}
</div>
{_qa_block(en.get("parent_qa", {}))}
"""


def render_quiz_card(q: dict, code: str) -> str:
    "".join(
        f"<li>{'✅' if i == q['answer'] else '▫️'} {opt}</li>"
        for i, opt in enumerate(q["options"])
    )
    return f"""## {code} · {q["q"]}

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill">🤔 {code}</span>
</div>

{chr(10).join(f"- {opt}" for opt in q["options"])}

✨ 解析：{q["expl"]}
</div>
"""


def render_readme(life: dict) -> str:
    buildings = life["buildings"]
    occupations = life["occupations"]
    recipes = life["recipes"]
    quiz = life["quiz"]
    return """# LIFE-00｜想想的城市运转与生活社会馆

> 献给**想想妈妈**和**想想**的 3–6 岁城市社会与社区公民启蒙绘本馆：**12 座社区建筑实拍 WebP**（消防局 / 医院 / 图书馆 / 地铁 / 派出所 / 邮局 / 菜市场 / 公园 / 学校 / 加油站 / 火车站 / 银行） + **36 位亲切职业叔叔阿姨**（消防员 / 医生 / 警察 / 教师 / 司机 / 邮递员 / 环卫工人 / 农民 / 建筑工人...） + **24 道周末 3 步免开火亲子食谱** + **30 张「城市小为什么」好奇心问答卡**，配备护眼零广告的 **[想想的城市生活 PWA 游乐场](playground/)**（社区地图 · 职业闪卡 · 彩虹餐盘 · 虚拟小商店找零 · A4 打印中心）。

![想想的城市运转与生活社会馆全景路线](assets/svg/00-city-life-overview.svg)

## 全书目录（13 篇 · 12 建筑 + 36 职业 + 24 食谱 + 30 城市小问答）

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|
| LIFE-01 | 指南 | [3-6 岁家长使用全攻略](01-how-to-community.md) | 走走逛逛 · 最佳方法 |
"""

    ch_rows = []
    for fname, code, stage, title, kind, svg in CHAPTER_SPEC:
        if kind.startswith("building:"):
            cats = kind.split(":")[1].split(",")
            count = sum(1 for b in buildings if b["category"] in cats)
        elif kind.startswith("occupation:"):
            cats = kind.split(":")[1].split(",")
            count = sum(1 for o in occupations if o["category"] in cats)
        elif kind == "quiz:财商":
            count = 1
        elif kind.startswith("recipe:") and kind.endswith(",菜"):
            count = 0  # placeholder
        elif kind.startswith("recipe:"):
            seasons = kind.split(":")[1].split(",")
            count = sum(1 for r in recipes if r["season"] in seasons)
        else:
            count = len(quiz)
        ch_rows.append(f"| {code} | {stage} | [{title}]({fname}) | {count} 件 |")
    return "\n".join(
        [
            """# LIFE-00｜想想的城市运转与生活社会馆

> 献给**想想妈妈**和**想想**的 3–6 岁城市社会与社区公民启蒙绘本馆：**12 座社区建筑实拍 WebP** + **36 位亲切职业叔叔阿姨** + **24 道周末 3 步免开火亲子食谱** + **30 张「城市小为什么」好奇心问答卡**，配备护眼零广告的 **[想想的城市生活 PWA 游乐场](playground/)**。

![想想的城市运转与生活社会馆全景路线](assets/svg/00-city-life-overview.svg)

## 全书目录

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|
""",
            *ch_rows,
            "",
            "## 安全与隐私底线",
            "",
            "- **全部 12 张建筑照片与全部插画都是开放许可**：取自 Wikimedia Commons 开放许可（CC0 / PD / CC BY / CC BY-SA），本地 WebP 静态打包，无商用与裂图风险，逐条署名见 [`CREDITS.md`](../CREDITS.md)。",
            "- **零上传家庭隐私**：想想每天帮爸爸妈妈干了什么、学过哪些职业卡，全部只存自家本机，支持一键导出完整 JSON 备份。",
            "- **负责任的城市科普**：本馆所有数据都来自公开资料，建筑与职业信息以 2026 年的常见常识为准，不传授具体公司运营细节，也不替代家校安全课。",
            "- **护眼舒适阅读**：支持无波点暖纸 / 暖杏护眼 / 柔和暗夜三色温、三档字号、专注阅读模式与 15 分钟温柔护眼提醒。",
            "",
            "## 方法与原则",
            "",
            "带孩子看世界，先让孩子成为「好孩子」，善待身边每一个亲爱的职业人：",
            "",
            "1. **每周逛一次社区**：幼儿园 → 菜市场 → 公园 → 图书馆，实践 90 分钟，让社区成为孩子的小大学",
            "2. **每天都练 3 个公共手机号**：110 / 119 / 120，和父母配合，遇到火、病、走失都不慌",
            "3. **每周 1 张亲子食谱卡**：从沙拉到馄饨，全程食材感性与星级营养",
            "4. **给孩子 5 元零花钱，3 个罐罐分**：【花 · 存 · 分享】，让孩子从小理解金钱的温柔",
            "5. **每天坚持 15 分钟护眼小提醒 + 10 小时充足睡眠**，守住孩子从 3 岁到 18 岁的健康！",
        ]
    )


def render_ch01() -> str:
    return """# LIFE-01｜指南｜3–6 岁家长使用全攻略：最好的城市启蒙是每天走一次回家路

> 「妈妈，今天我觉得那个消防员叔叔比超人还厉害。」「是的，他们就是我们的邻居英雄。」——最好的城市启蒙不是背清单，而是让孩子知道身边每个闪闪发光的工作都很有意思。

![城市安静的守护者](assets/svg/02-city-heroes.svg)

## 1. 三岁、四岁、五六岁怎么用这本小社会手册？

- **3是最简单的**：每天走回家走 10 分钟，问我「今天看到了几个建筑？它们是谁的家？」
- **4岁（表情与称呼）**：能对路人礼貌点头、微笑、说「谢谢」。
- **5–6 岁（原因与逻辑）**：能理解「为什么在消防局有4个停车场」或「妈妈为什么每天搬10次菜」。

![3 个公共手机号](assets/svg/01-three-emergency-numbers.svg)

## 2. 这套馆的「5 条安全使用原则」

1. 每周逛一次社区（幼儿园 → 菜市场 → 公园 → 图书馆），90 分钟恰到好处。
2. 练习 3 个公共手机号：「110 警察」、「119 消防」、「120 医生」。
3. 每周 1 张免开火食谱卡，全程孩子参与，用手用心吃出彩虹。
4. 每周给孩子 5 元零花钱，分 3 份【花 · 存 · 分享】，温柔完成孩子第一堂金钱课。
5. 每天坚持 15 分钟护眼小提醒与 10 小时充足睡眠。

![城市环游路线](assets/svg/06-city-walk-route.svg)

## 3. 这套馆的每日小仪式

- **睡前 3 分钟城市奇妙夜**：听听「今天身边的社区新闻」与「那个背影最后的英雄」
- **醒来 1 分钟彩虹小餐盘**：选今天的色彩，认识本周的蔬菜代表色
- **下午 90 分钟社区小大学**：跟着我们设计的「家庭城市环游」去认识爸爸妈妈的工作场所
"""


def render_outputs() -> dict[Path, str]:
    life = json.loads((DATA_DIR / "life.json").read_text(encoding="utf-8"))
    manifest = json.loads(
        (DATA_DIR / "media_manifest.json").read_text(encoding="utf-8")
    ).get("items", {})

    buildings = life["buildings"]
    occupations = life["occupations"]
    recipes = life["recipes"]
    quiz = life["quiz"]

    outputs: dict[Path, str] = {
        BOOK_DIR / "README.md": render_readme(life),
        BOOK_DIR / "01-how-to-community.md": render_ch01(),
    }

    # 02 emergency numbers chapter
    outputs[
        BOOK_DIR / "02-emergency-numbers.md"
    ] = """# LIFE-02｜安全守护｜3 个公共手机号：110 / 119 / 120

![3 个公共手机号](assets/svg/01-three-emergency-numbers.svg)

> 这 3 个电话号码，每个中国孩子从小就要牢记于心。每周练习一次，让想想在关键时刻能冷静说出最重要的话。

## 1. 消防局 119 🚒

遇到火灾、小动物卡在树上、电线杆倒塌时，冷静的打电话给消防局。

- **打消防电话**：119
- **说 3 句话**：我的名字是 · 我的家是 · 火灾在哪里
- **在电话中保持聆听**：电话那头的消防员会告诉我们下一步怎么保护家人
- **要练习小口诀**「一听见火，119，红车闪闪，救我最快！」

## 2. 医院急救 120 🚑

阿姨生病或小动物摔倒时，打电话给医院急救站，医生叔叔会开车赶来。

- **打医院电话**：120
- **说 3 句话**：我的名字是 · 我的家是 · 需要急救的人在哪里
- **保持冷静，不慌张**：站在原地不动，等医生叔叔前来
- **要练习小口诀**「病人打电话，120，救护车，白房到家！」

## 3. 警察 110 👮

走丢、坏人、奇奇怪怪的人追赶你时，打电话给警察叔叔，他们会很快出现。

- **打警察电话**：110
- **说 3 句话**：我的名字是 · 我的家是 · 需要帮助的人在哪里
- **不要羞于大声承诺**：打警察电话一点也不害羞
- **要练习小口诀**「110 警察，找到走丢的我，好孩子回家！」

## 4. 其他重要电话（5–6 岁再学）

- **全国服务热线 12345**：所有城市事务（自来水、燃气、快递丢了、老师老师、市场投诉）都可以打
- **消费者投诉 12315**：买到过期食品或价格不对的商品可以打
- **报警短信 110-conversation**：如果不方便打电话，也可以发短信 110 描述位置

> 「想到远方的他，120；想到近处的火，119；想到走失的小妹妹，110」——帮助孩子把这三个号码配上小诗，一辈子不会忘。
"""

    # 03-04 city buildings chapters
    safety_buildings = [b for b in buildings if b["category"] == "安全守护"]
    life_buildings = [b for b in buildings if b["category"] != "安全守护"]
    buildings_by_id = {b["id"]: b for b in buildings}
    occ_by_id = {o["id"]: o for o in occupations}

    outputs[BOOK_DIR / "03-city-buildings.md"] = (
        "# LIFE-03｜城市建筑馆｜消防局 · 医院 · 图书馆：12 座守护者的家\n\n"
        f"![12 座社区建筑](assets/svg/00-city-life-overview.svg)\n\n"
        f"> 本章收录 **{len(safety_buildings)} 座安全守护建筑**，教我们遇火、遇病、遇坏叔叔怎么冷静应对！\n\n"
        + _chapter_index_table(safety_buildings, "building")
        + "\n".join(
            render_building(b, manifest.get(f"building:{b['id']}", {}), buildings_by_id)
            for b in safety_buildings
        )
        + _chapter_tail(safety_buildings, "building")
    )
    outputs[BOOK_DIR / "04-city-buildings-2.md"] = (
        "# LIFE-04｜城市建筑馆｜邮局 · 菜市场 · 公园 · 学校 · 加油站 · 火车站 · 银行：12 座生活伙伴\n\n"
        f"![12 座社区建筑](assets/svg/00-city-life-overview.svg)\n\n"
        f"> 本章收录 **{len(life_buildings)} 座生活伙伴建筑**（邮局/菜市场/公园/学校/加油站/火车站/银行），让孩子懂得城市里每一个角落都需要专业人士的温柔付出！\n\n"
        + _chapter_index_table(life_buildings, "building")
        + "\n".join(
            render_building(b, manifest.get(f"building:{b['id']}", {}), buildings_by_id)
            for b in life_buildings
        )
        + _chapter_tail(life_buildings, "building")
    )

    # 05-07 occupation chapters
    safety_occs = [o for o in occupations if o["category"] == "安全守护"]
    culture_life_occs = [
        o for o in occupations if o["category"] in ("文化成长", "生活便利")
    ]
    transport_occs = [
        o for o in occupations if o["category"] in ("交通出行", "自然休憩")
    ]

    outputs[BOOK_DIR / "05-heroes.md"] = (
        "# LIFE-05｜职业人物馆｜安全守护：消防员 · 医生 · 护士 · 警察...\n\n"
        f"![城市安静的守护者](assets/svg/02-city-heroes.svg)\n\n"
        f"> 本章收录 **{len(safety_occs)} 位安全守护专业叔叔阿姨**，他们夜以继日守护着我们的社区！\n\n"
        + _chapter_index_table(safety_occs, "occupation")
        + "\n".join(render_occupation(o, occ_by_id) for o in safety_occs)
        + _chapter_tail(safety_occs, "occupation")
    )
    outputs[BOOK_DIR / "06-heroes-2.md"] = (
        "# LIFE-06｜职业人物馆｜文化成长与生活便利：老师 · 农民 · 图书管理员 · 厨师 · 理发师...\n\n"
        f"![城市安静的守护者](assets/svg/02-city-heroes.svg)\n\n"
        f"> 本章收录 **{len(culture_life_occs)} 位文化与生活工作者**，他们是孩子日常旅程中最温柔的陪伴者！\n\n"
        + _chapter_index_table(culture_life_occs, "occupation")
        + "\n".join(render_occupation(o, occ_by_id) for o in culture_life_occs)
        + _chapter_tail(culture_life_occs, "occupation")
    )
    outputs[BOOK_DIR / "07-heroes-3.md"] = (
        "# LIFE-07｜职业人物馆｜交通出行 & 自然休憩：司机 · 邮递员 · 快递员 · 保洁员 · 园丁...\n\n"
        f"![3 种城市车马](assets/svg/03-three-transport.svg)\n\n"
        f"> 本章收录 **{len(transport_occs)} 位城市车马与自然守望员**，他们把我们连在一起！\n\n"
        + _chapter_index_table(transport_occs, "occupation")
        + "\n".join(render_occupation(o, occ_by_id) for o in transport_occs)
        + _chapter_tail(transport_occs, "occupation")
    )

    # 05-07 occupation chapters
    safety_occs = [o for o in occupations if o["category"] == "安全守护"]
    culture_life_occs = [
        o for o in occupations if o["category"] in ("文化成长", "生活便利")
    ]
    transport_occs = [
        o for o in occupations if o["category"] in ("交通出行", "自然休憩")
    ]

    outputs[BOOK_DIR / "05-heroes.md"] = (
        "# LIFE-05｜职业人物馆｜安全守护：消防员 · 医生 · 护士 · 警察...\n\n"
        f"![城市安静的守护者](assets/svg/02-city-heroes.svg)\n\n"
        f"> 本章收录 **{len(safety_occs)} 位安全守护专业叔叔阿姨**，他们夜以继日守护着我们的社区！\n\n"
        + "\n".join(render_occupation(o) for o in safety_occs)
    )
    outputs[BOOK_DIR / "06-heroes-2.md"] = (
        "# LIFE-06｜职业人物馆｜文化成长与生活便利：老师 · 农民 · 图书管理员 · 厨师 · 理发师...\n\n"
        f"![城市安静的守护者](assets/svg/02-city-heroes.svg)\n\n"
        f"> 本章收录 **{len(culture_life_occs)} 位文化与生活工作者**，他们是孩子日常旅程中最温柔的陪伴者！\n\n"
        + "\n".join(render_occupation(o) for o in culture_life_occs)
    )
    outputs[BOOK_DIR / "07-heroes-3.md"] = (
        "# LIFE-07｜职业人物馆｜交通出行 & 自然休憩：司机 · 邮递员 · 快递员 · 保洁员 · 园丁...\n\n"
        f"![3 种城市车马](assets/svg/03-three-transport.svg)\n\n"
        f"> 本章收录 **{len(transport_occs)} 位城市车马与自然守望员**，他们把我们连在一起！\n\n"
        + "\n".join(render_occupation(o) for o in transport_occs)
    )

    # 08 money lesson
    outputs[
        BOOK_DIR / "08-money-lesson.md"
    ] = """# LIFE-08｜财商启蒙｜三颗透明小罐罐：孩子自己的第一堂「金钱课」

![三颗透明小罐罐](assets/svg/05-money-play-game.svg)

> 每周给孩子 5 元零花钱，让孩子动手把它分到【花 · 存 · 分享】3 颗透明小罐罐里，1 年后她就能理解：钱不是玩物，而是温柔的种子。

## 1. 🌸 花的小罐（每周 2 元）

这是孩子可以 **自由花掉** 的小零花钱。

- 在小摊位选购一颗糖、一根晨光笔、一张贴纸
- **原则**：孩子可以自己选择买什么，家长只看护不主动建议
- **小提醒**：4 岁孩子每周 2 元可以完整体验从「想要」到「选择」的过程

## 2. 🌟 存的小罐（每周 2 元）

这是孩子 **每周存下来** 的小储蓄罐。

- **目标**：梦想买一件 30 元的玩具书或主题玩具
- **原则**：每个月月底看一眼存了多少，最低标准 8 元
- **小提醒**：6 个月能存 48 元，孩子就能理解「积少成多」

## 3. 🤝 分享的小罐（每周 1 元）

这是孩子可以 **温柔分享** 的零花钱。

- **方法**：每月月底全家投票选出要帮的家庭或社区伙伴（母亲/清洁工阿姨/社区老人）
- **原则**：用 1 元亲手送出去，一定要开一张孩子签名的纸条
- **小提醒**：3-6 岁的孩子每月仅 1 元的参与活动，就足够培养她一生的慈悲

## 家庭实施细则（2 分钟说明）

1. **Monday 傍晚**全家把上周的 3 元罐罐都打开，各数各数
2. **孩子为自己打分**：
   - ✅ 我全部花完且存到了计划目标吗？
   - ✅ 我在这周观察到的好心胡禹吗？
3. **父母只观察不判断**：无论怎样，给孩子一个温柔的拥抱为「礼物」

![睡眠 10 小时好身体](assets/svg/04-life-six-rules.svg)

> 长期：1 年后，孩子会自己算「**如果我持续存 5 年，我可以买对自己最好的礼物**」，这种自信是 100 斤的钱也买不到的财富课！
"""

    # 09 rainbow plate + 10/11 recipes
    spring_recipes = [r for r in recipes if r["season"] == "春"]
    summer_recipes = [r for r in recipes if r["season"] == "夏"]
    autumn_recipes = [r for r in recipes if r["season"] == "秋"]
    winter_recipes = [r for r in recipes if r["season"] == "冬"]

    outputs[
        BOOK_DIR / "09-rainbow-plate.md"
    ] = """# LIFE-09｜食育启蒙｜彩虹餐盘：每一天都有 5 种颜色的小食物

![彩虹餐盘](assets/svg/07-rainbow-plate.svg)

> 每周一盘彩虹餐，不挑剔的孩子自然健康——不教育孩子「该吃什么」，而是把彩虹放进她的手中。

## 每一天 5 种颜色，孩子的心跟胃都会开花

- 🔴 **红**：西红柿、苹果、红椒——帮助孩子的心脏和眼睛
- 🟠 **橙**：胡萝卜、南瓜、柑橘——帮助孩子的皮肤和小表情
- 🟡 **黄**：玉米、香蕉、黄椒——帮助孩子的神经和脑力
- 🥬 **绿**：青菜、青椒、黄瓜——帮助孩子的消化和免疫力
- 🔵 **蓝紫**：紫甘蓝、蓝莓、紫葡萄——保护孩子的视力与骨骼

> 「红色不是甜，绿色不是苦，紫色意味着我爱你」——教孩子把颜色当作好朋友，把吃饭变成每天最柔软的小冒险！
"""

    outputs[BOOK_DIR / "10-recipes-spring-summer.md"] = (
        "# LIFE-10｜亲子食谱｜春夏篇：12 道 3 步免开火快手餐\n\n"
        f"![25 张月历食谱](assets/svg/09-recipe-calendar.svg)\n\n"
        f"> 本章收录 **{len(spring_recipes) + len(summer_recipes)} 道春夏食谱**，全部是 3 步免开火、5 岁孩子就能直接参手的「安全沙拉台菜」！\n\n"
        "## 🌸 春季（3-5 月）：清爽沙拉系\n\n"
        + "\n".join(render_recipe(r) for r in spring_recipes)
        + "\n\n## ☀️ 夏季（6-8 月）：冰淇淋与凉爽系\n\n"
        + "\n".join(render_recipe(r) for r in summer_recipes)
    )

    outputs[BOOK_DIR / "11-recipes-autumn-winter.md"] = (
        "# LIFE-11｜亲子食谱｜秋冬篇：12 道 3 步免开火快手餐\n\n"
        f"![24 张月历食谱](assets/svg/09-recipe-calendar.svg)\n\n"
        f"> 本章收录 **{len(autumn_recipes) + len(winter_recipes)} 道秋冬食谱**，既营养又清爽，全程「孩子手参与」是重点！\n\n"
        "## 🍂 秋季（9-11 月）：温暖泡芙系\n\n"
        + "\n".join(render_recipe(r) for r in autumn_recipes)
        + "\n\n## ❄️ 冬季（12-2 月）：炖汤与泡芙系\n\n"
        + "\n".join(render_recipe(r) for r in winter_recipes)
    )

    # 12 quiz
    quiz_blocks = []
    for i, q in enumerate(quiz, start=1):
        quiz_blocks.append(render_quiz_card(q, f"Q{i:02d}"))
    outputs[BOOK_DIR / "12-city-quiz.md"] = (
        "# LIFE-12｜城市小为什么｜30 张好奇心问答卡\n\n"
        f"![6 件生活小本领](assets/svg/04-life-six-rules.svg)\n\n"
        f"> 本章收录 **{len(quiz)} 张好奇心问答卡**（每张 1 题 + 3 个选项 + 解析），非常适合睡前 5 分钟抢答或周末家庭表演！\n\n"
        + "\n".join(quiz_blocks)
    )

    # playground/data.js
    svg_assets = [
        f"../assets/svg/{p.name}"
        for p in sorted((BOOK_DIR / "assets" / "svg").glob("*.svg"))
    ]
    pg_buildings = []
    for b in buildings:
        m = manifest.get(f"building:{b['id']}", {})
        item = dict(b)
        item["photo"] = f"../assets/photos/{b['id']}.webp"
        item["credit"] = (
            f"{m.get('author', 'Wikimedia Commons')}（{m.get('license', 'Open License')}）"
        )
        item["source_url"] = m.get("source_url", "")
        pg_buildings.append(item)
    payload = {
        "version": "1.0",
        "buildings": pg_buildings,
        "occupations": occupations,
        "recipes": recipes,
        "quiz": quiz,
        "svgAssets": svg_assets,
    }
    outputs[PG_DIR / "data.js"] = (
        "// Auto-generated from data/life.json via tools/sync_data.py — do not hand-edit.\n"
        f"window.LIFE_DATA = {json.dumps(payload, ensure_ascii=False)};\n"
    )
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = render_outputs()
    if args.check:
        stale = [
            str(path.relative_to(ROOT))
            for path, content in outputs.items()
            if not path.exists() or path.read_text(encoding="utf-8") != content
        ]
        if stale:
            print("sync_data --check FAILED. Stale:", ", ".join(stale), file=sys.stderr)
            return 1
        print(f"OK: synced {len(outputs)} city-life files in sync.")
        return 0

    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"OK: synced {len(outputs) - 1} book chapters + playground/data.js.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
