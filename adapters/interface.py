"""数据源适配器抽象基类。

用户通过继承 DataSourceAdapter 实现自定义数据源接入。
参考 adapters/demo_adapter.py 了解完整示例。
"""

from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class DataSourceAdapter(ABC):
    """数据源适配器。

    子类必须实现 fetch() 和 transform()。
    save() 和 run() 提供默认实现，通常不需要覆写。

    用法:
        adapter = YourAdapter(db_path="data/news.db")
        adapter.run(page_size=100, continuous=True, interval=900)
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.consecutive_errors = 0

    # ------------------------------------------------------------------
    # 子类必须实现
    # ------------------------------------------------------------------

    @abstractmethod
    def fetch(self, page_size: int) -> list[dict] | None:
        """抓取原始数据。

        Returns:
            原始数据列表，失败时返回 None（触发 run() 中的退避逻辑）。
        """
        ...

    @abstractmethod
    def transform(self, raw_item: dict) -> dict | None:
        """将单条原始数据转换为数据库兼容格式。

        返回的 dict 至少应包含:
            doc_id, title, content, publish_time, source_name,
            source_type, credibility_tier, category

        Returns:
            格式化的数据，返回 None 表示跳过该条。
        """
        ...

    # ------------------------------------------------------------------
    # 默认实现（通常不需要覆写）
    # ------------------------------------------------------------------

    def save(self, articles: list[dict]) -> int:
        """保存到数据库。"""
        from collectors.database import Database

        return Database(self.db_path).insert_articles_batch(articles)

    # ------------------------------------------------------------------
    # 主循环
    # ------------------------------------------------------------------

    def run(
        self,
        page_size: int = 100,
        continuous: bool = False,
        interval: int = 900,
    ) -> None:
        """运行抓取-处理-保存循环。"""
        logger.info("Adapter started: %s", type(self).__name__)

        while True:
            items = self.fetch(page_size)

            if items is not None:
                self.consecutive_errors = 0
                if items:
                    articles = [
                        t for item in items if (t := self.transform(item))
                    ]
                    if articles:
                        saved = self.save(articles)
                        logger.info(
                            "Saved %d/%d articles", saved, len(articles)
                        )
            else:
                self.consecutive_errors += 1
                logger.error(
                    "Fetch failed (consecutive: %d)", self.consecutive_errors
                )

            if not continuous:
                break

            backoff = 0
            if self.consecutive_errors > 0:
                backoff = interval * (
                    2 ** (min(self.consecutive_errors - 1, 5))
                )

            time.sleep(interval + backoff)

        logger.info("Adapter finished: %s", type(self).__name__)
