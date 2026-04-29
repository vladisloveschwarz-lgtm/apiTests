import pytest
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
class TestTransfer:
    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (2000, 500),
            (2000, 501),
            (9000, 5000),
            (9000, 9999),
            (9000, 10000),
        ]
    )
    def test_transfer_between_own_accounts(self, deposit_amount, transfer_amount, api_manager, create_user_request):
        first_account_response = api_manager.user_steps.create_account(create_user_request)
        first_account_id = first_account_response.id

        # Первое пополнение
        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        api_manager.user_steps.account_deposit(create_user_request, first_deposit_account_request)

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = api_manager.user_steps.account_deposit(create_user_request, second_deposit_account_request)
        expected_balance_after_two_deposits = deposit_amount * 2

        assert second_deposit_response.balance == expected_balance_after_two_deposits

        second_account_response = api_manager.user_steps.create_account(create_user_request)
        second_account_id = second_account_response.id


        while expected_balance_after_two_deposits >= transfer_amount:           # while использую для тестирования требования "Переводы не ограничены по количеству, ограничены только по деньгам"
            transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
            transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
            expected_balance_after_transfer = expected_balance_after_two_deposits - transfer_amount

            assert transfer_response.fromAccountIdBalance == expected_balance_after_transfer


            expected_balance_after_two_deposits = expected_balance_after_transfer


    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (9000, 499),
            (9000, 10001),
        ]
    )
    def test_transfer_invalid_amount(self, deposit_amount, transfer_amount, api_manager, create_user_request):
        first_account_response = api_manager.user_steps.create_account(create_user_request)

        first_account_id = first_account_response.id

        # Первое пополнение
        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        api_manager.user_steps.account_deposit(create_user_request, first_deposit_account_request)

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = api_manager.user_steps.account_deposit(create_user_request, second_deposit_account_request)
        expected_balance_after_two_deposits = deposit_amount * 2

        assert second_deposit_response.balance == expected_balance_after_two_deposits

        second_account_response = api_manager.user_steps.create_account(create_user_request)
        second_account_id = second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id,amount=transfer_amount)
        api_manager.user_steps.transfer(create_user_request, transfer_request, ResponseSpecs().request_bad())

    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (9000, 5000),
            (9000, 4000),
        ]
    )
    def test_transfer_to_another_user_account(self, deposit_amount, transfer_amount, api_manager, create_user_request, second_create_user_request):         # Сделал вторую фикстуру для тестов, где нужно будет два пользователя, чтобы не возвращаться к ручному созданию.
        create_first_user_account_response = api_manager.user_steps.create_account(create_user_request)

        first_user_account_id = create_first_user_account_response.id

        first_user_account_deposit_request = AccountDepositRequest(accountId=first_user_account_id, amount=deposit_amount)
        first_deposit_response = api_manager.user_steps.account_deposit(create_user_request, first_user_account_deposit_request)
        expected_first_user_balance_after_deposit = deposit_amount

        assert first_deposit_response.balance == expected_first_user_balance_after_deposit

        create_second_user_account_response = api_manager.user_steps.create_account(second_create_user_request)
        second_user_account_id = create_second_user_account_response.id


        transfer_request = AccountTransferRequest(fromAccountId=first_user_account_id, toAccountId=second_user_account_id, amount=transfer_amount)
        transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
        expected_first_user_balance_after_transfer = expected_first_user_balance_after_deposit - transfer_amount

        assert transfer_response.fromAccountIdBalance == expected_first_user_balance_after_transfer

        second_user_account_data_response = api_manager.user_steps.account_transactions(second_create_user_request, second_user_account_id)

        assert second_user_account_data_response.balance == transfer_amount


    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (1000, 1001),
            (2000, 2001),
            (9000, 9001),
        ]
    )
    def test_insufficient_balance(self, deposit_amount, transfer_amount, api_manager, create_user_request):
        first_account_response = api_manager.user_steps.create_account(create_user_request)

        first_account_id = first_account_response.id

        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        api_manager.user_steps.account_deposit(create_user_request, first_deposit_account_request)

        second_account_response = api_manager.user_steps.create_account(create_user_request)
        second_account_id = second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
        api_manager.user_steps.transfer(create_user_request, transfer_request, ResponseSpecs().request_unprocessable_content())




