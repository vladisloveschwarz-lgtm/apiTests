import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
class TestAccountDeposit:
    @pytest.mark.parametrize(
        'amount',
        [
            1000,
            9000,
        ]
    )
    def test_account_deposit_valid(self, amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        account_response = api_manager.user_steps.create_account(create_user_request)

        assert account_response.balance == 0
        account_id = account_response.id
        account_balance = account_response.balance


        account_deposit_request = AccountDepositRequest(accountId=account_id, amount=amount)
        deposit_response = api_manager.user_steps.account_deposit(create_user_request, account_deposit_request)

        assert deposit_response.balance == account_balance + amount

        account_from_db = Account.get_account_by_id(db_session, account_id)
        assert account_from_db.balance == account_balance + amount


    @pytest.mark.parametrize(
        'amount',
        [
            999,
            9001,
        ]
    )
    def test_account_deposit_invalid(self, amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        account_response = api_manager.user_steps.create_account(create_user_request)

        assert account_response.balance == 0
        account_id = account_response.id

        account_deposit_request = AccountDepositRequest(accountId=account_id, amount=amount)
        api_manager.user_steps.account_deposit(create_user_request, account_deposit_request, ResponseSpecs().request_bad())

        account_from_db = Account.get_account_by_id(db_session, account_id)
        assert account_from_db.balance == account_response.balance




