from __future__ import annotations

from typing import Iterable, List, Tuple

from app.models import Item

BLOCK_WORDS = [
    "新客",
    "首单",
    "会员专享",
    "试用",
    "补差价",
    "优惠券",
    "运费券",
    "券包",
]


def is_strict_under1(item: Item) -> Tuple[bool, str]:
    title = item.title or ""

    for word in BLOCK_WORDS:
        if word in title:
            return False, f"标题命中过滤词: {word}"

    if item.final_price >= 1:
        return False, "实付 >= 1 元"
    if item.shipping_fee != 0:
        return False, "非免邮"
    if item.is_new_user_only:
        return False, "新客专享"
    if item.is_membership_only:
        return False, "会员专享"
    if item.is_region_locked:
        return False, "地区限制"
    if item.stock_status != "in_stock":
        return False, "无库存"
    return True, "ok"


def filter_items(items: Iterable[Item]) -> Tuple[List[Item], List[Tuple[Item, str]]]:
    passed: List[Item] = []
    rejected: List[Tuple[Item, str]] = []
    for item in items:
        ok, reason = is_strict_under1(item)
        if ok:
            passed.append(item)
        else:
            rejected.append((item, reason))
    return passed, rejected
