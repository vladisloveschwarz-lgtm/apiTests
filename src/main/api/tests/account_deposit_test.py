import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.fixtures.fixture_models import UserAccountData
from src.main.api.models.account_deposit_request import AccountDepositRequest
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
    def test_account_deposit_valid(self, amount: int, db_session: Session, api_manager: ApiManager, user_account_data: UserAccountData):
        account_deposit_request = AccountDepositRequest(accountId=user_account_data.account_id, amount=amount)
        deposit_response = api_manager.user_steps.account_deposit(user_account_data.user_request, account_deposit_request)

        assert deposit_response.balance == user_account_data.account_balance + amount

        account_from_db = Account.get_account_by_id(db_session, user_account_data.account_id)
        assert account_from_db.balance == user_account_data.account_balance + amount


    @pytest.mark.parametrize(
        'amount',
        [
            999,
            9001,
        ]
    )
    def test_account_deposit_invalid(self, amount: int, db_session: Session, api_manager: ApiManager, user_account_data: UserAccountData):
        account_deposit_request = AccountDepositRequest(accountId=user_account_data.account_id, amount=amount)
        api_manager.user_steps.account_deposit(user_account_data.user_request, account_deposit_request, ResponseSpecs().request_bad())

        account_from_db = Account.get_account_by_id(db_session, user_account_data.account_id)
        assert account_from_db.balance == user_account_data.account_balance




