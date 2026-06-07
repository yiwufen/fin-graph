"""Demo 数据源适配器。

返回虚构的示例金融新闻，用于框架功能演示。
参照本文件实现你自己的 DataSourceAdapter。
"""

from __future__ import annotations

import hashlib

from adapters.interface import DataSourceAdapter

# 虚构示例数据，仅供框架演示
DEMO_NEWS = [
    {
        "title": "宁德时代发布固态电池量产计划",
        "content": "宁德时代宣布将于2026年Q4启动固态电池量产，"
        "能量密度突破500Wh/kg，首条产线落地福建宁德。"
        "公司预计2027年产能将达到10GWh。",
        "time": "2026-06-07 09:30:00",
    },
    {
        "title": "比亚迪在墨西哥建厂计划获当地政府批准",
        "content": "墨西哥新莱昂州政府批准了比亚迪的建厂申请，"
        "工厂预计投资6亿美元，年产能15万辆新能源汽车，"
        "主要面向北美市场。",
        "time": "2026-06-07 08:15:00",
    },
    {
        "title": "中国央行宣布降准50个基点",
        "content": "中国人民银行决定自2026年6月15日起下调金融机构"
        "存款准备金率0.5个百分点，预计释放长期资金约1.2万亿元，"
        "旨在支持实体经济发展。",
        "time": "2026-06-06 16:00:00",
    },
    {
        "title": "特斯拉FSD在中国获准进行道路测试",
        "content": "特斯拉全自动驾驶系统（FSD）已获得中国有关部门批准"
        "在上海特定区域进行公开道路测试。分析师认为这是FSD"
        "进入中国市场的重要一步。",
        "time": "2026-06-06 14:20:00",
    },
    {
        "title": "华为与江淮汽车签署智能电动合作协议",
        "content": "华为与江淮汽车签署战略合作协议，双方将在智能座舱、"
        "自动驾驶和电驱系统方面展开深度合作。首款合作车型预计"
        "2027年上市。",
        "time": "2026-06-06 11:00:00",
    },
    {
        "title": "苹果公司暂停自研MicroLED屏幕项目",
        "content": "据知情人士透露，苹果公司已暂停内部MicroLED显示屏"
        "的研发项目，转而与三星显示和LG显示加强合作。该项目"
        "此前已持续投入超过8年。",
        "time": "2026-06-05 10:45:00",
    },
    {
        "title": "中美经贸对话在华盛顿举行",
        "content": "中美两国高级官员在华盛顿举行新一轮经贸对话，"
        "双方就关税减免、技术出口管制和农产品贸易等议题"
        "进行了讨论。会后发表联合声明表示将保持沟通。",
        "time": "2026-06-05 07:00:00",
    },
    {
        "title": "港交所批准首家SPAC公司上市",
        "content": "香港交易所批准了首家特殊目的收购公司（SPAC）上市申请，"
        "该公司由某知名投资机构发起，拟募集资金10亿港元，"
        "聚焦新能源和科技领域。",
        "time": "2026-06-04 17:30:00",
    },
    {
        "title": "英伟达发布新一代AI训练芯片B300",
        "content": "英伟达发布Blackwell B300 GPU，训练性能较B200提升40%，"
        "功耗仅增加15%。首批芯片将于2026年Q3交付，"
        "主要客户包括微软、谷歌和Meta。",
        "time": "2026-06-04 09:00:00",
    },
    {
        "title": "中国外汇储备连续三个月增长",
        "content": "国家外汇管理局数据显示，截至5月末中国外汇储备规模为"
        "3.28万亿美元，较4月末上升260亿美元，连续第三个月增长。"
        "分析师指出美元走弱是主要推动因素。",
        "time": "2026-06-03 15:00:00",
    },
]


class DemoAdapter(DataSourceAdapter):
    """示例数据源适配器，返回虚构金融新闻。

    用于框架演示和开发调试。生成的数据量为 DEMO_NEWS 的
    轮询循环，不会无限增长。

    将本文件作为模板，实现你自己的数据源适配器:
    1. 继承 DataSourceAdapter
    2. 实现 fetch() — 从数据源获取原始数据
    3. 实现 transform() — 转为 RawDocument 兼容格式
    4. 在 .env 中设置 FETCH_ADAPTER=your_module:YourAdapter
    """

    def __init__(self, db_path: str = "data/news.db"):
        super().__init__(db_path)
        self._round = 0

    def fetch(self, page_size: int) -> list[dict]:
        """返回虚构示例数据，每轮轮询不同的子集。"""
        self._round += 1
        start = ((self._round - 1) * 3) % len(DEMO_NEWS)
        items = DEMO_NEWS[start : start + 3]
        return items

    def transform(self, raw_item: dict) -> dict | None:
        """将示例数据转换为数据库兼容格式。"""
        title = raw_item.get("title", "")
        content = raw_item.get("content", "")
        show_time = raw_item.get("time", "")

        if not title or not show_time:
            return None

        content_hash = hashlib.md5(
            (title + content).encode()
        ).hexdigest()[:16]
        doc_id = f"demo_{content_hash}"

        return {
            "doc_id": doc_id,
            "title": title,
            "content": content,
            "publish_time": show_time,
            "source_name": "Demo示例数据",
            "source_type": "news",
            "credibility_tier": 3,
            "category": "示例",
            "raw_tags": ["demo", "示例"],
        }
