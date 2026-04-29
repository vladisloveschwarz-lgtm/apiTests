import pytest
import requests

from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_deposit_response import AccountDepositResponse
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.account_transfer_response import AccountTransferResponse
from src.main.api.models.create_acccount_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.login_user_response import LoginUserResponse
from src.main.api.models.account_transactions_response import AccountTransactionsResponse

@pytest.mark.api
class TestTransfer:
    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johna11', 2000, 500),
            ('Johna22', 2000, 501),
            ('Johna33', 9000, 5000),
            ('Johna44', 9000, 9999),
            ('Johna55', 9000, 10000),
        ]
    )
    def test_transfer_between_own_accounts(self, username, deposit_amount, transfer_amount):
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


        first_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert first_account_response.status_code == 201
        first_create_account_response = CreateAccountResponse(**first_account_response.json())
        first_account_id =  first_create_account_response.id

        # Первое пополнение
        first_account_deposit_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        first_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=first_account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_deposit_response.status_code == 200

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_account_deposit_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=second_account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert second_deposit_response.status_code == 200
        second_account_deposit_response = AccountDepositResponse(**second_deposit_response.json())
        expected_balance_after_two_deposits = deposit_amount * 2
        assert second_account_deposit_response.balance == expected_balance_after_two_deposits

        second_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert second_account_response.status_code == 201
        create_second_account_response = CreateAccountResponse(**second_account_response.json())
        second_account_id = create_second_account_response.id


        while expected_balance_after_two_deposits >= transfer_amount:
            transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
            transfer_response = requests.post(
                url="http://localhost:4111/api/account/transfer",
                json=transfer_request.model_dump(),
                headers={
                    'accept': 'application/json',
                    'Authorization': f'Bearer {token}',
                    'Content-Type': 'application/json'
                }
            )
            assert transfer_response.status_code == 200
            account_transfer_response = AccountTransferResponse(**transfer_response.json())
            expected_balance_after_transfer = expected_balance_after_two_deposits - transfer_amount
            assert account_transfer_response.fromAccountIdBalance == expected_balance_after_transfer

            expected_balance_after_two_deposits = expected_balance_after_transfer


    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johna61', 9000, 499),
            ('Johna71', 9000, 10001),
        ]
    )
    def test_transfer_invalid_amount(self, username, deposit_amount, transfer_amount):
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

        first_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert first_account_response.status_code == 201
        first_create_account_response = CreateAccountResponse(**first_account_response.json())
        first_account_id = first_create_account_response.id

        # Первое пополнение
        first_account_deposit_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        first_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=first_account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_deposit_response.status_code == 200

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_account_deposit_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=second_account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert second_deposit_response.status_code == 200
        second_account_deposit_response = AccountDepositResponse(**second_deposit_response.json())
        expected_balance_after_two_deposits = deposit_amount * 2
        assert second_account_deposit_response.balance == expected_balance_after_two_deposits

        second_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert second_account_response.status_code == 201
        create_second_account_response = CreateAccountResponse(**second_account_response.json())
        second_account_id = create_second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id,amount=transfer_amount)
        transfer_response = requests.post(
            url="http://localhost:4111/api/account/transfer",
            json=transfer_request.model_dump(),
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
            ('Johs1211', 'Johs2211', 9000, 5000),
            ('Johs3211','Johs4211', 9000, 4000),
        ]
    )
    def test_transfer_to_another_user_account(self, first_username, second_username, deposit_amount, transfer_amount):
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
        admin_token = login_admin_response.json()['token']

        create_first_user_request = CreateUserRequest(username=first_username, password="Pas!sw0rd", role="ROLE_USER")
        create_first_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json=create_first_user_request.model_dump(),
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_first_user_response.status_code == 200

        create_second_user_request = CreateUserRequest(username=second_username, password="Pas!sw0rd", role="ROLE_USER")
        create_second_user_response = requests.post(
            url="http://localhost:4111/api/admin/create",
            json=create_second_user_request.model_dump(),
            headers={
                "Content-Type": "application/json",
                'Authorization': f'Bearer {admin_token}'
            }
        )
        assert create_second_user_response.status_code == 200

        login_first_user_request = LoginUserRequest(username=first_username, password="Pas!sw0rd")
        log_first_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=login_first_user_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert log_first_user_response.status_code == 200
        login_first_user_response = LoginUserResponse(**log_first_user_response.json())
        first_user_token = login_first_user_response.token

        create_f_user_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {first_user_token}'
            }
        )
        assert create_f_user_account_response.status_code == 201
        create_first_user_account_response = CreateAccountResponse(**create_f_user_account_response.json())
        first_user_account_id = create_first_user_account_response.id

        first_user_account_deposit_request = AccountDepositRequest(accountId=first_user_account_id, amount=deposit_amount)
        first_us_acc_deposit_response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=first_user_account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {first_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert first_us_acc_deposit_response.status_code == 200
        first_user_account_deposit_response = AccountDepositResponse(**first_us_acc_deposit_response.json())
        expected_first_user_balance_after_deposit = deposit_amount
        assert first_user_account_deposit_response.balance == expected_first_user_balance_after_deposit

        login_second_user_request = LoginUserRequest(username=second_username, password="Pas!sw0rd")
        log_second_user_response = requests.post(
            url="http://localhost:4111/api/auth/token/login",
            json=login_second_user_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Content-Type': 'application/json'
            }
        )
        assert log_second_user_response.status_code == 200
        login_second_user_response = LoginUserResponse(**log_second_user_response.json())
        second_user_token = login_second_user_response.token

        create_s_user_account_response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {second_user_token}'
            }
        )
        assert create_s_user_account_response.status_code == 201
        create_second_user_account_response = CreateAccountResponse(**create_s_user_account_response.json())
        second_user_account_id = create_second_user_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_user_account_id, toAccountId=second_user_account_id, amount=transfer_amount)
        transfer_resp = requests.post(
            url="http://localhost:4111/api/account/transfer",
            json=transfer_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {first_user_token}',
                'Content-Type': 'application/json'
            }
        )
        assert transfer_resp.status_code == 200
        transfer_response = AccountTransferResponse(**transfer_resp.json())
        expected_first_user_balance_after_transfer = expected_first_user_balance_after_deposit - transfer_amount
        assert transfer_response.fromAccountIdBalance == expected_first_user_balance_after_transfer

        sec_user_account_data = requests.get(
            url=f"http://localhost:4111/api/account/transactions/{second_user_account_id}",
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {second_user_token}'
            }
        )
        assert sec_user_account_data.status_code == 200
        second_user_account_data = AccountTransactionsResponse(**sec_user_account_data.json())
        assert second_user_account_data.balance == transfer_amount


    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johnh1y1', 1000, 1001),
            ('Johnhh2y1', 2000, 2001),
            ('Johnhhhy31', 9000, 9001),
        ]
    )
    def test_insufficient_balance(self, username, deposit_amount, transfer_amount):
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
        create_first_account_response = CreateAccountResponse(**response.json())
        first_account_id = create_first_account_response.id

        first_account_deposit_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        response = requests.post(
            url='http://localhost:4111/api/account/deposit',
            json=first_account_deposit_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert response.status_code == 200
        first_account_deposit_response = AccountDepositResponse(**response.json())
        expected_balance_after_deposit = deposit_amount
        assert first_account_deposit_response.balance == expected_balance_after_deposit

        response = requests.post(
            url='http://localhost:4111/api/account/create',
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}'
            }
        )
        assert response.status_code == 201
        create_second_account_response = CreateAccountResponse(**response.json())
        second_account_id = create_second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
        transfer_response = requests.post(
            url="http://localhost:4111/api/account/transfer",
            json=transfer_request.model_dump(),
            headers={
                'accept': 'application/json',
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        )
        assert transfer_response.status_code == 422











