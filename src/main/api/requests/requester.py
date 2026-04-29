from abc import ABC, abstractmethod
from typing import Dict, Callable
from src.main.api.models.base_model import BaseModel

class Requester(ABC):
    def __init__(self, request_spec: Dict[str, str], response_spec: Callable):
        self.headers = request_spec['headers']
        self.base_url = request_spec['base_url']
        self.response_spec = response_spec

    # @abstractmethod                           # Задизейблил абстракицю, т.к в реквестере AccountTransactionsRequester будто бы не корректно вызывать метод post, когда там get по факту.
    # def post(self, model: BaseModel):...

