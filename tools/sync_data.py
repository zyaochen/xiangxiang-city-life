#!/usr/bin/env python3
"""Sync data/life.json + media manifest into 12 book/*.md chapters + playground/data.js."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from life_depth import (
    render_ch01_community,
    render_ch02_emergency,
    render_ch08_money,
    render_ch09_rainbow,
)
from life_enrich import template_enrichment

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BOOK_DIR = ROOT / "book"
PG_DIR = ROOT / "playground"


def _card_rel(prefix: str, item_id: str) -> str:
    """Prefer upgraded watercolor WebP when present, else fall back to SVG."""
    webp = BOOK_DIR / "assets" / "cards" / f"{prefix}-{item_id}.webp"
    ext = "webp" if webp.is_file() else "svg"
    return f"assets/cards/{prefix}-{item_id}.{ext}"


CHAPTER_SPEC = [
    (
        "02-emergency-numbers.md",
        "LIFE-02",
        "指南与安全",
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
        "财商与亲子食谱",
        "三颗透明小罐罐：孩子自己的第一堂「金钱课」",
        "quiz:财商",
        "05-money-play-game.svg",
    ),
    (
        "09-rainbow-plate.md",
        "LIFE-09",
        "财商与亲子食谱",
        "彩虹餐盘：每一天都有 5 种颜色的小食物",
        "recipe:肉+菜",
        "07-rainbow-plate.svg",
    ),
    (
        "10-recipes-spring-summer.md",
        "LIFE-10",
        "财商与亲子食谱",
        "春夏篇：12 道 3 步免开火快手餐",
        "recipe:春,夏",
        "09-recipe-calendar.svg",
    ),
    (
        "11-recipes-autumn-winter.md",
        "LIFE-11",
        "财商与亲子食谱",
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


def _clean_sister_link(raw: str, self_repo: str = "xiangxiang-city-life") -> str:
    """Drop self-referential links back to this pavilion."""
    if not raw:
        return ""
    kept = [
        part.strip()
        for part in raw.split("｜")
        if part.strip() and f"/{self_repo}/" not in part
    ]
    return " ｜ ".join(kept)


def _qa_block(qa: dict) -> str:
    opts = qa.get("options") or []
    if len(opts) != 3:
        return ""
    ans_idx = qa.get("answer", 0)
    letters = ["A", "B", "C"]
    lines = [f'\n??? tip "🎯 亲子小问答：{qa.get("q", "")}"']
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
            f'??? info "📋 本卷建筑速查表（共 {len(items)} 座，点此展开）"\n',
            "    | 编号 | 名称 | 类别 |",
            "    |---|---|---|",
        ]
        for b in items:
            rows.append(f"    | {b['code']} | **{b['name']}** | {b['category']} |")
    elif kind == "occupation":
        rows = [
            f'??? info "📋 本卷职业速查表（共 {len(items)} 位，点此展开）"\n',
            "    | 编号 | 名称 | 类别 | 工作场所 |",
            "    |---|---|---|---|",
        ]
        for o in items:
            rows.append(
                f"    | {o['code']} | {o['emoji']} **{o['name']}** | {o['category']} | {o['building_id']} |"
            )
    else:
        rows = [
            f'??? info "📋 本卷食谱速查表（共 {len(items)} 道，点此展开）"\n',
            "    | 编号 | 名称 | 食材 |",
            "    |---|---|---|",
        ]
        for r in items:
            rows.append(
                f"    | {r['code']} | **{r['name']}** | {'、'.join(r['ingredients'][:4])}... |"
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
        + _qa_block(qa1).replace('??? tip "🎯 亲子小问答', '??? tip "🎯 章末亲子问答 1')
        + "\n\n"
        + _qa_block(qa2).replace('??? tip "🎯 亲子小问答', '??? tip "🎯 章末亲子问答 2')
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

    ext_lines = [
        f"- **🌏 城市氛围**：{en['habitat']}",
        f"- **📜 时代背景**：{en['era_background']}",
        f"- **✨ 哇！冷知识**：{b['fun_fact']}",
        "- **🔍 放大镜 3 个特征**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 古诗古话**：{en['poem_or_song']}",
        f"- **🎨 亲子手工**：{en['hands_on']}",
        f"- **🌱 小区里的小提醒**：{b['neighborhood_cue']}",
        f"- **🛡️ 安全与城市文明**：{en['safety_tip']}",
        f"- **👀 同类场所对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_lines.append(f"- *图源：{author}（{lic}）*")
    ext_body = "\n".join(f"    {line}" for line in ext_lines)

    return f"""## {b["code"]} · {b["name"]}

<div class="enc-card" markdown="1">
<div class="enc-meta">
  <span class="enc-pill">{b["category"]}</span>
</div>

![{b["name"]}](assets/photos/{b["id"]}.webp)

- **👶 3 岁指着看**：{b["age3"]}
- **🤔 4 岁为什么**：{b["age4"]}
- **🔬 5–6 岁小科学家**：{b["age5"]}
- **🏠 亲子互动**：{b["interaction"]}
</div>

??? note "📖 给妈妈的延伸 · 城市背景、手工与安全"

{ext_body}
{_qa_block(en.get("parent_qa", {}))}
"""


def render_occupation(o: dict, occ_by_id: dict[str, dict] | None = None) -> str:
    en = template_enrichment(o, "occupation")
    looks = en.get("lookalikes") or []
    if looks and occ_by_id:
        names = [occ_by_id.get(x, {}).get("name", x) for x in looks if x in occ_by_id]
        looks_str = (
            "、".join(f"《{n}》" for n in names) if names else "（本卷内对照待补全）"
        )
    else:
        looks_str = "（本卷内对照待补全）"

    ext_lines = [
        f"- **🌏 工作现场**：{en['habitat']}",
        f"- **📜 时代背景**：{en['era_background']}",
        f"- **✨ 哇！冷知识**：{o['fun_fact']}",
        "- **🔍 放大镜 3 个特征**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 古诗古话**：{en['poem_or_song']}",
        f"- **🎨 亲子手工**：{en['hands_on']}",
        f"- **🛡️ 礼貌与文明**：{en['safety_tip']}",
        f"- **👀 同业对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_body = "\n".join(f"    {line}" for line in ext_lines)

    return f"""## {o["code"]} · {o["name"]}（{o["emoji"]}）

<div class="enc-card" markdown="1">
![{o["name"]}]({_card_rel("occ", o["id"])})

<div class="enc-meta">
  <span class="enc-pill">{o["category"]}</span>
  <span class="enc-pill enc-pill-warm">📍 {o["building_id"]}</span>
</div>

- **👶 3 岁指着看**：{o["age3"]}
- **🤔 4 岁为什么**：{o["age4"]}
- **🔬 5–6 岁小科学家**：{o["age5"]}
- **🌱 亲子互动**：{o["interaction"]}
</div>

??? note "📖 给妈妈的延伸 · 职业故事、手工与礼貌"

{ext_body}
{_qa_block(en.get("parent_qa", {}))}
"""


def render_recipe(r: dict, recipes_by_id: dict[str, dict] | None = None) -> str:
    en = template_enrichment(r, "recipe")
    ingredients = "、".join(r["ingredients"])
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

    ext_lines = [
        f"- **🌏 餐桌温情**：{en['habitat']}",
        f"- **📜 食育小史**：{en['era_background']}",
        "- **🔍 放大镜 3 个特征**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 古诗古话**：{en['poem_or_song']}",
        f"- **🎨 亲子动作**：{en['hands_on']}",
        f"- **🛡️ 安全与卫生**：{en['safety_tip']}",
        f"- **👀 同款食谱对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_body = "\n".join(f"    {line}" for line in ext_lines)

    return f"""## {r["code"]} · {r["name"]}（{r["age_label"]}）

<div class="enc-card" markdown="1">
![{r["name"]}]({_card_rel("recipe", r["id"])})

<div class="enc-meta">
  <span class="enc-pill">{r["season"]}</span>
  <span class="enc-pill enc-pill-warm">🥕 {r["age_label"]}+</span>
</div>

**食材**：{ingredients}

1. {r["steps"][0]}
2. {r["steps"][1]}
3. {r["steps"][2]}
</div>

??? note "📖 给妈妈的延伸 · 食育、互动与卫生安全"

{ext_body}
{_qa_block(en.get("parent_qa", {}))}
"""


def render_quiz_card(q: dict, code: str) -> str:
    letters = ["A", "B", "C"]
    ans_idx = int(q["answer"])
    opts_md = "\n".join(
        f"- **{letters[i]}.** {opt}" for i, opt in enumerate(q["options"])
    )
    return f"""## {code} · {q["q"]}

<div class="enc-card" markdown="1">
<div class="enc-meta">
  <span class="enc-pill">🤔 {code}</span>
  <span class="enc-pill enc-pill-warm">🎭 睡前情景抢答</span>
</div>

{opts_md}

??? tip "点击揭晓答案与亲子聊一聊"
    **正确答案**：**{letters[ans_idx]}. {q["options"][ans_idx]}**

    **✨ 讲给想想听**：{q["expl"]}

    **🎬 1 分钟家庭小演练**：把这道题当成过家家情景剧，请想想当小主角演一遍，演完给一个大大的击掌！
</div>
"""


def render_readme(life: dict) -> str:
    buildings = life["buildings"]
    occupations = life["occupations"]
    recipes = life["recipes"]
    quiz = life["quiz"]
    ch_rows = [
        "| LIFE-01 | 指南 | [3–6 岁家长使用全攻略：最好的城市启蒙是每天走一次回家路](01-how-to-community.md) | 方法论 |",
    ]
    for fname, code, stage, title, kind, _ in CHAPTER_SPEC:
        target = "07-heroes-3.md" if fname == "07-transport.md" else fname
        if kind == "safety":
            count_label = "3 个急救号"
        elif kind.startswith("building:"):
            cats = kind.split(":")[1].split(",")
            count_label = f"{sum(1 for b in buildings if b['category'] in cats)} 座"
        elif kind.startswith("occupation:"):
            cats = kind.split(":")[1].split(",")
            count_label = f"{sum(1 for o in occupations if o['category'] in cats)} 位"
        elif kind == "quiz:财商":
            count_label = "3 罐金钱课"
        elif kind == "recipe:肉+菜":
            count_label = "5 色彩虹盘"
        elif kind.startswith("recipe:"):
            seasons = kind.split(":")[1].split(",")
            count_label = f"{sum(1 for r in recipes if r['season'] in seasons)} 道"
        else:
            count_label = f"{len(quiz)} 题"
        ch_rows.append(f"| {code} | {stage} | [{title}]({target}) | {count_label} |")
    return "\n".join(
        [
            """# LIFE-00｜想想的城市运转与生活社会馆

> 献给**想想妈妈**和**想想**的 3–6 岁城市社会与社区公民启蒙知识库（**电子书给父母查方法，游乐场给孩子直接玩**）：**12 座社区建筑实拍 WebP**（消防局 / 医院 / 图书馆 / 地铁 / 派出所 / 邮局 / 菜市场 / 公园 / 学校 / 加油站 / 火车站 / 银行） + **36 位亲切职业叔叔阿姨** + **24 道周末亲子安全小食谱** + **30 张「城市小为什么」好奇心问答卡**，配备护眼零广告的 **[想想的城市生活 PWA 游乐场](playground/)**（社区地图 · 职业闪卡 · **好习惯与安全闯关** · 彩虹餐盘 · **大班商店找零** · A4 打印中心）。

![想想的城市运转与生活社会馆全景路线](assets/svg/00-city-life-overview.svg)

!!! tip "🗺️ 本馆在「幼儿园 3 年学前规划」中的专属担当"
    - **生活自理（小班起每天打卡）**：早晚刷牙洗脸、自己擦屁屁、自己穿脱衣、收拾整理玩具（游乐场 **[🛡️ 好习惯与安全](playground/)** 可点亮每日小星星）。
    - **社交原则（中班巩固）**：尊老爱幼绝不欺凌、受到任何委屈或伤害第一时间告诉爸妈、待人真诚善良。
    - **安全规范（小班→大班进阶）**：不玩水不玩火、不跟陌生人走；大班前背熟**家庭住址与爸爸手机号**（游乐场内置纯本机记忆遮挡卡）。
    - **大班数学实战**：**[🛒 大班商店找零](playground/)** 对应幼儿园大班「认钱与 20 以内加减」主线。

## 全书目录（12 篇 · 12 建筑 + 36 职业 + 24 食谱 + 30 城市小问答）

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|""",
            *ch_rows,
            "",
            "## 安全与隐私底线",
            "",
            "- **全部 12 张建筑照片与全部插画均采用开放许可**：取自 Wikimedia Commons 开放许可（CC0 / PD / CC BY / CC BY-SA），本地 WebP 静态打包，无商用与裂图风险，逐条署名见 [`CREDITS.md`](../CREDITS.md)。",
            "- **零上传家庭隐私**：想想打过卡的社区建筑、收藏的职业与食谱记录全部只存自家本机（`localStorage`），支持离线随时翻阅。",
            "- **儿童厨房与出行安全底线**：所有食谱均严格区分「家长用刀用火」与「孩子安全洗、撕、拌、摆盘」；应急电话与防走失规则以我国现行标准（110 / 119 / 120 / 12110 / 12345）为准。",
            "- **护眼舒适阅读**：支持无波点暖纸 / 暖杏护眼 / 柔和暗夜三色温、三档字号、专注阅读模式与 15 分钟温柔护眼提醒。",
            "",
            "## 方法与原则",
            "",
            "带孩子看世界，先从认识身边每一位闪闪发光的城市好朋友开始：",
            "",
            "1. **每周逛一次社区**：幼儿园 → 菜市场 → 公园 → 图书馆，把回家路走成孩子的「社区小大学」。",
            "2. **牢记 3 个急救号码**：110 报警、119 消防、120 急救，情景模拟练习遇事不慌。",
            "3. **每周 1 张亲子小食谱**：孩子只参与洗、撕、拌、摆盘，用五彩蔬果爱上好好吃饭。",
            "4. **每周 5 元分 3 个小罐**：【花 2 元 · 存 2 元 · 分享 1 元】，温柔开启第一堂财商课。",
            "5. **每天坚持 15 分钟护眼休息 + 10 小时充足睡眠**，守住孩子健康成长的每一天！",
        ]
    )


def render_ch01() -> str:
    return """# LIFE-01｜指南｜3–6 岁家长使用全攻略：最好的城市启蒙是每天走一次回家路

> 「妈妈，我觉得消防员叔叔比超人还厉害。」「是的，他们就是守护我们的邻居英雄。」——最好的城市启蒙不是背清单，而是让孩子看见身边每一份工作的温度与价值。

![城市安静的守护者](assets/svg/02-city-heroes.svg)

## 1. 三岁、四岁、五六岁怎么用这本小社会手册？

- **3 岁（从认建筑开始）**：每天放学走 10 分钟回家路，指着路边问「今天看见了几座建筑？那是谁工作的地方？」
- **4 岁（礼貌与称呼）**：见到保安叔叔、环卫阿姨、快递员和图书管理员，学会微笑点头、说一声「您好，谢谢您」。
- **5–6 岁（运转与逻辑）**：聊一聊「垃圾车凌晨几点工作」「为什么消防站建在每个片区附近」「自来水从哪里流进水龙头」。

![3 个公共手机号](assets/svg/01-three-emergency-numbers.svg)

## 2. 这套馆的「5 条安全使用原则」

1. 每周逛一次社区（幼儿园 → 菜市场 → 公园 → 图书馆），走走停停、边逛边聊。
2. 牢记 3 个急救号码：「110 警察」、「119 消防」、「120 急救」。
3. 每周 1 张亲子食谱卡，刀与火全由大人完成，孩子安全参与洗、撕、拌与摆盘。
4. 每周给孩子 5 元零花钱，分进 3 颗透明小罐【花 · 存 · 分享】，温柔启蒙金钱观。
5. 每天坚持 15 分钟护眼远眺提醒与 10 小时以上充足睡眠。

![城市环游路线](assets/svg/06-city-walk-route.svg)

## 3. 每日亲子小仪式

- **睡前 3 分钟城市奇妙夜**：聊一聊「今天在路上遇见了哪位城市守护者」。
- **餐前 1 分钟彩虹小餐盘**：数一数今天盘子里集齐了几种颜色的蔬果。
- **周末社区小散步**：拿着 A4 寻宝卡，认识家附近真实运转的社区角落。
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
        BOOK_DIR / "01-how-to-community.md": render_ch01_community(),
    }

    # 02 emergency numbers chapter
    outputs[BOOK_DIR / "02-emergency-numbers.md"] = render_ch02_emergency()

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

    # 08 money lesson
    outputs[BOOK_DIR / "08-money-lesson.md"] = render_ch08_money()

    # 09 rainbow plate + 10/11 recipes
    spring_recipes = [r for r in recipes if r["season"] == "春"]
    summer_recipes = [r for r in recipes if r["season"] == "夏"]
    autumn_recipes = [r for r in recipes if r["season"] == "秋"]
    winter_recipes = [r for r in recipes if r["season"] == "冬"]
    recipes_by_id = {r["id"]: r for r in recipes}

    outputs[BOOK_DIR / "09-rainbow-plate.md"] = render_ch09_rainbow()

    outputs[BOOK_DIR / "10-recipes-spring-summer.md"] = (
        "# LIFE-10｜财商与亲子食谱｜春夏篇：12 道亲子安全快手餐\n\n"
        f"![24 张月历食谱](assets/svg/09-recipe-calendar.svg)\n\n"
        f"> 本章收录 **{len(spring_recipes) + len(summer_recipes)} 道春夏食谱**，刀与火均由大人完成，3–6 岁孩子只参与安全的洗、撕、拌与摆盘！\n\n"
        + _chapter_index_table(spring_recipes + summer_recipes, "recipe")
        + "## 🌸 春季（3–5 月）：清爽春蔬沙拉系\n\n"
        + "\n".join(render_recipe(r, recipes_by_id) for r in spring_recipes)
        + "\n\n## ☀️ 夏季（6–8 月）：清凉果蔬酸奶系\n\n"
        + "\n".join(render_recipe(r, recipes_by_id) for r in summer_recipes)
        + _chapter_tail(spring_recipes + summer_recipes, "recipe")
    )

    outputs[BOOK_DIR / "11-recipes-autumn-winter.md"] = (
        "# LIFE-11｜财商与亲子食谱｜秋冬篇：12 道亲子暖心快手餐\n\n"
        f"![24 张月历食谱](assets/svg/09-recipe-calendar.svg)\n\n"
        f"> 本章收录 **{len(autumn_recipes) + len(winter_recipes)} 道秋冬食谱**，暖心营养，全程「大人掌勺切配 + 孩子小手摆盘」！\n\n"
        + _chapter_index_table(autumn_recipes + winter_recipes, "recipe")
        + "## 🍂 秋季（9–11 月）：金秋谷物蔬果系\n\n"
        + "\n".join(render_recipe(r, recipes_by_id) for r in autumn_recipes)
        + "\n\n## ❄️ 冬季（12–2 月）：暖胃粥面与小点系\n\n"
        + "\n".join(render_recipe(r, recipes_by_id) for r in winter_recipes)
        + _chapter_tail(autumn_recipes + winter_recipes, "recipe")
    )

    # 12 quiz
    quiz_blocks = []
    for i, q in enumerate(quiz, start=1):
        quiz_blocks.append(render_quiz_card(q, f"Q{i:02d}"))
    outputs[BOOK_DIR / "12-city-quiz.md"] = (
        "# LIFE-12｜城市小为什么｜30 张好奇心问答卡\n\n"
        f"![6 件生活小本领](assets/svg/04-life-six-rules.svg)\n\n"
        f"> 本章收录 **{len(quiz)} 张好奇心问答卡**（每张 1 题 + 3 个选项 + 解析），非常适合睡前 5 分钟抢答或周末家庭情景表演！\n\n"
        + "\n".join(quiz_blocks)
    )

    # playground/data.js (embed all 9 depth enrichment fields + card_svg!)
    def _attach(items: list[dict], kind: str) -> list[dict]:
        out = []
        for it in items:
            en = template_enrichment(it, kind)
            merged = dict(it)
            if kind == "occupation":
                merged["card_svg"] = f"../{_card_rel('occ', it['id'])}"
            elif kind == "recipe":
                merged["card_svg"] = f"../{_card_rel('recipe', it['id'])}"
            for ek in (
                "habitat",
                "era_background",
                "poem_or_song",
                "hands_on",
                "safety_tip",
                "magnifier_3",
                "parent_qa",
                "lookalikes",
            ):
                merged[ek] = en.get(ek)
            out.append(merged)
        return out

    svg_assets = (
        [
            f"../assets/svg/{p.name}"
            for p in sorted((BOOK_DIR / "assets" / "svg").glob("*.svg"))
        ]
        + [
            f"../assets/cards/{p.name}"
            for p in sorted((BOOK_DIR / "assets" / "cards").glob("*.webp"))
        ]
        + [
            f"../assets/cards/{p.name}"
            for p in sorted((BOOK_DIR / "assets" / "cards").glob("*.svg"))
            if not (BOOK_DIR / "assets" / "cards" / f"{p.stem}.webp").is_file()
        ]
    )
    pg_buildings = []
    for b in _attach(buildings, "building"):
        m = manifest.get(f"building:{b['id']}", {})
        b["photo"] = f"../assets/photos/{b['id']}.webp"
        b["credit"] = (
            f"{m.get('author', 'Wikimedia Commons')}（{m.get('license', 'Open License')}）"
        )
        b["source_url"] = m.get("source_url", "")
        pg_buildings.append(b)
    payload = {
        "version": "3.0",
        "buildings": pg_buildings,
        "occupations": _attach(occupations, "occupation"),
        "recipes": _attach(recipes, "recipe"),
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
