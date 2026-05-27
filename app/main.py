from __future__ import annotations

import argparse
from typing import Dict, List

import yaml

from app.config import settings
from app.filtering import filter_items
from app.models import Item
from app.notifiers.telegram import TelegramNotifier
from app.notifiers.wecom import WeComNotifier
from app.sources.jd import JDSource
from app.sources.mock_source import MockSource
from app.sources.pinduoduo import PinduoduoSource
from app.sources.taobao import TaobaoSource
from app.store import Store

SOURCE_MAP = {
    "mock": MockSource,
    "jd": JDSource,
    "taobao": TaobaoSource,
    "pinduoduo": PinduoduoSource,
}


def load_targets(path: str) -> Dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_sources(cfg: Dict):
    for source_cfg in cfg.get("sources", []):
        if not source_cfg.get("enabled", False):
            continue
        source_type = source_cfg.get("type")
        cls = SOURCE_MAP.get(source_type)
        if not cls:
            print(f"[WARN] Unsupported source type: {source_type}")
            continue
        yield cls(source_cfg.get("name", source_type), source_cfg)


def collect_all_items() -> List[Item]:
    cfg = load_targets(settings.targets_file)
    items: List[Item] = []
    for source in build_sources(cfg):
        try:
            source_items = source.fetch()
            print(f"[INFO] source={source.name} fetched={len(source_items)}")
            items.extend(source_items)
        except Exception as e:
            print(f"[ERROR] source={source.name} error={e}")
    return items[: settings.max_items_per_run]


def build_notifiers(dry_run: bool):
    notifiers = []

    if settings.wecom_webhook:
        notifiers.append(
            WeComNotifier(
                webhook=settings.wecom_webhook,
                timeout=settings.request_timeout,
                dry_run=dry_run,
            )
        )

    if settings.telegram_bot_token and settings.telegram_chat_id:
        notifiers.append(
            TelegramNotifier(
                bot_token=settings.telegram_bot_token,
                chat_id=settings.telegram_chat_id,
                timeout=settings.request_timeout,
                dry_run=dry_run,
            )
        )

    return notifiers


def send_with_all_notifiers(item: Item, notifiers) -> bool:
    try:
        for notifier in notifiers:
            notifier.send_item(item)
        return True
    except Exception as e:
        print(f"[ERROR] push failed for {item.dedupe_key}: {e}")
        return False



def run_once(dry_run_override: bool | None = None):
    dry_run = settings.dry_run if dry_run_override is None else dry_run_override
    store = Store(settings.db_path)
    notifiers = build_notifiers(dry_run=dry_run)

    if not notifiers:
        print("[WARN] No notifier configured. Set WECOM_WEBHOOK and/or TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID.")

    items = collect_all_items()
    print(f"[INFO] collected={len(items)}")

    passed, rejected = filter_items(items)
    print(f"[INFO] passed={len(passed)} rejected={len(rejected)}")

    new_items: List[Item] = []
    for item in passed:
        if store.already_sent(item):
            print(f"[SKIP] duplicated {item.dedupe_key}")
            continue
        new_items.append(item)

    print(f"[INFO] new_items={len(new_items)}")

    sent_items: List[Item] = []
    for item in new_items:
        ok = send_with_all_notifiers(item, notifiers)
        if ok:
            sent_items.append(item)

    if not dry_run:
        store.mark_sent_many(sent_items)

    if rejected:
        print("\n[DEBUG] rejected details:")
        for item, reason in rejected:
            print(f"- {item.dedupe_key} | {reason} | {item.title}")

    print(f"[INFO] sent_items={len(sent_items)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Force dry-run")
    args = parser.parse_args()
    run_once(dry_run_override=True if args.dry_run else None)
