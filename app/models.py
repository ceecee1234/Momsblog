from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class Item:
    platform: str
    item_id: str
    title: str
    url: str
    store_name: str
    list_price: float
    final_price: float
    shipping_fee: float
    currency: str = "CNY"
    stock_status: str = "unknown"
    is_new_user_only: bool = False
    is_membership_only: bool = False
    is_region_locked: bool = False
    tags: List[str] = field(default_factory=list)

    @property
    def dedupe_key(self) -> str:
        return f"{self.platform}:{self.item_id}"
