from __future__ import annotations

import json
from pathlib import Path
from typing import List

from app.models import Item
from app.sources.base import BaseSource


class MockSource(BaseSource):
    def fetch(self) -> List[Item]:
        path = Path(self.config["path"])
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [Item(**row) for row in raw]
