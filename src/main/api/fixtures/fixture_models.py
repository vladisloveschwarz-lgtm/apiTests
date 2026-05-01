from pydantic import BaseModel
from src.main.api.models.create_user_request import CreateUserRequest, CreateCreditUserRequest


class UserAccountData(BaseModel):
    user_request: CreateUserRequest
    account_id: int
    account_balance: float

class FundedUserTwoAccountsData(BaseModel):
    user_request: CreateUserRequest
    first_account_id: int
    first_account_balance: float
    second_account_id: int
    second_account_balance: float

class FundedTwoUsersTwoAccountsData(BaseModel):
    first_user_request: CreateUserRequest
    second_user_request: CreateUserRequest
    first_account_id: int
    first_account_balance: float
    second_account_id: int
    second_account_balance: float

class CreditUserAccountData(BaseModel):
    user_request: CreateCreditUserRequest
    account_id: int
    account_balance: float

class CreditUserTwoAccountsData(BaseModel):
    user_request: CreateCreditUserRequest
    first_account_id: int
    first_account_balance: float
    second_account_id: int
    second_account_balance: float

class CreditData(BaseModel):
    user_request: CreateCreditUserRequest
    account_id: int
    credit_id: int
    credit_amount: float





