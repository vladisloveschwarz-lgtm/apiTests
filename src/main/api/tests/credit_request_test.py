import pytest

from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateCreditUserRequest, CreateUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.specs.response_specs import ResponseSpecs
from sqlalchemy.orm import Session
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit



@pytest.mark.api
class TestCreditRequest:
    @pytest.mark.parametrize(
        'credit_amount',
        [
            5000,
            8000,
            15000,
        ]
    )
    def test_credit_request_valid_amount(self, credit_amount: int, db_session: Session, api_manager: ApiManager, create_credit_user_request: CreateCreditUserRequest):
        response = api_manager.user_steps.create_account(create_credit_user_request)

        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = api_manager.user_steps.credit_request(create_credit_user_request ,credit_request_request)

        assert response.creditId is not None
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id

        credit_from_db = Credit.get_credit_by_account_id_and_amount(db_session, credit_secret_user_account_id, credit_amount)
        assert credit_from_db is not None
        assert credit_from_db.id == response.creditId
        assert credit_from_db.amount == credit_amount
        assert credit_from_db.term_months == response.termMonths


    @pytest.mark.parametrize(
        'credit_amount',
        [
            4999,
            15001,
        ]
    )
    def test_credit_request_invalid_credit_amount(self, credit_amount: int, db_session: Session, api_manager: ApiManager, create_credit_user_request: CreateCreditUserRequest):
        response = api_manager.user_steps.create_account(create_credit_user_request)

        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        api_manager.user_steps.credit_request(create_credit_user_request, credit_request_request, ResponseSpecs().request_bad())

        credit_from_db = Credit.get_credit_by_account_id_and_amount(db_session, credit_secret_user_account_id, credit_amount)
        assert credit_from_db is None


    @pytest.mark.parametrize(
        'credit_amount',
        [
            5000,
            15000,
        ]
    )
    def test_credit_request_invalid_role(self, credit_amount: int, db_session: Session, api_manager: ApiManager, create_user_request: CreateUserRequest):
        response = api_manager.user_steps.create_account(create_user_request)

        assert response.balance == 0
        user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=user_account_id, amount=credit_amount, termMonths=12)
        api_manager.user_steps.credit_request(create_user_request, credit_request_request, ResponseSpecs().request_forbidden())

        credit_from_db = Credit.get_credit_by_account_id_and_amount(db_session, user_account_id, credit_amount)
        assert credit_from_db is None


    @pytest.mark.parametrize(
        'credit_amount',
        [
            5000,
            8000,
            15000,
        ]
    )
    def test_one_credit_account_only(self, credit_amount: int, db_session: Session, api_manager: ApiManager, create_credit_user_request: CreateCreditUserRequest):
        first_account_response = api_manager.user_steps.create_account(create_credit_user_request)

        assert first_account_response.balance == 0
        first_credit_secret_user_account_id = first_account_response.id

        second_account_response = api_manager.user_steps.create_account(create_credit_user_request)

        assert second_account_response.balance == 0
        second_credit_secret_user_account_id = second_account_response.id

        first_credit_request_request = CreditRequestRequest(accountId=first_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        first_credit_request_response = api_manager.user_steps.credit_request(create_credit_user_request ,first_credit_request_request)

        assert first_credit_request_response.balance == credit_amount
        assert first_credit_request_response.account_id == first_credit_secret_user_account_id

        first_credit_from_db = Credit.get_credit_by_account_id_and_amount(db_session, first_credit_secret_user_account_id, credit_amount)
        assert first_credit_from_db is not None
        assert first_credit_from_db.id == first_credit_request_response.creditId

        second_credit_request_request = CreditRequestRequest(accountId=second_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        api_manager.user_steps.credit_request(create_credit_user_request ,second_credit_request_request, ResponseSpecs().request_not_found())            # Рассинхрон с документацией. Должно быть 403

        second_credit_from_db = Credit.get_credit_by_account_id_and_amount(db_session, second_credit_secret_user_account_id, credit_amount)
        assert second_credit_from_db is None




