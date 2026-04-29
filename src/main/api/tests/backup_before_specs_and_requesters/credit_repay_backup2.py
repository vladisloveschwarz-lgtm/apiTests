import pytest
import requests

from src.main.api.models.create_acccount_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.credit_request_response import CreditRequestResponse
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_repay_response import CreditRepayResponse


class TestCreditRepay():
    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnyd1', 5000, 5000),
            ('Johnydd1', 8000, 8000),
            ('Johnyddd1', 15000, 15000),
        ]
    )
    def test_valid_credit_repay(self, username, credit_amount, repay_amount):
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
        credit_id = credit_request_response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json=credit_repay_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 200
        credit_repay_response = CreditRepayResponse(**response.json())
        assert credit_repay_response.amountDeposited == repay_amount
        assert credit_repay_response.creditId == credit_id


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johny1f2', 5000, 5000),
            ('Johnyf12f', 8000, 8000),
            ('Johny1ff2f', 15000, 15000),
        ]
    )
    def test_credit_request_after_credit_repay(self, username, credit_amount, repay_amount):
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
        credit_id = credit_request_response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json=credit_repay_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 200
        credit_repay_response = CreditRepayResponse(**response.json())
        assert credit_repay_response.amountDeposited == repay_amount
        assert credit_repay_response.creditId == credit_id

        repeat_credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json=repeat_credit_request_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 201


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnyg1', 5000, 2500),
            ('Johny1gg', 8000, 4000),
            ('Johnyg1gg', 15000, 7500),
        ]
    )
    def test_partial_credit_repay(self, username, credit_amount, repay_amount):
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
        credit_id = credit_request_response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json=credit_repay_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 422

    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johny1qr', 5000, 5000),
            ('Johny1rqr', 8000, 8000),
            ('Johnyr1rqr', 15000, 15000),
        ]
    )
    def test_twice_credit_repay(self, username, credit_amount, repay_amount):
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
        credit_id = credit_request_response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json=credit_repay_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 200
        credit_repay_response = CreditRepayResponse(**response.json())
        assert credit_repay_response.amountDeposited == repay_amount
        assert credit_repay_response.creditId== credit_id

        second_credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json=second_credit_repay_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 422












