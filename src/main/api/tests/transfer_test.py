import pytest
from sqlalchemy.orm import Session

from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.fixtures.fixture_models import FundedUserTwoAccountsData, FundedTwoUsersTwoAccountsData
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
class TestTransfer:
    @pytest.mark.parametrize(
        'transfer_amount',
        [
            500,
            501,
            5000,
            9999,
            10000,
        ]
    )
    def test_transfer_between_own_accounts(self, transfer_amount: int, db_session: Session, api_manager: ApiManager, funded_user_two_accounts_data: FundedUserTwoAccountsData):

        expected_first_account_balance = funded_user_two_accounts_data.first_account_balance
        expected_second_account_balance = funded_user_two_accounts_data.second_account_balance

        while expected_first_account_balance >= transfer_amount:           # while использую для тестирования требования "Переводы не ограничены по количеству, ограничены только по деньгам"
            transfer_request = AccountTransferRequest(fromAccountId=funded_user_two_accounts_data.first_account_id, toAccountId=funded_user_two_accounts_data.second_account_id, amount=transfer_amount)
            transfer_response = api_manager.user_steps.transfer(funded_user_two_accounts_data.user_request, transfer_request)
            expected_first_account_balance = expected_first_account_balance - transfer_amount
            expected_second_account_balance = expected_second_account_balance + transfer_amount

            assert transfer_response.fromAccountIdBalance == expected_first_account_balance

            db_session.expire_all()
            first_account_from_db = Account.get_account_by_id(db_session, funded_user_two_accounts_data.first_account_id)
            second_account_from_db = Account.get_account_by_id(db_session, funded_user_two_accounts_data.second_account_id)

            assert first_account_from_db.balance == expected_first_account_balance
            assert second_account_from_db.balance == expected_second_account_balance

    @pytest.mark.parametrize(
        'transfer_amount',
        [
            499,
            10001,
        ]
    )
    def test_transfer_invalid_amount(self, transfer_amount: int, db_session: Session, api_manager: ApiManager, funded_user_two_accounts_data: FundedUserTwoAccountsData):
        expected_first_account_balance = funded_user_two_accounts_data.first_account_balance
        expected_second_account_balance = funded_user_two_accounts_data.second_account_balance

        transfer_request = AccountTransferRequest(fromAccountId=funded_user_two_accounts_data.first_account_id, toAccountId=funded_user_two_accounts_data.second_account_id,amount=transfer_amount)
        api_manager.user_steps.transfer(funded_user_two_accounts_data.user_request, transfer_request, ResponseSpecs().request_bad())

        first_account_from_db = Account.get_account_by_id(db_session, funded_user_two_accounts_data.first_account_id)
        second_account_from_db = Account.get_account_by_id(db_session, funded_user_two_accounts_data.second_account_id)

        assert first_account_from_db.balance == expected_first_account_balance
        assert second_account_from_db.balance == expected_second_account_balance


    @pytest.mark.parametrize(
        'transfer_amount',
        [
            5000,
            4000,
        ]
    )
    def test_transfer_to_another_user_account(self, transfer_amount: int, db_session: Session, api_manager: ApiManager, funded_two_users_two_accounts_data: FundedTwoUsersTwoAccountsData):         # Сделал вторую фикстуру для тестов, где нужно будет два пользователя, чтобы не возвращаться к ручному созданию.

        transfer_request = AccountTransferRequest(fromAccountId=funded_two_users_two_accounts_data.first_account_id, toAccountId=funded_two_users_two_accounts_data.second_account_id, amount=transfer_amount)
        transfer_response = api_manager.user_steps.transfer(funded_two_users_two_accounts_data.first_user_request, transfer_request)
        expected_first_user_balance_after_transfer = funded_two_users_two_accounts_data.first_account_balance - transfer_amount

        assert transfer_response.fromAccountIdBalance == expected_first_user_balance_after_transfer

        second_user_account_data_response = api_manager.user_steps.account_transactions(funded_two_users_two_accounts_data.second_user_request, funded_two_users_two_accounts_data.second_account_id)
        assert second_user_account_data_response.balance == funded_two_users_two_accounts_data.second_account_balance + transfer_amount

        first_account_from_db = Account.get_account_by_id(db_session, funded_two_users_two_accounts_data.first_account_id)
        second_account_from_db = Account.get_account_by_id(db_session, funded_two_users_two_accounts_data.second_account_id)
        assert first_account_from_db.balance == funded_two_users_two_accounts_data.first_account_balance - transfer_amount
        assert second_account_from_db.balance == funded_two_users_two_accounts_data.second_account_balance + transfer_amount

        transaction_from_db = Transaction.get_transaction_by_accounts_and_amount(db_session, funded_two_users_two_accounts_data.first_account_id, funded_two_users_two_accounts_data.second_account_id, transfer_amount)
        assert transaction_from_db is not None
        assert transaction_from_db.id == second_user_account_data_response.transactions[0].transactionId
        assert transaction_from_db.from_account_id == funded_two_users_two_accounts_data.first_account_id
        assert transaction_from_db.to_account_id == funded_two_users_two_accounts_data.second_account_id
        assert transaction_from_db.amount == transfer_amount

    @pytest.mark.parametrize(
        'transfer_amount',
        [
            9001,
        ]
    )
    def test_insufficient_balance(self, transfer_amount: int, db_session: Session, api_manager: ApiManager, limited_funded_user_two_accounts_data: FundedUserTwoAccountsData):

        transfer_request = AccountTransferRequest(fromAccountId=limited_funded_user_two_accounts_data.first_account_id, toAccountId=limited_funded_user_two_accounts_data.second_account_id, amount=transfer_amount)
        api_manager.user_steps.transfer(limited_funded_user_two_accounts_data.user_request, transfer_request, ResponseSpecs().request_unprocessable_content())

        first_account_from_db = Account.get_account_by_id(db_session, limited_funded_user_two_accounts_data.first_account_id)
        second_account_from_db = Account.get_account_by_id(db_session, limited_funded_user_two_accounts_data.second_account_id)
        assert first_account_from_db.balance == limited_funded_user_two_accounts_data.first_account_balance
        assert second_account_from_db.balance == limited_funded_user_two_accounts_data.second_account_balance





