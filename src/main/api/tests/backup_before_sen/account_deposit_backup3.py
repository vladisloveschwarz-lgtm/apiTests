import pytest
import requests

from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.requests.create_user_requester import CreateUserRequester
from src.main.api.requests.create_account_requester import CreateAccountRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.requests.account_deposit_requester import AccountDepositRequester

                        # Менять перед каждым прогоном имена в параметризации, иначе 409.
@pytest.mark.api
class TestAccountDeposit:
    @pytest.mark.parametrize(
        'username, amount',
        [
            ('John95711', 1000),
            ('John15171', 9000),
        ]
    )
    def test_account_deposit_valid(self, username, amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert response.balance == 0
        account_id = response.id
        account_balance = response.balance


        account_deposit_request = AccountDepositRequest(accountId=account_id, amount=amount)
        response = AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(account_deposit_request)

        assert response.balance == account_balance + amount


    @pytest.mark.parametrize(
        'username, amount',
        [
            ('John5131', 999),
            ('John5141', 9001),
        ]
    )
    def test_account_deposit_invalid(self, username, amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert response.balance == 0
        account_id = response.id

        account_deposit_request = AccountDepositRequest(accountId=account_id, amount=amount)
        AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_bad(),
        ).post(account_deposit_request)



