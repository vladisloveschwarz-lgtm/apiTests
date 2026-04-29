import pytest
import requests

from src.main.api.models.create_acccount_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.credit_request_response import CreditRequestResponse
from src.main.api.models.login_user_request import LoginUserRequest

@pytest.mark.api
class TestCreditRequest:
    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johnss1', 5000),
            ('Johnrr1', 8000),
            ('Johnrrr1', 15000),
        ]
    )
    def test_credit_request_valid_amount(self, username, credit_amount):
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

        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_CREDIT_SECRET")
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
        credit_secret_user_token = login_user_response.json()['token']


        response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert response.status_code == 201
        create_account_response = CreateAccountResponse(**response.json())
        credit_secret_user_account_id = create_account_response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json=credit_request_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 201
        credit_request_response = CreditRequestResponse(**response.json())
        assert credit_request_response.balance == credit_amount
        assert credit_request_response.account_id == credit_secret_user_account_id


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johny11', 4999),
            ('Johnyy11', 15001),
        ]
    )
    def test_credit_request_invalid_credit_amount(self, username, credit_amount):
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

        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_CREDIT_SECRET")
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
        credit_secret_user_token = login_user_response.json()['token']

        response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert response.status_code == 201
        create_account_response = CreateAccountResponse(**response.json())
        credit_secret_user_account_id = create_account_response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json=credit_request_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert credit_request_response.status_code == 400


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johnu11', 5000),
            ('Johnuu11', 15000),
        ]
    )
    def test_credit_request_invalid_role(self, username, credit_amount):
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
        user_token = login_user_response.json()['token']

        response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {user_token}'
            }
        )
        assert response.status_code == 201
        create_account_response = CreateAccountResponse(**response.json())
        credit_secret_user_account_id = create_account_response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json=credit_request_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert credit_request_response.status_code == 403


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johnyx321', 5000),
            ('Johnyx121', 8000),
            ('Johnyx324', 5000),
        ]
    )
    def test_one_credit_account_only(self, username, credit_amount):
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

        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_CREDIT_SECRET")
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
        credit_secret_user_token = login_user_response.json()['token']

        response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert response.status_code == 201
        create_first_account_response = CreateAccountResponse(**response.json())
        first_credit_secret_user_account_id = create_first_account_response.id

        response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert response.status_code == 201
        create_second_account_response = CreateAccountResponse(**response.json())
        second_credit_secret_user_account_id = create_second_account_response.id

        first_credit_request_request = CreditRequestRequest(accountId=first_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json=first_credit_request_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 201
        credit_request_response = CreditRequestResponse(**response.json())
        assert credit_request_response.balance == credit_amount
        assert credit_request_response.account_id == first_credit_secret_user_account_id


        second_credit_request_request = CreditRequestRequest(accountId=second_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json=second_credit_request_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 404    # Рассинхрон с документацией? Должно быть 403








