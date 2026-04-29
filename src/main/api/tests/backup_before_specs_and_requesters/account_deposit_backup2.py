import pytest
import requests

from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_deposit_response import AccountDepositResponse
from src.main.api.models.create_acccount_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest

                        # Меня перед каждым прогоном имена в параметризации, иначе 409.
@pytest.mark.api
class TestAccountDeposit:
    @pytest.mark.parametrize(
        'username, amount',
        [
            ('John124', 1000),
            ('John1241', 9000),
        ]
    )
    def test_account_deposit_valid(self, username, amount):
        login_user_request = LoginUserRequest(username="admin", password="123456")
        login_admin_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=login_user_request.model_dump(),
            headers={
                "Content-Type": "application/json",
                'accept': 'application/json'
            }
        )
        assert login_admin_response.status_code == 200
        token = login_admin_response.json()['token']

        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json=create_user_request.model_dump(),
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_user_response.status_code == 200

        login_user_request = LoginUserRequest(username=username, password="Pas!sw0rd")
        login_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json= login_user_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_user_response.status_code == 200
        token = login_user_response.json()['token']


        response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert response.status_code == 201
        create_account_response = CreateAccountResponse(**response.json())
        assert create_account_response.balance == 0
        accountId = create_account_response.id
        account_balance = create_account_response.balance


        account_deposit_request = AccountDepositRequest(accountId=accountId, amount=amount)
        deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert deposit_response.status_code == 200
        account_deposit_response = AccountDepositResponse(**deposit_response.json())
        assert account_deposit_response.balance == account_balance + amount


    @pytest.mark.parametrize(
        'username, amount',
        [
            ('John152', 999),
            ('John153', 9001),
        ]
    )
    def test_account_deposit_invalid(self, username, amount):
        login_user_request = LoginUserRequest(username="admin", password="123456")
        login_admin_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=login_user_request.model_dump(),
            headers={
                "Content-Type": "application/json",
                'accept': 'application/json'
            }
        )
        assert login_admin_response.status_code == 200
        token = login_admin_response.json()['token']

        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json=create_user_request.model_dump(),
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {token}'
            }
        )

        assert create_user_response.status_code == 200

        login_user_request = LoginUserRequest(username=username, password="Pas!sw0rd")
        login_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=login_user_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_user_response.status_code == 200
        token = login_user_response.json()['token']


        response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert response.status_code == 201
        create_account_response = CreateAccountResponse(**response.json())
        assert create_account_response.balance == 0
        accountId = create_account_response.id


        account_deposit_request = AccountDepositRequest(accountId=accountId, amount=amount)
        account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert account_deposit_response.status_code == 400


