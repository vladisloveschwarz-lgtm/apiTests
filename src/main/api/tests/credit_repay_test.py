import pytest
from sqlalchemy.orm import Session
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.classes.api_manager import ApiManager
from src.main.api.fixtures.user_fixture import credit_data_factory
from src.main.api.models.create_user_request import CreateCreditUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.fixtures.fixture_models import CreditData
from typing import Callable
from src.main.api.specs.response_specs import ResponseSpecs


class TestCreditRepay():
    @pytest.mark.parametrize(
        'credit_amount, repay_amount',
        [
            (5000, 5000),
            (8000, 8000),
            (15000, 15000),
        ]
    )
    def test_valid_credit_repay(self, credit_amount: int, repay_amount: int, db_session: Session ,api_manager: ApiManager, credit_data_factory: Callable[[float], CreditData]):
        credit_data = credit_data_factory(credit_amount)

        credit_repay_request = CreditRepayRequest(creditId=credit_data.credit_id, accountId=credit_data.account_id, amount=repay_amount)
        response = api_manager.user_steps.credit_repay(credit_data.user_request, credit_repay_request)

        assert response.amountDeposited == repay_amount
        assert response.creditId == credit_data.credit_id

        credit_from_db = Credit.get_credit_by_credit_id(db_session, credit_data.credit_id)
        assert credit_from_db is not None
        assert credit_from_db.id == credit_data.credit_id
        assert credit_from_db.account_id == credit_data.account_id
        assert credit_from_db.amount == credit_amount
        assert credit_from_db.balance == 0


    @pytest.mark.parametrize(
        'credit_amount, repay_amount',
        [
            (5000, 5000),
            (8000, 8000),
            (15000, 15000),
        ]
    )
    def test_credit_request_after_credit_repay(self, credit_amount: int, repay_amount: int, db_session: Session ,api_manager: ApiManager, credit_data_factory: Callable[[float], CreditData]):
        credit_data = credit_data_factory(credit_amount)

        credit_repay_request = CreditRepayRequest(creditId=credit_data.credit_id, accountId=credit_data.account_id, amount=repay_amount)
        response = api_manager.user_steps.credit_repay(credit_data.user_request, credit_repay_request)

        assert response.amountDeposited == repay_amount
        assert response.creditId == credit_data.credit_id

        repeat_credit_request_request = CreditRequestRequest(accountId=credit_data.account_id, amount=credit_amount, termMonths=12)
        response = api_manager.user_steps.credit_request(credit_data.user_request, repeat_credit_request_request)

        assert response.creditId is not None
        assert response.balance == credit_amount
        assert response.account_id == credit_data.account_id

        credit_from_db = Credit.get_credit_by_credit_id(db_session, response.creditId)
        assert credit_from_db is not None
        assert credit_from_db.id == response.creditId
        assert credit_from_db.account_id == credit_data.account_id
        assert credit_from_db.amount == credit_amount
        assert credit_from_db.balance == -credit_amount



    @pytest.mark.parametrize(
        'credit_amount, repay_amount',
        [
            (5000, 2500),
            (8000, 4000),
            (15000, 7500),
        ]
    )
    def test_cannot_partial_credit_repay(self, credit_amount: int, repay_amount: int, db_session: Session ,api_manager: ApiManager, credit_data_factory: Callable[[float], CreditData]):
        credit_data = credit_data_factory(credit_amount)

        credit_repay_request = CreditRepayRequest(creditId=credit_data.credit_id, accountId=credit_data.account_id, amount=repay_amount)
        api_manager.user_steps.credit_repay(credit_data.user_request, credit_repay_request, ResponseSpecs().request_unprocessable_content())

        credit_from_db = Credit.get_credit_by_credit_id(db_session, credit_data.credit_id)
        assert credit_from_db is not None
        assert credit_from_db.id == credit_data.credit_id
        assert credit_from_db.balance == -credit_amount


    @pytest.mark.parametrize(
        'credit_amount, repay_amount',
        [
            (5000, 5000),
            (8000, 8000),
            (15000, 15000),
        ]
    )
    def test_cannot_twice_credit_repay(self, credit_amount: int, repay_amount: int, db_session: Session ,api_manager: ApiManager, credit_data_factory: Callable[[float], CreditData]):
        credit_data = credit_data_factory(credit_amount)

        credit_repay_request = CreditRepayRequest(creditId=credit_data.credit_id, accountId=credit_data.account_id, amount=repay_amount)
        response = api_manager.user_steps.credit_repay(credit_data.user_request, credit_repay_request)

        assert response.amountDeposited == repay_amount
        assert response.creditId == credit_data.credit_id

        second_credit_repay_request = CreditRepayRequest(creditId=credit_data.credit_id, accountId=credit_data.account_id, amount=repay_amount)
        api_manager.user_steps.credit_repay(credit_data.user_request, second_credit_repay_request, ResponseSpecs().request_unprocessable_content())

        credit_from_db = Credit.get_credit_by_credit_id(db_session, credit_data.credit_id)
        assert credit_from_db is not None
        assert credit_from_db.id == credit_data.credit_id
        assert credit_from_db.balance == 0

