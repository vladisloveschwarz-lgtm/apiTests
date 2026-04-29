import pytest
import requests

@pytest.mark.api
class TestCreditRequest:
    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johnr', 5000),
            ('Johnrr', 8000),
            ('Johnrrr', 15000),
        ]
    )
    def test_credit_request_valid_amount(self, username, credit_amount):
        login_admin_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": "admin",
                "password": "123456"
            },
            headers={
                "Content-Type": "application/json",
                'accept': 'application/json'
            }
        )
        assert login_admin_response.status_code == 200
        admin_token = login_admin_response.json()['token']

        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": username,
                "password": "Pas!sw0rd",
                "role": "ROLE_CREDIT_SECRET"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_user_response.status_code == 200

        login_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": username,
                "password": "Pas!sw0rd"
            },
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_user_response.status_code == 200
        credit_secret_user_token = login_user_response.json()['token']

        create_account_response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert create_account_response.status_code == 201
        credit_secret_user_accountId = create_account_response.json()['id']

        credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json={
                "accountId": credit_secret_user_accountId,
                "amount": credit_amount,
                "termMonths": 12
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )

        assert credit_request_response.status_code == 201
        assert credit_request_response.json()['balance'] == credit_amount
        assert credit_request_response.json()['id'] == credit_secret_user_accountId


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johny', 4999),
            ('Johnyy', 15001),
        ]
    )
    def test_credit_request_invalid_credit_amount(self, username, credit_amount):
        login_admin_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": "admin",
                "password": "123456"
            },
            headers={
                "Content-Type": "application/json",
                'accept': 'application/json'
            }
        )
        assert login_admin_response.status_code == 200
        admin_token = login_admin_response.json()['token']

        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": username,
                "password": "Pas!sw0rd",
                "role": "ROLE_CREDIT_SECRET"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_user_response.status_code == 200

        login_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": username,
                "password": "Pas!sw0rd"
            },
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_user_response.status_code == 200
        credit_secret_user_token = login_user_response.json()['token']

        create_account_response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert create_account_response.status_code == 201
        credit_secret_user_accountId = create_account_response.json()['id']

        credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json={
                "accountId": credit_secret_user_accountId,
                "amount": credit_amount,
                "termMonths": 12
            },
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
            ('Johnu', 5000),
            ('Johnuu', 15000),
        ]
    )
    def test_credit_request_invalid_role(self, username, credit_amount):
        login_admin_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": "admin",
                "password": "123456"
            },
            headers={
                "Content-Type": "application/json",
                'accept': 'application/json'
            }
        )
        assert login_admin_response.status_code == 200
        admin_token = login_admin_response.json()['token']

        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": username,
                "password": "Pas!sw0rd",
                "role": "ROLE_USER"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_user_response.status_code == 200

        login_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": username,
                "password": "Pas!sw0rd"
            },
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_user_response.status_code == 200
        user_token = login_user_response.json()['token']

        create_account_response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {user_token}'
            }
        )
        assert create_account_response.status_code == 201
        user_accountId = create_account_response.json()['id']

        credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json={
                "accountId": user_accountId,
                "amount": credit_amount,
                "termMonths": 12
            },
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
            ('Johnyx', 5000),
            ('Johnyxx', 8000),
            ('Johnyxxx', 5000),
        ]
    )
    def test_one_credit_account_only(self, username, credit_amount):
        login_admin_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": "admin",
                "password": "123456"
            },
            headers={
                "Content-Type": "application/json",
                'accept': 'application/json'
            }
        )
        assert login_admin_response.status_code == 200
        admin_token = login_admin_response.json()['token']

        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": username,
                "password": "Pas!sw0rd",
                "role": "ROLE_CREDIT_SECRET"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_user_response.status_code == 200

        login_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": username,
                "password": "Pas!sw0rd"
            },
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_user_response.status_code == 200
        credit_secret_user_token = login_user_response.json()['token']

        create_first_account_response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert create_first_account_response.status_code == 201
        first_credit_secret_user_accountId = create_first_account_response.json()['id']

        create_second_account_response = requests.post(
            url="http://localhost:4111/api/account/create",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}'
            }
        )
        assert create_second_account_response.status_code == 201
        second_credit_secret_user_accountId = create_second_account_response.json()['id']

        credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json={
                "accountId": first_credit_secret_user_accountId,
                "amount": credit_amount,
                "termMonths": 12
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert credit_request_response.status_code == 201
        assert credit_request_response.json()['balance'] == credit_amount
        assert credit_request_response.json()['id'] == first_credit_secret_user_accountId

        second_credit_request_response = requests.post(
            url="http://localhost:4111/api/credit/request",
            json={
                "accountId": second_credit_secret_user_accountId,
                "amount": credit_amount,
                "termMonths": 12
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert second_credit_request_response.status_code == 404    # Рассинхрон с документацией? Должно быть 403








