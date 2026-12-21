# Gold enrichment (handcrafted) for city-life v2.0.
#
# 5 条金牌：3 建筑（fire-station / library / subway）+ 1 职业（firefighter）+ 1 食谱（tomato-egg-noodle）。

from __future__ import annotations


def gold_enrichment() -> dict:
    return {
        "fire-station": {
            "habitat": "消防局（站）就藏在咱们小区附近。它有一扇红色大卷闸门、一排顶的消防车，还有一座干净整洁的宿舍。这里常住着一群「最帅的叔叔 / 阿姨」——24 小时随时待命的消防员，守护孩子夜晚的安全。",
            "era_background": "中国消防从清朝的「水龙局」演化而来，现代的消防体系由公安消防、森林消防、企业消防三层架构组成。",
            "poem_or_song": "「安得广厦千万间，大庇天下寒士俱欢颜」—— 杜甫《茅屋为秋风所破歌》",
            "hands_on": "做一辆「迷你消防车」：用红色饼干盒做车身，卫生纸筒做云梯，透明胶带做水带，背面贴上孩子写的「谢谢消防员叔叔」。",
            "safety_tip": "消防车出警会鸣笛并打开爆闪灯，此时请与孩子一起马上让行；参观消防局必须由家长陪同、走指定路线，不得上爬消防车或擅入训练区。",
            "magnifier_3": [
                "消防车顶部深色「云梯」可伸展到 30 米高度",
                "车内配有水枪、水带、灭火器、液压剪、医疗救援包",
                "消防员的特殊装备：防火服 + 空气呼吸器 + 防爆头盔",
            ],
            "parent_qa": {
                "q": "家里发生火灾，要立刻拨打的电话号是什么？",
                "options": ["110（报警）", "119（火警）", "120（急救）"],
                "answer": 1,
                "explain": "答对啦！119 是中国大陆的火警电话，消防员会在 5 分钟内赶到处警。",
            },
            "lookalikes": ["police-station", "hospital"],
            "sister_link": "🏥 [去医院认识白衣天使](https://zyaochen.github.io/xiangxiang-city-life/03-city-buildings/) ｜ 🚇 [去地铁站认识城市动脉](https://zyaochen.github.io/xiangxiang-city-life/)",
        },
        "library": {
            "habitat": "图书馆是孩子的「第二个家」。走进馆内，满满的书架像巨人一样排列，有专属的儿童绘本区，地上铺着软软的地毯，窗外飘着桂花香。这里的魔法：借一本书带回家，读完再还回去，免费分享。",
            "era_background": "图书馆自古就有，古代叫「藏书楼」。现代公共图书馆体系起源于 19 世纪，在中国有 3,000 多座公共图书馆，全部免费开放。",
            "poem_or_song": "「读书破万卷，下笔如有神」—— 杜甫《奉赠韦左丞丈二十二韵》",
            "hands_on": "给最爱的书做一个「手工书签」：把彩色卡纸对折，剪出小动物形状，在书签背面写「妈妈，这是我今年读的第 5 本书 ❤️」。",
            "safety_tip": "在图书馆要保持安静（轻声细语）、不跑跳；不能饮食、不能折角撕页；借书按时归还。",
            "magnifier_3": [
                "门口像大钟一样的「图书借阅机」，可以自助借还",
                "儿童绘本区的书都画有彩色图标，让孩子自己就能找到",
                "每本书都有「身份证号」（ISBN/条码），让图书管理员轻松摆放回家",
            ],
            "parent_qa": {
                "q": "在图书馆里应该用什么声音？",
                "options": ["大声喊叫", "轻声说话", "唱歌跳舞"],
                "answer": 1,
                "explain": "答对啦！图书馆是大家一起看书的地方，要用「悄悄话」的声音。",
            },
            "lookalikes": ["school", "park"],
            "sister_link": "🏮 [去《自然大百科》看「枫叶」与秋天](https://zyaochen.github.io/xiangxiang-encyclopedia/) ｜ 🌍 [去《世界地图馆》看牛津大学图书馆](https://zyaochen.github.io/xiangxiang-atlas/)",
        },
        "subway": {
            "habitat": "地铁站藏在地底下，像一个圆圆的「地下王国」。下楼时，孩子会看到玻璃屏蔽门、彩色换乘线、电子显示牌上的「下班晚高峰拥挤度提示」。这是中国大城市最大的动脉，每天运送上亿乘客。",
            "era_background": "中国第一条地铁是 1969 年开通的北京地铁 1 号线。截至 2024 年北京、上海、广州、深圳都进入世界前 10 大地铁网络。",
            "poem_or_song": "「千里江陵一日还」—— 李白《早发白帝城》",
            "hands_on": "做一张「地铁线路图」：用彩色铅笔绘制 3 条颜色的线（红 / 蓝 / 绿），让每条线上有 5 个站点（自家附近几个），并让孩子在换乘站画上「换乘小人」。",
            "safety_tip": "地铁乘梯要「先下后上、靠右站稳」；上车后请抱着孩子或牵手。站台靠黄线站立，车厢内不奔跑。",
            "magnifier_3": [
                "站台屏蔽门会在列车停稳后才打开，确保安全",
                "车厢里常常有「爱心座」，专门给老人、孕妇与孩子",
                "门头上的液晶屏显示下班车还有几分钟到达",
            ],
            "parent_qa": {
                "q": "中国第一条地铁是什么时候开通的？",
                "options": ["1950 年", "1969 年", "1990 年"],
                "answer": 1,
                "explain": "答对啦！中国第一条地铁是 1969 年 10 月 1 日通车的北京地铁 1 号线（天安门至苹果园）。",
            },
            "lookalikes": ["train-station", "gas-station"],
            "sister_link": "🚄 [去北京火车南站看中国高铁](https://zyaochen.github.io/xiangxiang-city-life/) ｜ 🌏 [去《世界地图馆》看伦敦地铁](https://zyaochen.github.io/xiangxiang-atlas/)",
        },
        "firefighter": {
            "habitat": "消防员是孩子心中的「真正英雄」。他们一天工作 24 小时，住在消防局里，随时听候警报。他们既会在大火中拯救被困者，也会去处理车祸、救援溺水、帮助走失孩子。",
            "era_background": "中国消防员属公安消防部队，2018 年后转为应急管理部消防救援局；2021 年出台《中华人民共和国消防救援法》。",
            "poem_or_song": "「舍身成仁、舍生取义」—— 孟子《告子上》",
            "hands_on": "做一张「消防员的金刚雷手」：用硬纸板剪出一只手，反面贴 5 根黄色毛线表示消防员的水柱，孩子按上手印作为纪念。",
            "safety_tip": "带孩子参观消防局时，要明确告诉孩子「消防员在工作时请勿打扰」。在消防员救援场地，请按引导线站立。",
            "magnifier_3": [
                "消防员的防火服由 3 层组成：防水 / 隔热 / 透气",
                "他们每次进入火场都要背上 15 公斤重的空气呼吸器",
                "每年 11 月 9 日是消防宣传日",
            ],
            "parent_qa": {
                "q": "身上的空气呼吸器对消防员有什么用？",
                "options": [
                    "用来吸引注意力",
                    "让他们可以在充满烟雾的空间里持续呼吸 30-45 分钟",
                    "用来追赶火源",
                ],
                "answer": 1,
                "explain": "答对啦！空气呼吸器是消防员最重要的装备，让他们可以在浓烟中安全工作。",
            },
            "lookalikes": ["police-officer", "doctor"],
            "sister_link": "👮 [去警察叔叔身边打招呼](https://zyaochen.github.io/xiangxiang-city-life/03-city-buildings/) ｜ 🏥 [去医院看医生](https://zyaochen.github.io/xiangxiang-city-life/)",
        },
        "rainbow-salad": {
            "habitat": "彩虹沙拉是孩子最喜欢的「5 色美食大拼盘」：红色的西红柿、橙色的胡萝卜、黄色的玉米、绿色的黄瓜、紫色的紫甘蓝，5 种颜色放在一起就是「可以吃的彩虹」。",
            "era_background": "「彩虹餐盘」概念起源于美国营养学家提倡的「5 色计划」（2000s），现已被全球家庭接受为「孩子不挑食的最佳启蒙」。",
            "poem_or_song": "「红橙黄绿紫，五色俱全健脾胃」—— 中国童谣",
            "hands_on": "孩子参与洗、撕生菜、摆盘。先让 ta 把 5 种颜色的食材各取一份放在盘边，再按「红橙黄绿紫」的顺序拼出彩虹弧形。",
            "safety_tip": "孩子不碰刀、不碰热锅；所有切割由成人完成。做完必须用肥皂洗手 30 秒以上。",
            "magnifier_3": [
                "红 = 番茄红素（番茄）；橙 = β-胡萝卜素（胡萝卜）",
                "黄 = 玉米黄素（玉米）；绿 = 叶绿素（黄瓜）",
                "紫 = 花青素（紫甘蓝），能保护眼睛",
            ],
            "parent_qa": {
                "q": "做彩虹沙拉时，3-6 岁孩子能独立完成哪一步？",
                "options": ["切紫甘蓝", "洗、撕、摆盘", "开火烫番茄"],
                "answer": 1,
                "explain": "答对啦！3-6 岁孩子只参与洗 / 撕 / 摆盘的零火工序，刀与火由成人完成。",
            },
            "lookalikes": ["veggie-train", "banana-smile"],
            "sister_link": "🥕 [周末 3 步快手餐其他菜谱](https://zyaochen.github.io/xiangxiang-city-life/09-recipes-fruit-veggies/) ｜ 🏮 [去《中国文化馆》立春吃啥](https://zyaochen.github.io/xiangxiang-culture-time/)",
        },
    }
