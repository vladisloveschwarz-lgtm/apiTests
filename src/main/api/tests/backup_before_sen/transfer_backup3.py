import pytest
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.requests.create_account_requester import CreateAccountRequester
from src.main.api.requests.create_user_requester import CreateUserRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.requests.transfer_requester import TransferRequester
from src.main.api.requests.account_deposit_requester import AccountDepositRequester
from src.main.api.requests.account_transactions_requester import AccountTransactionsRequester


@pytest.mark.api
class TestTransfer:
    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johna98711', 2000, 500),
            ('Johna98172', 2000, 501),
            ('Johna98713', 9000, 5000),
            ('Johna98714', 9000, 9999),
            ('Johna98715', 9000, 10000),
        ]
    )
    def test_transfer_between_own_accounts(self, username, deposit_amount, transfer_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)


        first_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        first_account_id = first_account_response.id

        # Первое пополнение
        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(first_deposit_account_request)

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(second_deposit_account_request)
        expected_balance_after_two_deposits = deposit_amount * 2
        assert second_deposit_response.balance == expected_balance_after_two_deposits

        second_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        second_account_id = second_account_response.id


        while expected_balance_after_two_deposits >= transfer_amount:
            transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
            transfer_response = TransferRequester(
                request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
                response_spec=ResponseSpecs().request_ok(),
            ).post(transfer_request)
            expected_balance_after_transfer = expected_balance_after_two_deposits - transfer_amount
            assert transfer_response.fromAccountIdBalance == expected_balance_after_transfer
            expected_balance_after_two_deposits = expected_balance_after_transfer


    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johna1161', 9000, 499),
            ('Johna7111', 9000, 10001),
        ]
    )
    def test_transfer_invalid_amount(self, username, deposit_amount, transfer_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        first_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        first_account_id = first_account_response.id

        # Первое пополнение
        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(first_deposit_account_request)

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(second_deposit_account_request)

        expected_balance_after_two_deposits = deposit_amount * 2
        assert second_deposit_response.balance == expected_balance_after_two_deposits

        second_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        second_account_id = second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id,amount=transfer_amount)
        TransferRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_bad(),
        ).post(transfer_request)

    @pytest.mark.parametrize(
        'first_username, second_username, deposit_amount, transfer_amount',
        [
            ('Johs291x1r', 'Johs92x11r', 9000, 5000),
            ('Johs219x1r','Johsr219x1', 9000, 4000),
        ]
    )
    def test_transfer_to_another_user_account(self, first_username, second_username, deposit_amount, transfer_amount):
        create_first_user_request = CreateUserRequest(username=first_username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_first_user_request)

        create_second_user_request = CreateUserRequest(username=second_username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_second_user_request)

        create_first_user_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=first_username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        first_user_account_id = create_first_user_account_response.id

        first_user_account_deposit_request = AccountDepositRequest(accountId=first_user_account_id, amount=deposit_amount)
        first_deposit_response = AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=first_username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(first_user_account_deposit_request)
        expected_first_user_balance_after_deposit = deposit_amount
        assert first_deposit_response.balance == expected_first_user_balance_after_deposit

        create_second_user_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=second_username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        second_user_account_id = create_second_user_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_user_account_id, toAccountId=second_user_account_id, amount=transfer_amount)
        transfer_response = TransferRequester(
            request_spec=RequestSpecs().auth_headers(username=first_username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(transfer_request)
        expected_first_user_balance_after_transfer = expected_first_user_balance_after_deposit - transfer_amount
        assert transfer_response.fromAccountIdBalance == expected_first_user_balance_after_transfer

        second_user_account_data_response = AccountTransactionsRequester(
            request_spec=RequestSpecs().auth_headers(username=second_username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).get(second_user_account_id)
        assert second_user_account_data_response.balance == transfer_amount


    @pytest.mark.parametrize(
        'username, deposit_amount, transfer_amount',
        [
            ('Johnh1t1', 1000, 1001),
            ('Johnhh21t', 2000, 2001),
            ('Johnhhht31', 9000, 9001),
        ]
    )
    def test_insufficient_balance(self, username, deposit_amount, transfer_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        first_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        first_account_id = first_account_response.id

        first_account_deposit_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        first_account_deposit_response = AccountDepositRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(first_account_deposit_request)
        expected_balance_after_deposit = deposit_amount
        assert first_account_deposit_response.balance == expected_balance_after_deposit

        second_account_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created(),
        ).post()
        second_account_id = second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
        TransferRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_unprocessable_content(),
        ).post(transfer_request)


