import pytest
from typing import Callable
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.create_user_request import CreateCreditUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.fixtures.fixture_models import UserAccountData, CreditData, CreditUserAccountData, CreditUserTwoAccountsData, FundedUserTwoAccountsData, FundedTwoUsersTwoAccountsData
from src.main.api.models.credit_request_request import CreditRequestRequest


@pytest.fixture
def create_user_request(api_manager: ApiManager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def second_create_user_request(api_manager: ApiManager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def create_credit_user_request(api_manager: ApiManager):
    user_request = RandomModelGenerator.generate(CreateCreditUserRequest)
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def user_account_data(api_manager: ApiManager, create_user_request: CreateUserRequest) -> UserAccountData:
    account_response = api_manager.user_steps.create_account(create_user_request)
    return UserAccountData(
        user_request=create_user_request,
        account_id=account_response.id,
        account_balance=account_response.balance,
    )

@pytest.fixture
def funded_user_two_accounts_data(api_manager: ApiManager, create_user_request: CreateUserRequest) -> FundedUserTwoAccountsData:
    first_account_response = api_manager.user_steps.create_account(create_user_request)
    second_account_response = api_manager.user_steps.create_account(create_user_request)

    deposit_amounts = [9000, 1000]
    first_account_balance = first_account_response.balance
    for deposit_amount in deposit_amounts:
        deposit_request = AccountDepositRequest(accountId=first_account_response.id, amount=deposit_amount)
        deposit_response = api_manager.user_steps.account_deposit(create_user_request, deposit_request)
        first_account_balance = deposit_response.balance

    return FundedUserTwoAccountsData(
        user_request=create_user_request,
        first_account_id=first_account_response.id,
        first_account_balance=first_account_balance,
        second_account_id=second_account_response.id,
        second_account_balance=second_account_response.balance,
    )

@pytest.fixture
def limited_funded_user_two_accounts_data(api_manager: ApiManager, create_user_request: CreateUserRequest) -> FundedUserTwoAccountsData:
    first_account_response = api_manager.user_steps.create_account(create_user_request)
    second_account_response = api_manager.user_steps.create_account(create_user_request)

    deposit_request = AccountDepositRequest(accountId=first_account_response.id, amount=9000)
    deposit_response = api_manager.user_steps.account_deposit(create_user_request, deposit_request)

    return FundedUserTwoAccountsData(
        user_request=create_user_request,
        first_account_id=first_account_response.id,
        first_account_balance=deposit_response.balance,
        second_account_id=second_account_response.id,
        second_account_balance=second_account_response.balance,
    )

@pytest.fixture
def funded_two_users_two_accounts_data(api_manager: ApiManager, create_user_request: CreateUserRequest, second_create_user_request: CreateUserRequest) -> FundedTwoUsersTwoAccountsData:
    first_account_response = api_manager.user_steps.create_account(create_user_request)
    second_account_response = api_manager.user_steps.create_account(second_create_user_request)

    deposit_amounts = [9000, 1000]
    first_account_balance = first_account_response.balance
    for deposit_amount in deposit_amounts:
        deposit_request = AccountDepositRequest(accountId=first_account_response.id, amount=deposit_amount)
        deposit_response = api_manager.user_steps.account_deposit(create_user_request, deposit_request)
        first_account_balance = deposit_response.balance

    return FundedTwoUsersTwoAccountsData(
        first_user_request=create_user_request,
        second_user_request=second_create_user_request,
        first_account_id=first_account_response.id,
        first_account_balance=first_account_balance,
        second_account_id=second_account_response.id,
        second_account_balance=second_account_response.balance,
    )

@pytest.fixture
def credit_user_account_data(api_manager: ApiManager, create_credit_user_request: CreateCreditUserRequest) -> CreditUserAccountData:
    account_response = api_manager.user_steps.create_account(create_credit_user_request)
    return CreditUserAccountData(
        user_request=create_credit_user_request,
        account_id=account_response.id,
        account_balance=account_response.balance,
    )

@pytest.fixture
def credit_user_two_accounts_data(api_manager: ApiManager, create_credit_user_request: CreateCreditUserRequest) -> CreditUserTwoAccountsData:
    first_account_response = api_manager.user_steps.create_account(create_credit_user_request)
    second_account_response = api_manager.user_steps.create_account(create_credit_user_request)
    return CreditUserTwoAccountsData(
        user_request=create_credit_user_request,
        first_account_id=first_account_response.id,
        first_account_balance=first_account_response.balance,
        second_account_id=second_account_response.id,
        second_account_balance=second_account_response.balance,
    )

@pytest.fixture
def credit_data_factory(api_manager: ApiManager, create_credit_user_request: CreateCreditUserRequest) -> Callable[[float], CreditData]:
    def _create_credit_data(credit_amount: float) -> CreditData:
        account_response = api_manager.user_steps.create_account(create_credit_user_request)
        credit_request = CreditRequestRequest(accountId=account_response.id, amount=credit_amount, termMonths=12)
        credit_response = api_manager.user_steps.credit_request(create_credit_user_request, credit_request)
        return CreditData(
            user_request=create_credit_user_request,
            account_id=account_response.id,
            credit_id=credit_response.creditId,
            credit_amount=credit_amount,
        )

    return _create_credit_data
