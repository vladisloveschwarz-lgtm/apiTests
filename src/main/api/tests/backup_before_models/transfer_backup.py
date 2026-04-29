import pytest
import requests

@pytest.mark.api
class TestTransfer:
    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johnb', 2000, 500),
            ('Johnbb', 2000, 501),
            ('Johnbbb', 9000, 5000),
            ('Johnbbbb', 9000, 9999),
            ('Johnbbbbb', 9000, 10000),
        ]
    )
    def test_transfer_between_own_accounts(self, username, deposit_amount, transfer_amount):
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

        create_first_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_first_account_response.status_code == 201
        first_account_id = create_first_account_response.json()['id']

        # Первое пополнение
        first_account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": first_account_id,
                "amount": deposit_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_account_deposit_response.status_code == 200

        # Второе пополнение, чтобы сумма была больше или равна 10000
        first_account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": first_account_id,
                "amount": deposit_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_account_deposit_response.status_code == 200
        expected_balance_after_two_deposits = deposit_amount * 2
        assert first_account_deposit_response.json()['balance'] == expected_balance_after_two_deposits

        create_second_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_second_account_response.status_code == 201
        second_account_id = create_second_account_response.json()['id']


        while expected_balance_after_two_deposits >= transfer_amount:
            transfer_response = requests.post(
                url="http://localhost:4111/api/account/transfer",
                json={
                    "fromAccountId": first_account_id,
                    "toAccountId": second_account_id,
                    "amount": transfer_amount
                },
                headers={
                    'accept': 'application/json',
                    'Authorization': f'Bearer {token}',
                    'Content-Type': 'application/json'
                }
            )
            assert transfer_response.status_code == 200
            expected_balance_after_transfer = expected_balance_after_two_deposits - transfer_amount
            assert transfer_response.json()['fromAccountIdBalance'] == expected_balance_after_transfer

            expected_balance_after_two_deposits = expected_balance_after_transfer


    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johnf', 9000, 499),
            ('Johnff', 9000, 10001),
        ]
    )
    def test_transfer_invalid_amount(self, username, deposit_amount, transfer_amount):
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

        create_first_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_first_account_response.status_code == 201
        first_account_id = create_first_account_response.json()['id']

        # Первое пополнение
        first_account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": first_account_id,
                "amount": deposit_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_account_deposit_response.status_code == 200

        # Второе пополнение, чтобы сумма была больше или равна 10000
        first_account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": first_account_id,
                "amount": deposit_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_account_deposit_response.status_code == 200
        expected_balance_after_two_deposits = deposit_amount * 2
        assert first_account_deposit_response.json()['balance'] == expected_balance_after_two_deposits

        create_second_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_second_account_response.status_code == 201
        second_account_id = create_second_account_response.json()['id']

        transfer_response = requests.post(
            url="http://localhost:4111/api/account/transfer",
            json={
                "fromAccountId": first_account_id,
                "toAccountId": second_account_id,
                "amount": transfer_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert transfer_response.status_code == 400

    @pytest.mark.parametrize(
        'first_username, second_username, deposit_amount, transfer_amount',
        [
            ('John141s', 'John141ss', 9000, 5000),
            ('John423f4d','John423f4dd', 9000, 4000),
        ]
    )
    def test_transfer_to_another_user_account(self, first_username, second_username, deposit_amount, transfer_amount):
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

        create_first_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": first_username,
                "password": "Pas!sw0rd",
                "role": "ROLE_USER"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_first_user_response.status_code == 200

        create_second_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json={
                "username": second_username,
                "password": "Pas!sw0rd",
                "role": "ROLE_USER"
            },
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_second_user_response.status_code == 200

        login_first_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": first_username,
                "password": "Pas!sw0rd"
            },
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_first_user_response.status_code == 200
        first_user_token = login_first_user_response.json()['token']

        create_first_user_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {first_user_token}'
            }
        )
        assert create_first_user_account_response.status_code == 201
        first_user_account_id = create_first_user_account_response.json()['id']

        first_user_account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": first_user_account_id,
                "amount": deposit_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {first_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_user_account_deposit_response.status_code == 200
        expected_first_user_balance_after_deposit = deposit_amount
        assert first_user_account_deposit_response.json()['balance'] == expected_first_user_balance_after_deposit

        login_second_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json={
                "username": second_username,
                "password": "Pas!sw0rd"
            },
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert login_second_user_response.status_code == 200
        second_user_token = login_second_user_response.json()['token']

        create_second_user_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {second_user_token}'
            }
        )
        assert create_second_user_account_response.status_code == 201
        second_user_account_id = create_second_user_account_response.json()['id']

        transfer_response = requests.post(
            url="http://localhost:4111/api/account/transfer",
            json={
                "fromAccountId": first_user_account_id,
                "toAccountId": second_user_account_id,
                "amount": transfer_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {first_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert transfer_response.status_code == 200
        expected_first_user_balance_after_transfer = expected_first_user_balance_after_deposit - transfer_amount
        assert transfer_response.json()['fromAccountIdBalance'] == expected_first_user_balance_after_transfer
        second_user_account_data = requests.get(
            url=f"http://localhost:4111/api/account/transactions/{second_user_account_id}",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {second_user_token}'
            }
        )
        assert second_user_account_data.status_code == 200
        assert second_user_account_data.json()['balance'] == transfer_amount


    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johnh', 1000, 1001),
            ('Johnhh', 2000, 2001),
            ('Johnhhh', 9000, 9001),
        ]
    )
    def test_insufficient_balance(self, username, deposit_amount, transfer_amount):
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

        create_first_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_first_account_response.status_code == 201
        first_account_id = create_first_account_response.json()['id']

        first_account_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json={
                "accountId": first_account_id,
                "amount": deposit_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_account_deposit_response.status_code == 200
        expected_balance_after_deposit = deposit_amount
        assert first_account_deposit_response.json()['balance'] == expected_balance_after_deposit

        create_second_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert create_second_account_response.status_code == 201
        second_account_id = create_second_account_response.json()['id']

        transfer_response = requests.post(
            url="http://localhost:4111/api/account/transfer",
            json={
                "fromAccountId": first_account_id,
                "toAccountId": second_account_id,
                "amount": transfer_amount
            },
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert transfer_response.status_code == 422











