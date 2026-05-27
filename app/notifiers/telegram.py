from __future__ import annotations

import httpx

from app.models import Item


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str, timeout: int = 15, dry_run: bool = True):
        self.bot_token = bot_token
        self.chat_id = chat_id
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
            print("[DRY-RUN][TELEGRAM]\n" + content + "\n")
            return

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": content,
            "disable_web_page_preview": True,
        }

        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            if not data.get("ok"):
                raise RuntimeError(f"Telegram push failed: {data}")
