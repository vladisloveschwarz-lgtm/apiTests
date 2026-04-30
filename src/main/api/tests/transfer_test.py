import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.create_user_request import CreateUserRequest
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
    def test_transfer_between_own_accounts(self, deposit_amount: int, transfer_amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        first_account_response = api_manager.user_steps.create_account(create_user_request)
        first_account_id = first_account_response.id

        # Первое пополнение
        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        api_manager.user_steps.account_deposit(create_user_request, first_deposit_account_request)

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = api_manager.user_steps.account_deposit(create_user_request, second_deposit_account_request)
        expected_first_account_balance = deposit_amount * 2

        assert second_deposit_response.balance == expected_first_account_balance

        second_account_response = api_manager.user_steps.create_account(create_user_request)
        second_account_id = second_account_response.id
        expected_second_account_balance = second_account_response.balance

        while expected_first_account_balance >= transfer_amount:           # while использую для тестирования требования "Переводы не ограничены по количеству, ограничены только по деньгам"
            transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
            transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
            expected_first_account_balance = expected_first_account_balance - transfer_amount
            expected_second_account_balance = expected_second_account_balance + transfer_amount

            assert transfer_response.fromAccountIdBalance == expected_first_account_balance

            db_session.expire_all()
            first_account_from_db = Account.get_account_by_id(db_session, first_account_id)
            second_account_from_db = Account.get_account_by_id(db_session, second_account_id)

            assert first_account_from_db.balance == expected_first_account_balance
            assert second_account_from_db.balance == expected_second_account_balance

    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (9000, 499),
            (9000, 10001),
        ]
    )
    def test_transfer_invalid_amount(self, deposit_amount: int, transfer_amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        first_account_response = api_manager.user_steps.create_account(create_user_request)

        first_account_id = first_account_response.id

        # Первое пополнение
        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        api_manager.user_steps.account_deposit(create_user_request, first_deposit_account_request)

        # Второе пополнение, чтобы сумма была больше или равна 10000
        second_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        second_deposit_response = api_manager.user_steps.account_deposit(create_user_request, second_deposit_account_request)
        expected_first_account_balance = deposit_amount * 2

        assert second_deposit_response.balance == expected_first_account_balance

        second_account_response = api_manager.user_steps.create_account(create_user_request)
        second_account_id = second_account_response.id
        expected_second_account_balance = second_account_response.balance

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id,amount=transfer_amount)
        api_manager.user_steps.transfer(create_user_request, transfer_request, ResponseSpecs().request_bad())

        first_account_from_db = Account.get_account_by_id(db_session, first_account_id)
        second_account_from_db = Account.get_account_by_id(db_session, second_account_id)

        assert first_account_from_db.balance == expected_first_account_balance
        assert second_account_from_db.balance == expected_second_account_balance



    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (9000, 5000),
            (9000, 4000),
        ]
    )
    def test_transfer_to_another_user_account(self, deposit_amount: int, transfer_amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest, second_create_user_request: CreateUserRequest):         # Сделал вторую фикстуру для тестов, где нужно будет два пользователя, чтобы не возвращаться к ручному созданию.
        create_first_user_account_response = api_manager.user_steps.create_account(create_user_request)

        first_user_account_id = create_first_user_account_response.id

        first_user_account_deposit_request = AccountDepositRequest(accountId=first_user_account_id, amount=deposit_amount)
        first_deposit_response = api_manager.user_steps.account_deposit(create_user_request, first_user_account_deposit_request)
        first_user_balance = deposit_amount

        assert first_deposit_response.balance == first_user_balance

        create_second_user_account_response = api_manager.user_steps.create_account(second_create_user_request)
        second_user_account_id = create_second_user_account_response.id


        transfer_request = AccountTransferRequest(fromAccountId=first_user_account_id, toAccountId=second_user_account_id, amount=transfer_amount)
        transfer_response = api_manager.user_steps.transfer(create_user_request, transfer_request)
        expected_first_user_balance_after_transfer = first_user_balance - transfer_amount

        assert transfer_response.fromAccountIdBalance == expected_first_user_balance_after_transfer

        second_user_account_data_response = api_manager.user_steps.account_transactions(second_create_user_request, second_user_account_id)
        assert second_user_account_data_response.balance == transfer_amount

        first_account_from_db = Account.get_account_by_id(db_session, first_user_account_id)
        second_account_from_db = Account.get_account_by_id(db_session, second_user_account_id)
        assert first_account_from_db.balance == first_user_balance - transfer_amount
        assert second_account_from_db.balance == transfer_amount

        transaction_from_db = Transaction.get_transaction_by_accounts_and_amount(db_session, first_user_account_id, second_user_account_id, transfer_amount)
        assert transaction_from_db is not None
        assert transaction_from_db.id == second_user_account_data_response.transactions[0].transactionId
        assert transaction_from_db.from_account_id == first_user_account_id
        assert transaction_from_db.to_account_id == second_user_account_id
        assert transaction_from_db.amount == transfer_amount

    @pytest.mark.parametrize(
        'deposit_amount, transfer_amount',
        [
            (1000, 1001),
            (2000, 2001),
            (9000, 9001),
        ]
    )
    def test_insufficient_balance(self, deposit_amount: int, transfer_amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        first_account_response = api_manager.user_steps.create_account(create_user_request)

        first_account_id = first_account_response.id

        first_deposit_account_request = AccountDepositRequest(accountId=first_account_id, amount=deposit_amount)
        api_manager.user_steps.account_deposit(create_user_request, first_deposit_account_request)

        second_account_response = api_manager.user_steps.create_account(create_user_request)
        second_account_id = second_account_response.id

        transfer_request = AccountTransferRequest(fromAccountId=first_account_id, toAccountId=second_account_id, amount=transfer_amount)
        api_manager.user_steps.transfer(create_user_request, transfer_request, ResponseSpecs().request_unprocessable_content())

        first_account_from_db = Account.get_account_by_id(db_session, first_account_id)
        second_account_from_db = Account.get_account_by_id(db_session, second_account_id)
        assert first_account_from_db.balance == deposit_amount
        assert second_account_from_db.balance == 0





