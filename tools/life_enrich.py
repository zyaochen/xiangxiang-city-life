# Depth enrichment (gold + template) for city-life v2.0.
#
# 4 类条目（building / occupation / recipe / quiz）共用一套 enrich schema：
#   habitat / era_background / poem_or_song / hands_on / safety_tip
#   magnifier_3 / parent_qa / lookalikes / sister_link
#
# 金牌 5 条：fire-station / library / subway
#   / firefighter(消防员) / nodle-recipes（番茄鸡蛋面）

from __future__ import annotations

from life_enrich_gold import gold_enrichment

GOLD = gold_enrichment()

POEM_BY_CATEGORY = {
    "安全守护": (
        "「安得广厦千万间，大庇天下寒士俱欢颜」",
        "杜甫《茅屋为秋风所破歌》 · 唐诗",
    ),
    "城市建筑馆": ("「欲穷千里目，更上一层楼」", "王之涣《登鹳雀楼》 · 唐诗"),
    "职业人物馆": ("「三百六十行，行行出状元」", "中国谚语"),
    "食育启蒙": ("「谁知盘中餐，粒粒皆辛苦」", "李绅《悯农》 · 唐诗"),
    "财商启蒙": (
        "「一粥一饭，当思来之不易；半丝半缕，恒念物力维艰」",
        "朱柏庐《治家格言》 · 明末",
    ),
    "城市小为什么": (
        "「读书破万卷，下笔如有神」",
        "杜甫《奉赠韦左丞丈二十二韵》 · 唐诗",
    ),
}


def template_enrichment(item: dict, kind: str) -> dict:
    """kind in {building, occupation, recipe}。quiz 走另一路。"""
    iid = item["id"]
    if iid in GOLD:
        return GOLD[iid]

    cat = item.get("category", "")
    poem_text, poem_source = POEM_BY_CATEGORY.get(
        cat, ("「工欲善其事，必先利其器」", "论语")
    )

    name = item.get("name", "")

    if kind == "building":
        habitat = (
            f"「{name}」是孩子认识身边城市最重要的「{cat}场景」。"
            f"它就在咱们小区附近，门外总是有爸爸妈妈带着孩子进出，"
            f"每天都有人在里面为城市里的小家庭默默付出。"
        )
        era_background = (
            f"「{name}」是现代城市文明的产物。在中国，"
            f"这样的建筑从 20 世纪开始逐渐普及到每个社区，"
            f"承载了一代又一代孩子的童年记忆。"
        )
        hands_on = (
            f"和爸爸妈妈一起用硬纸板做一栋迷你「{name}」"
            f"：三层小楼、手绘窗户、屋顶留一个旗帜旗杆，"
            f"最后让孩子从书包里拿出 1 张自己画的「今日感谢卡」"
            f"送到相应地点（保安室 / 图书馆 / 管理处）。"
        )
        safety_tip = (
            f"出门去「{name}」必须由爸爸妈妈陪同，"
            f"不独自乱跑、不拉扯陌生人、遇到紧急情况找工作人员。"
        )
        magnifier_3 = [
            f"建筑外墙的「{cat}」标识最容易认出",
            "门口常能看到工作人员微笑迎接小朋友",
            "内部空间分区清晰，每个岗位都各有职责",
        ]
        parent_qa = {
            "q": f"遇到「{name}」里有哪些工作人员？",
            "options": ["警察和消防员", "老师、医生、保安等亲切的职业人", "只有厨师"],
            "answer": 1,
            "explain": f"答对啦！在「{name}」里，总有几位亲切的工作人员在等着我们。",
        }
    elif kind == "occupation":
        habitat = (
            f"「{name}」（{item['emoji']}）是城市里最常见的{cat}，"
            f"他/她每天都在「{item['building_id']}」里默默工作，"
            f"从早到晚都在为社区里的孩子和家庭付出心血。"
        )
        era_background = (
            f"「{name}」是延续百年的光荣职业。"
            f"在中国，这份职业从新中国成立起就一直是「为人民服务」的重要一环。"
        )
        hands_on = (
            f"做一个「迷你{item['emoji']}勋章」"
            f"：用彩色卡纸剪出 {item['emoji']} 表情，"
            f"背面贴上孩子亲手写的「谢谢您，{name}」。"
        )
        safety_tip = (
            f"在路上看到「{name}」请主动打招呼「您好，谢谢」，"
            f"在爸爸妈妈陪同下即可与陌生的工作人员温柔交流。"
        )
        magnifier_3 = [
            f"着装与徽章：「{name}」的标准制服（颜色 / 帽子 / 胸徽）",
            f"工具袋或工作台上一定有 ta 最常用的「{item['emoji']}」标志工具",
            "工作时段从清晨到夜晚，常常在孩子睡着后仍在岗",
        ]
        parent_qa = {
            "q": f"「{name}」的工作最重要的一项是什么？",
            "options": [
                "赚钱发财",
                "保护与服务社区里的每个孩子与家庭",
                "配色图案",
            ],
            "answer": 1,
            "explain": f"答对啦！{name}最重要的工作就是保护与服务社区里的每个人。",
        }
    else:  # recipe
        habitat = (
            f"《{name}》是适合孩子动手做的一道{cat}。"
            f"不需要开火、食材常见，孩子可以跟父母一起洗切拌，"
            f"体会亲手做饭的成就感。"
        )
        era_background = f"《{name}》是当代家常菜，承载着「妈妈的味道」与「孩子第一次做饭」的成长仪式。"
        hands_on = (
            "按食材名称让孩子先洗 / 撕 / 掰，再由大人切小块；最后孩子自己摆盘，"
            "并对家人介绍「这道菜由我做！」"
        )
        safety_tip = (
            "孩子只参与洗、撕、搅、摆盘，不碰刀不开火。"
            "所有热水壶、热锅由成人处理，做完要洗手洗脸才能上桌。"
        )
        magnifier_3 = [
            "食材清单：颜色丰富（红 / 绿 / 黄 / 白 / 紫）",
            "孩子动手步骤：洗 → 撕 → 摆盘",
            "上桌仪式：孩子向每位家人介绍自己做的菜",
        ]
        parent_qa = {
            "q": f"做《{name}》时，3-6 岁孩子可以独立完成哪一步？",
            "options": ["开火煮 5 分钟", "切菜与火候掌控", "洗、撕、摆盘"],
            "answer": 2,
            "explain": "答对啦！3-6 岁孩子只参与洗 / 撕 / 摆盘的零火工序，刀与火由成人完成。",
        }

    sister_link = (
        "🏙️ [去《城市生活社会馆》看今天的菜](https://zyaochen.github.io/xiangxiang-city-life/) ｜ "
        "🏮 [去《中国文化馆》看节日](https://zyaochen.github.io/xiangxiang-culture-time/)"
    )

    return {
        "habitat": habitat,
        "era_background": era_background,
        "poem_or_song": f"{poem_text}—— {poem_source}",
        "hands_on": hands_on,
        "safety_tip": safety_tip,
        "magnifier_3": magnifier_3,
        "parent_qa": parent_qa,
        "lookalikes": [],
        "sister_link": sister_link,
    }
