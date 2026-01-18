from abc import ABC, abstractmethod
from typing import List, Dict


class BaseLLM(ABC):

    @abstractmethod
    async def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        messages format:
        [
          {"role": "system", "content": "..."},
          {"role": "user", "content": "..."}
        ]
        """
        pass
