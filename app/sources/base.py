from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from app.models import Item


class BaseSource(ABC):
    def __init__(self, name: str, config: dict):
        self.name = name
        self.config = config

    @abstractmethod
    def fetch(self) -> List[Item]:
        raise NotImplementedError
