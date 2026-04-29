from datetime import datetime
from typing import List
from src.main.api.models.base_model import BaseModel

class Transactions(BaseModel):
    transactionId: int
    type: str
    amount: float
    fromAccountId: int
    toAccountId: int
    createdAt: datetime

class AccountTransactionsResponse(BaseModel):
    id: int
    number: str
    balance: float
    transactions: List[Transactions]