from src.main.api.models.base_model import BaseModel
from pydantic import Field

class CreditRequestResponse(BaseModel):
    account_id: int = Field(alias="id")     ## Для купирования рассинхрона, чтобы в тесте было однородно.
    amount: float
    termMonths: int
    balance: float
    creditId: int