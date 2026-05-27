from __future__ import annotations

import httpx

from app.models import Item


class WeComNotifier:
    def __init__(self, webhook: str, timeout: int = 15, dry_run: bool = True):
        self.webhook = webhook
        self.timeout = timeout
        self.dry_run = dry_run

    def format_text(self, item: Item) -> str:
        tags = "/".join(item.tags) if item.tags else "无"
        return (
            f"【<1元免邮】\n"
            f"平台：{item.platform}\n"
            f"商品：{item.title}\n"
            f"实付：¥{item.final_price:.2f}\n"
            f"邮费：¥{item.shipping_fee:.2f}\n"
            f"店铺：{item.store_name}\n"
            f"标签：{tags}\n"
            f"链接：{item.url}"
        )

    def send_item(self, item: Item):
        content = self.format_text(item)
        if self.dry_run:
            print("[DRY-RUN][WECOM]\n" + content + "\n")
            return

        payload = {
            "msgtype": "text",
            "text": {
                "content": content,
            },
        }

        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(self.webhook, json=payload)
            resp.raise_for_status()
            data = resp.json()
            if data.get("errcode") != 0:
                raise RuntimeError(f"WeCom push failed: {data}")
