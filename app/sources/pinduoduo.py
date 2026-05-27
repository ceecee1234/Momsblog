from __future__ import annotations

from typing import List

import httpx

from app.models import Item
from app.sources.base import BaseSource


class PinduoduoSource(BaseSource):
    def fetch(self) -> List[Item]:
        entry_url = self.config.get("entry_url")
        if not entry_url:
            return []

        # TODO: 替换为真实拼多多接口或页面抓取逻辑
        with httpx.Client(timeout=15) as client:
            _ = client.get(entry_url)

        # TODO: 解析为统一 Item
        return []
