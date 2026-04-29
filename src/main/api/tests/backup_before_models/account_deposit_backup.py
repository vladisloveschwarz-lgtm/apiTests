import pytest
import requests


                        # Меня перед каждым прогоном имена в параметризации, иначе 409.
@pytest.mark.api
class TestAccountDeposit:
    @pytest.mark.parametrize(
        'username, amount',
        [
            ('John11', 1000),
            ('John12', 9000),
        ]
    )
    def test_account_deposit_valid(self, username, amount):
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
        token = login_admin_response.json()['token']

        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": username,
                "password": "Pas!sw0rd",
                "role": "ROLE_USER"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {token}'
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
        token = login_user_response.json()['token']

        create_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_account_response.status_code == 201
        assert create_account_response.json().get('balance') == 0
        accountId = create_account_response.json()['id']


        account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": accountId,
                "amount": amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert account_deposit_response.status_code == 200

    @pytest.mark.parametrize(
        'username, amount',
        [
            ('John15', 999),
            ('John16', 9001),
        ]
    )
    def test_account_deposit_invalid(self, username, amount):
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
        token = login_admin_response.json()['token']

        create_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": username,
                "password": "Pas!sw0rd",
                "role": "ROLE_USER"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {token}'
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
        token = login_user_response.json()['token']

        create_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_account_response.status_code == 201
        assert create_account_response.json().get('balance') == 0
        accountId = create_account_response.json()['id']

        account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": accountId,
                "amount": amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert account_deposit_response.status_code == 400


