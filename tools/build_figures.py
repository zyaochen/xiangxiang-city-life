#!/usr/bin/env python3
"""Deterministic warm-paper storybook SVG generator for 《想想的城市运转与生活社会馆》."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "book" / "assets" / "svg"

FONT = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans CJK SC', -apple-system, sans-serif"
INK = "#2B2D3C"
MUTED = "#5D6475"

TONES = {
    "blue": ("#EFF8FF", "#1D6FA5", "#0C4A6E"),
    "green": ("#ECFDF5", "#1F6E4A", "#065F46"),
    "amber": ("#FFFBEB", "#D97706", "#78350F"),
    "coral": ("#FFF1EC", "#C85A32", "#9A3412"),
    "purple": ("#F5F3FF", "#7C4DBA", "#4C1D95"),
    "teal": ("#ECFEFF", "#0891B2", "#155E75"),
}


class LifeCanvas:
    def __init__(
        self,
        fig_id: str,
        w: int = 860,
        h: int = 500,
        title: str = "",
        subtitle: str = "",
    ) -> None:
        self.fig_id = fig_id
        self.w = w
        self.h = h
        self.elems: list[str] = []
        self.text_boxes: list[tuple[float, float, float, float, str]] = []
        self.defs = [
            '<linearGradient id="paperBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FFFDF8"/><stop offset="55%" stop-color="#FAF4E7"/><stop offset="100%" stop-color="#F2E9D6"/></linearGradient>',
            '<radialGradient id="sunWashFine" cx="14%" cy="10%" r="62%"><stop offset="0%" stop-color="#FFF9E6" stop-opacity="0.88"/><stop offset="60%" stop-color="#FFF6DC" stop-opacity="0.22"/><stop offset="100%" stop-color="#FFF6DC" stop-opacity="0"/></radialGradient>',
            '<linearGradient id="skyWash" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#E0F2FE"/><stop offset="100%" stop-color="#BAE6FD"/></linearGradient>',
        ]
        self.elems.append(
            f'<rect x="0" y="0" width="{w}" height="{h}" rx="20" fill="url(#paperBg)" stroke="#D9CEB8" stroke-width="2"/>'
        )
        self.elems.append(
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="19" fill="url(#sunWashFine)"/>'
        )
        self.elems.append(
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="14" fill="none" stroke="#E5DAC3" stroke-width="1.1" stroke-dasharray="6 4"/>'
        )
        if title:
            self.text(
                w / 2, 38, title, size=20, weight="800", fill="#155E75", anchor="middle"
            )
        if subtitle:
            self.text(
                w / 2,
                62,
                subtitle,
                size=12.5,
                weight="500",
                fill=MUTED,
                anchor="middle",
            )

    def raw(self, svg: str) -> None:
        self.elems.append(svg)

    def card(
        self, x: float, y: float, w: float, h: float, tone: str = "blue", rx: int = 14
    ) -> None:
        bg, bd, _ = TONES[tone]
        self.elems.append(
            f'<rect x="{x + 2.5:.1f}" y="{y + 3.5:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="#6B5A45" opacity="0.09"/>'
        )
        self.elems.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{bg}" stroke="{bd}" stroke-width="1.5"/>'
        )
        self.elems.append(
            f'<path d="M{x + rx:.1f},{y + 1.4:.1f} H{x + w - rx:.1f}" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity="0.78"/>'
        )

    def pill(
        self, cx: float, cy: float, label: str, tone: str = "blue", size: float = 12
    ) -> None:
        bg, bd, fg = TONES[tone]
        est_w = sum(size * (0.98 if ord(ch) > 127 else 0.56) for ch in label) + 22
        ph = size + 12
        self.elems.append(
            f'<rect x="{cx - est_w / 2:.1f}" y="{cy - ph / 2:.1f}" width="{est_w:.1f}" height="{ph:.1f}" '
            f'rx="{ph / 2:.1f}" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>'
        )
        self.text(
            cx,
            cy + size * 0.35,
            label,
            size=size,
            weight="700",
            fill=fg,
            anchor="middle",
        )

    def text(
        self,
        x: float,
        y: float,
        s: str,
        size: float = 12,
        weight: str = "500",
        fill: str = INK,
        anchor: str = "start",
    ) -> None:
        self.elems.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family={FONT!r} font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'
        )
        width_units = sum(1.02 if ord(ch) > 127 else 0.56 for ch in s) * size
        x2 = x + width_units
        if anchor == "middle":
            x1 = x - width_units / 2
            x2 = x + width_units / 2
        elif anchor == "end":
            x1 = x - width_units
            x2 = x
        else:
            x1 = x
        self.text_boxes.append((x1, y - size, x2, y + size * 0.35, s))

    def footer(self, s: str) -> None:
        self.text(
            self.w / 2,
            self.h - 18,
            s,
            size=10.5,
            weight="600",
            fill=MUTED,
            anchor="middle",
        )

    def lint(self) -> list[str]:
        errs = []
        for x1, y1, x2, y2, label in self.text_boxes:
            if x1 < -2 or x2 > self.w + 2 or y1 < -2 or y2 > self.h + 2:
                errs.append(f"text out of bounds: {label!r}")
        return errs

    def to_svg(self) -> str:
        defs = "".join(f"<defs>{d}</defs>" for d in self.defs) if self.defs else ""
        body = "".join(self.elems)
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">{defs}{body}</svg>'


def fig_00_overview() -> LifeCanvas:
    c = LifeCanvas(
        "00-city-life-overview",
        860,
        480,
        "想想的城市运转与生活社会馆全景路线",
        "12 社区建筑 · 36 职业 · 24 免开火食谱 · 30 小为什么",
    )
    rows = [
        (
            "🏙️ 城市建筑馆",
            "12 座城市社区建筑",
            "消防局 · 医院 · 图书馆 · 地铁 · 派出所 · 邮局 · 菜市场 · 公园 · 学校 · 加油站 · 火车站 · 银行",
            "teal",
        ),
        (
            "👨‍🚒 职业人物馆",
            "36 位专职叔叔与阿姨",
            "消防员 · 医生 · 教师 · 司机 · 邮递员 · 售货员 · 清洁工 · 保洁员 · 园丁...",
            "blue",
        ),
        (
            "🥕 周末免开火食谱",
            "24 道 3 步亲子快手餐",
            "沙拉 · 小船 · 火箭 · 列车 · 披萨 · 小米粥...",
            "amber",
        ),
        (
            "🤔 城市小为什么",
            "30 张好奇心问答卡",
            "火灾打 119 · 病人打 120 · 地铁先出后进 · 电池飞机时间...",
            "green",
        ),
    ]
    for idx, (t, cap, desc, tone) in enumerate(rows):
        x = 36 + (idx % 2) * 400
        y = 96 + (idx // 2) * 150
        c.card(x, y, 384, 138, tone=tone)
        c.text(x + 18, y + 36, t, size=16, weight="800", fill=TONES[tone][2])
        c.text(x + 18, y + 62, cap, size=12, weight="600", fill=MUTED)
        c.text(x + 18, y + 92, desc[:24], size=11.5, fill=INK)
        c.text(x + 18, y + 112, desc[24:], size=11.5, fill=INK)
    c.footer("每看一眼社区，每问一句「这个人为什么这么做」，就是最好的公民启蒙")
    return c


def fig_01_emergency_numbers() -> LifeCanvas:
    c = LifeCanvas(
        "01-three-emergency-numbers",
        860,
        480,
        "3 个公共手机号：110 / 119 / 120",
        "遇到火警、坏人、病人，每个电话号码背后都有超级英雄叔叔",
    )
    rows = [
        (
            "🚒 消防局 119",
            "遇到火灾、小动物卡在树上、电线杆倒塌时打！",
            "蓝 + 红",
            "coral",
        ),
        (
            "🚑 医院急救 120",
            "阿姨生病或小动物摔倒时打，医生叔叔会开车赶来！",
            "蓝 + 白",
            "blue",
        ),
        (
            "👮 警察 110",
            "走丢、坏人、奇奇怪怪的人追赶时打，警察会快快出现！",
            "蓝 + 深蓝",
            "purple",
        ),
    ]
    for idx, (num, desc, combo, tone) in enumerate(rows):
        y = 96 + idx * 108
        c.card(36, y, 788, 96, tone=tone)
        c.text(56, y + 34, num, size=19, weight="800", fill=TONES[tone][2])
        c.text(56, y + 68, desc, size=13, fill=INK)
        c.pill(720, y + 34, combo, tone=tone)
    c.card(36, 404, 788, 48, tone="amber")
    c.text(
        430,
        432,
        "跟爸妈练习：我的名字是 · 家庭地址是 · 爸妈电话是 ── 这 3 句能救自己！",
        size=13,
        weight="800",
        fill="#78350F",
        anchor="middle",
    )
    c.footer("每周一次小演练，3 岁就能学会最棒的安全本领")
    return c


def fig_02_city_heroes() -> LifeCanvas:
    c = LifeCanvas(
        "02-city-heroes",
        860,
        480,
        "城市安静的守护者，没有超人穿披风",
        "每个社区都有超级英雄，他们穿着最普通的制服却在做最神圣的工作",
    )
    heroes = [
        ("🚒 消防员", "平均 5 分钟赶到火灾现场", "蓝红色", "coral"),
        ("🚑 医生", "每天为他们 60 个病人听诊", "白 + 橘", "coral"),
        ("👮 警察", "每年寻找 100 万走失儿童回家", "篮 + 深蓝", "blue"),
        ("🚇 高铁司机", "中国高铁总里程世界第一", "蓝 + 蓝白", "blue"),
        ("🚮 环卫工人", "凌晨 4 点让城市闪亮登场", "黄 + 深蓝", "green"),
        ("👨‍🌾 农民", "我们吃米饭都是种出来的", "青绿", "green"),
        ("🚂 邮递员", "每年给 600 亿个神秘礼物", "绿色", "green"),
        ("👷 建筑工人", "起来新家园 3 个星期", "橙黄", "amber"),
    ]
    for idx, (hero, fact, _color, tone) in enumerate(heroes):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 158
        c.card(x, y, 178, 138, tone=tone)
        c.text(
            x + 90,
            y + 36,
            hero,
            size=13,
            weight="800",
            fill=TONES[tone][2],
            anchor="middle",
        )
        c.text(x + 90, y + 68, fact[:10], size=11, fill=INK, anchor="middle")
        c.text(x + 90, y + 90, fact[10:22], size=11, fill=INK, anchor="middle")
    c.footer("让孩子记住：这些可爱的人不仅保护我们，还保护整个社区的快乐")
    return c


def fig_03_transport_map() -> LifeCanvas:
    c = LifeCanvas(
        "03-three-transport",
        860,
        480,
        "3 种把我们带到任何地方的「城市车马」",
        "脚下是走路，坐车是公交，走远路是火车，去远处是高铁，去世界上是飞机",
    )
    rows = [
        (
            "🚶 步行 / 骑车",
            "5 分钟 → 幼儿园 · 小公园 · 楼下菜市场",
            "孩子每天用脚步认识社区",
            "green",
        ),
        (
            "🚇 地铁 / 公交",
            "20 分钟 → 城市任何小街",
            "地铁 5 分钟一班，跨区只需 20 分钟",
            "blue",
        ),
        (
            "🚄 高铁 / 火车",
            "4 小时 → 上海 / 广州 / 深圳",
            "BR 能跑 350 公里/小时，世界第一",
            "amber",
        ),
    ]
    for idx, (kind, reach, fact, tone) in enumerate(rows):
        y = 96 + idx * 108
        c.card(36, y, 788, 96, tone=tone)
        c.text(56, y + 34, kind, size=15, weight="800", fill=TONES[tone][2])
        c.text(56, y + 60, reach, size=12.5, fill=MUTED)
        c.text(56, y + 82, fact, size=12, fill=INK)
    c.card(36, 404, 788, 48, tone="teal")
    c.text(
        430,
        432,
        "今天坐什么去公园？走 / 公交 / 地铁？每种都是一个世界的故事！",
        size=13,
        weight="800",
        fill="#155E75",
        anchor="middle",
    )
    c.footer("从脚到轮，孩子学会了「城市怎么联动世界」的...")
    return c


def fig_04_six_rules_life() -> LifeCanvas:
    c = LifeCanvas(
        "04-life-six-rules",
        860,
        480,
        "孩子该学会的 6 件小本领",
        "3-6 岁通过这些小事，能安全健康地过每一天",
    )
    rules = [
        ("😷 每天刷牙 2 次", "早晚各 2 分钟，保护牙齿不蛀牙", "blue"),
        ("💧 每天喝 8 杯水", "保持身体水分，帮助发育消化", "green"),
        ("🤸 户外 30 分钟", "每天晒太阳让骨骼更壮，眼睛更健康", "amber"),
        ("🧤 睡 10 小时", "3-6 岁每晚需要 10-12 小时，身体和大脑才能长大", "purple"),
        ("🤝 说「谢谢」和「请」", "让身边的人感觉被爱和尊重", "coral"),
        ("🩺 身体不适告诉家长", "不能隐藏发烧或身体不舒服", "blue"),
    ]
    for idx, (rule, reason, tone) in enumerate(rules):
        col = idx % 2
        row = idx // 2
        x = 36 + col * 400
        y = 96 + row * 118
        c.card(x, y, 384, 106, tone=tone)
        c.text(x + 18, y + 32, rule, size=14.5, weight="800", fill=TONES[tone][2])
        c.text(x + 18, y + 66, reason, size=12, fill=INK)
    c.footer("从小养成这 6 件事，孩子就赢得了健康与温柔的成人底牌")
    return c


def fig_05_money_first_lesson() -> LifeCanvas:
    c = LifeCanvas(
        "05-money-play-game",
        860,
        470,
        "三颗透明小罐罐：孩子自己的第一堂金钱课",
        "每周 5 元零花钱，让孩子分成【花】【存】【分享】3 元罐",
    )
    parts = [
        ("🌸 花的小罐", "每周可以自由花 2 元", "蓝色", "blue", "2元"),
        ("🌟 存的小罐", "梦想买玩具时，每周存 2 元", "绿色", "green", "2元"),
        ("🤝 分享的小罐", "每月用 1 元帮助想帮的人", "紫色", "purple", "1元"),
    ]
    for idx, (label, rule, color, tone, amt) in enumerate(parts):
        x = 36 + idx * 274
        c.card(x, 96, 248, 246, tone=tone)
        c.text(
            x + 124,
            130,
            label,
            size=15,
            weight="800",
            fill=TONES[tone][2],
            anchor="middle",
        )
        c.pill(x + 124, 172, amt, tone=tone)
        c.text(x + 124, 214, rule[:14], size=11.5, fill=INK, anchor="middle")
        c.text(x + 124, 236, rule[14:], size=11.5, fill=INK, anchor="middle")
    c.card(36, 372, 788, 62, tone="teal")
    c.text(
        430,
        410,
        "1 年后看到孩子的 3 个罐罐，这是父母 1 年送给孩子最好的生活启蒙！",
        size=14,
        weight="800",
        fill="#155E75",
        anchor="middle",
    )
    c.footer("不告诉孩子存钱高远，但陪伴她每周把 1 元还给需要的人，这是孩子最柔软的心")
    return c


def fig_06_city_walk_route() -> LifeCanvas:
    c = LifeCanvas(
        "06-city-walk-route",
        860,
        500,
        "3 岁孩子的「社区环游 90 分钟」",
        "周末 90 分钟，跟着这条路逛社区，就是送给孩子最棒的研学",
    )
    stops = [
        (
            "🚶 第 1 站：幼儿园（10 分钟）",
            "门口红旗 · 上学路",
            "认识家与幼儿园",
            "teal",
        ),
        (
            "🚶 第 2 站：菜市场（20 分钟）",
            "胡萝卜、豆腐、鸡蛋",
            "看蔬菜怎么到门口",
            "green",
        ),
        (
            "🚶 第 3 站：小公园（30 分钟）",
            "滑梯、秋千、草坪",
            "游泳、晒太阳、喂鸽子",
            "green",
        ),
        ("🚶 第 4 站：图书馆（25 分钟）", "绘本馆、故事时间", "选一本孩子喜欢", "blue"),
        ("🚶 第 5 站：回家（10 分钟）", "洗澡·睡觉·吃饭", "安全回家", "purple"),
    ]
    for idx, (stop, tag, focus, tone) in enumerate(stops):
        y = 96 + idx * 82
        c.card(36, y, 788, 74, tone=tone)
        c.text(56, y + 30, stop, size=13.5, weight="800", fill=TONES[tone][2])
        c.text(56, y + 54, tag, size=11.5, fill=MUTED)
        c.pill(700, y + 36, focus, tone=tone)
    c.footer("路线不重复、景色一路变化，让孩子从小成为「小而习的社区地理学家」")
    return c


def fig_07_rainbow_plate() -> LifeCanvas:
    c = LifeCanvas(
        "07-rainbow-plate",
        860,
        480,
        "彩虹餐盘：每天都有 5 种颜色的食物",
        "每周一盘彩虹餐，不挑剔的孩子自然健康",
    )
    colors = [
        ("🔴 红", "西红柿、苹果、红椒", "帮助心脏和眼睛", "coral"),
        ("🟠 橙", "胡萝卜、南瓜、橙子", "帮助皮肤和表情", "amber"),
        ("🟡 黄", "玉米、香蕉、黄椒", "帮助神经和脑力", "amber"),
        ("🥬 绿", "青菜、青椒、黄瓜", "帮助消化和免疫力", "green"),
        ("🔵 蓝紫", "紫甘蓝、蓝莓、紫葡萄", "帮助眼睛和骨骼", "purple"),
    ]
    for idx, (c_label, food, benefit, tone) in enumerate(colors):
        col = idx % 5
        x = 36 + col * 152
        c.card(x, 96, 138, 226, tone=tone)
        c.text(
            x + 69,
            132,
            c_label,
            size=13,
            weight="800",
            fill=TONES[tone][2],
            anchor="middle",
        )
        c.text(x + 69, 170, food[:10], size=11, fill=INK, anchor="middle")
        c.text(x + 69, 190, food[10:], size=11, fill=INK, anchor="middle")
        c.text(x + 69, 236, benefit, size=10, fill=MUTED, anchor="middle")
    c.card(36, 376, 788, 62, tone="teal")
    c.text(
        430,
        414,
        "每天让孩子亲自选「今天吃什么颜色的菜」，他会更喜欢吃！",
        size=13.5,
        weight="800",
        fill="#155E75",
        anchor="middle",
    )
    c.footer("把「每天的彩虹」变成游戏，妈妈就再也不用每天怀疑孩子是不是不喜欢吃")
    return c


def fig_08_night_walk() -> LifeCanvas:
    c = LifeCanvas(
        "08-city-night-walk",
        860,
        470,
        "夜晚 / 暴风雨这些小世界如何保护孩子",
        "天黑、下雨、打雷，孩子学会「家门口的保护伞」是从小要知道的求生课",
    )
    rules = [
        ("🌧️ 下雨天", "穿黄色醒目雨衣，不摸金属栏杆，不走大树下", "blue"),
        ("🌩️ 打雷闪电", "不去阳台，不拔插头，安静说话", "amber"),
        ("🌙 天黑回家", "在没有家人的路上不独走，在楼下等待家长", "purple"),
        ("🔌 用电安全", "不碰插座、灯口、湿漉漉的电线，请大人帮助", "coral"),
    ]
    for idx, (situation, rule, tone) in enumerate(rules):
        col = idx % 2
        row = idx // 2
        x = 36 + col * 400
        y = 96 + row * 142
        c.card(x, y, 384, 126, tone=tone)
        c.text(x + 18, y + 32, situation, size=14.5, weight="800", fill=TONES[tone][2])
        c.text(x + 18, y + 66, rule[:26], size=11.5, fill=INK)
        c.text(x + 18, y + 92, rule[26:], size=11.5, fill=INK)
    c.footer("练习 1 周后，孩子遇到突发天气就能自己说清楚「我现在安全」")
    return c


def fig_09_family_recipes_cal() -> LifeCanvas:
    c = LifeCanvas(
        "09-recipe-calendar",
        860,
        470,
        "3 岁孩子也能和爸爸一起做的 24 张月历食谱",
        "每周末 1 张新卡，一年后孩子就有了自己的第一圈食育记",
    )
    months = [
        ("🌸 春季（3-5 月）", "青豆水饺 · 沙拉 · 苹果蛋黄派", "green"),
        ("☀️ 夏季（6-8 月）", "冰淇淋 · 小推车 · 蓝莓派", "amber"),
        ("🍂 秋季（9-11 月）", "南瓜粥 · 泡芙 · 苹果河", "coral"),
        ("❄️ 冬季（12-2 月）", "馄饨 · 拿铁 · 咖喱鸡排", "blue"),
    ]
    for idx, (season, cards, tone) in enumerate(months):
        col = idx % 2
        row = idx // 2
        x = 36 + col * 400
        y = 96 + row * 138
        c.card(x, y, 384, 122, tone=tone)
        c.text(x + 18, y + 32, season, size=14.5, weight="800", fill=TONES[tone][2])
        c.text(x + 18, y + 66, cards[:24], size=11.5, fill=INK)
        c.text(x + 18, y + 92, cards[24:], size=11.5, fill=INK)
    c.card(36, 376, 788, 62, tone="teal")
    c.text(
        430,
        414,
        "全年 24 张食谱卡，孩子参与做菜，用手用心吃出自己心里的彩虹！",
        size=13.5,
        weight="800",
        fill="#155E75",
        anchor="middle",
    )
    c.footer("不只学会做菜，更学会和母亲一起为爱")
    return c


BUILDERS = [
    ("00-city-life-overview.svg", fig_00_overview),
    ("01-three-emergency-numbers.svg", fig_01_emergency_numbers),
    ("02-city-heroes.svg", fig_02_city_heroes),
    ("03-three-transport.svg", fig_03_transport_map),
    ("04-life-six-rules.svg", fig_04_six_rules_life),
    ("05-money-play-game.svg", fig_05_money_first_lesson),
    ("06-city-walk-route.svg", fig_06_city_walk_route),
    ("07-rainbow-plate.svg", fig_07_rainbow_plate),
    ("08-city-night-walk.svg", fig_08_night_walk),
    ("09-recipe-calendar.svg", fig_09_family_recipes_cal),
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    all_errs: list[str] = []
    stale: list[str] = []
    for fname, fn in BUILDERS:
        canvas = fn()
        all_errs.extend(canvas.lint())
        svg = canvas.to_svg()
        dest = SVG_DIR / fname
        if args.check:
            if not dest.exists() or dest.read_text(encoding="utf-8") != svg:
                stale.append(fname)
        else:
            dest.write_text(svg, encoding="utf-8")
    from build_card_art import build_all_cards

    stale.extend(build_all_cards(check=args.check))
    if all_errs:
        for e in all_errs:
            print("SVG LINT FAIL:", e, file=sys.stderr)
        return 1
    if stale:
        print("SVG STALE:", ", ".join(stale), file=sys.stderr)
        return 1
    print(
        f"OK: {len(BUILDERS)} city-life storybook SVGs + 60 card SVGs verified with 0 lint issues."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
