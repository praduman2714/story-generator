from abc import ABC, abstractmethod
from typing import List, Dict

class BaseFetcher(ABC):
    @abstractmethod
    def fetch(self, topic: str, limit: int) -> List[Dict]:
        """Return a list of unified-schema dicts."""
        raise NotImplementedError
