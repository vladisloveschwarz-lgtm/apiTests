import pytest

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
    def test_account_deposit_valid(self, amount, api_manager, create_user_request):
        account_response = api_manager.user_steps.create_account(create_user_request)

        assert account_response.balance == 0
        account_id = account_response.id
        account_balance = account_response.balance


        account_deposit_request = AccountDepositRequest(accountId=account_id, amount=amount)
        deposit_response = api_manager.user_steps.account_deposit(create_user_request, account_deposit_request)

        assert deposit_response.balance == account_balance + amount


    @pytest.mark.parametrize(
        'amount',
        [
            999,
            9001,
        ]
    )
    def test_account_deposit_invalid(self, amount, api_manager, create_user_request):
        account_response = api_manager.user_steps.create_account(create_user_request)

        assert account_response.balance == 0
        account_id = account_response.id

        account_deposit_request = AccountDepositRequest(accountId=account_id, amount=amount)
        api_manager.user_steps.account_deposit(create_user_request, account_deposit_request, ResponseSpecs().request_bad())



