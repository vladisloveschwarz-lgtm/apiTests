import pytest
import requests

class TestCreditRepay():
    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnyd', 5000, 5000),
            ('Johnydd', 8000, 8000),
            ('Johnyddd', 15000, 15000),
        ]
    )
    def test_valid_credit_repay(self, username, credit_amount, repay_amount):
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
        creditId = credit_request_response.json()['creditId']

        credit_repay_response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json={
                "creditId": creditId,
                "accountId": credit_secret_user_accountId,
                "amount": repay_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert credit_repay_response.status_code == 200
        assert credit_repay_response.json()['amountDeposited'] == repay_amount
        assert credit_repay_response.json()['creditId'] == creditId


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnyf', 5000, 5000),
            ('Johnyff', 8000, 8000),
            ('Johnyfff', 15000, 15000),
        ]
    )
    def test_credit_request_after_credit_repay(self, username, credit_amount, repay_amount):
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
        creditId = credit_request_response.json()['creditId']

        credit_repay_response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json={
                "creditId": creditId,
                "accountId": credit_secret_user_accountId,
                "amount": repay_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert credit_repay_response.status_code == 200
        assert credit_repay_response.json()['amountDeposited'] == repay_amount
        assert credit_repay_response.json()['creditId'] == creditId

        repeat_credit_request_response = requests.post(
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
        assert repeat_credit_request_response.status_code == 201


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnyg', 5000, 2500),
            ('Johnygg', 8000, 4000),
            ('Johnyggg', 15000, 7500),
        ]
    )
    def test_partial_credit_repay(self, username, credit_amount, repay_amount):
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
        creditId = credit_request_response.json()['creditId']

        first_credit_repay_response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json={
                "creditId": creditId,
                "accountId": credit_secret_user_accountId,
                "amount": repay_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_credit_repay_response.status_code == 422

        second_credit_repay_response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json={
                "creditId": creditId,
                "accountId": credit_secret_user_accountId,
                "amount": repay_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert second_credit_repay_response.status_code == 422


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnyr', 5000, 5000),
            ('Johnyrr', 8000, 8000),
            ('Johnyrrr', 15000, 15000),
        ]
    )
    def test_twice_credit_repay(self, username, credit_amount, repay_amount):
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
        creditId = credit_request_response.json()['creditId']

        credit_repay_response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json={
                "creditId": creditId,
                "accountId": credit_secret_user_accountId,
                "amount": repay_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert credit_repay_response.status_code == 200
        assert credit_repay_response.json()['amountDeposited'] == repay_amount
        assert credit_repay_response.json()['creditId'] == creditId

        second_credit_repay_response = requests.post(
            url="http://localhost:4111/api/credit/repay",
            json={
                "creditId": creditId,
                "accountId": credit_secret_user_accountId,
                "amount": repay_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {credit_secret_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert second_credit_repay_response.status_code == 422












