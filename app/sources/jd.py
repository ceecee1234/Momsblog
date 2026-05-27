from __future__ import annotations

from typing import List

import httpx

from app.models import Item
from app.sources.base import BaseSource


class JDSource(BaseSource):
    """
    京东适配器骨架。

    推荐真实接入方式：
    1. 先找稳定的列表页/活动页/API 返回
    2. 在这里实现请求与解析
    3. 输出统一 Item 结构

    注意：MVP 阶段不要先做复杂登录态和购物车价。
    """

    def fetch(self) -> List[Item]:
        entry_url = self.config.get("entry_url")
        if not entry_url:
            return []

        # TODO: 替换为真实京东接口/页面抓取逻辑
        with httpx.Client(timeout=15) as client:
            _ = client.get(entry_url)

        # TODO: 解析响应并转 Item
        return []
