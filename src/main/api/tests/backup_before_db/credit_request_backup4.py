import pytest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.specs.response_specs import ResponseSpecs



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
    def test_credit_request_valid_amount(self, credit_amount, api_manager, create_credit_user_request):
        response = api_manager.user_steps.create_account(create_credit_user_request)

        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = api_manager.user_steps.credit_request(create_credit_user_request ,credit_request_request)

        assert response.creditId is not None
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id


    @pytest.mark.parametrize(
        'credit_amount',
        [
            4999,
            15001,
        ]
    )
    def test_credit_request_invalid_credit_amount(self, credit_amount, api_manager, create_credit_user_request):
        response = api_manager.user_steps.create_account(create_credit_user_request)

        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        api_manager.user_steps.credit_request(create_credit_user_request, credit_request_request, ResponseSpecs().request_bad())


    @pytest.mark.parametrize(
        'credit_amount',
        [
            5000,
            15000,
        ]
    )
    def test_credit_request_invalid_role(self, credit_amount, api_manager, create_user_request):
        response = api_manager.user_steps.create_account(create_user_request)

        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        api_manager.user_steps.credit_request(create_user_request, credit_request_request, ResponseSpecs().request_forbidden())


    @pytest.mark.parametrize(
        'credit_amount',
        [
            5000,
            8000,
            15000,
        ]
    )
    def test_one_credit_account_only(self, credit_amount, api_manager, create_credit_user_request):
        first_credit_secret_user_response = api_manager.user_steps.create_account(create_credit_user_request)

        assert first_credit_secret_user_response.balance == 0
        first_credit_secret_user_account_id = first_credit_secret_user_response.id

        second_credit_secret_user_response = api_manager.user_steps.create_account(create_credit_user_request)

        assert second_credit_secret_user_response.balance == 0
        second_credit_secret_user_account_id = second_credit_secret_user_response.id

        first_credit_request_request = CreditRequestRequest(accountId=first_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        first_credit_request_response = api_manager.user_steps.credit_request(create_credit_user_request ,first_credit_request_request)

        assert first_credit_request_response.balance == credit_amount
        assert first_credit_request_response.account_id == first_credit_secret_user_account_id

        second_credit_request_request = CreditRequestRequest(accountId=second_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        api_manager.user_steps.credit_request(create_credit_user_request ,second_credit_request_request, ResponseSpecs().request_not_found())            # Рассинхрон с документацией. Должно быть 403


