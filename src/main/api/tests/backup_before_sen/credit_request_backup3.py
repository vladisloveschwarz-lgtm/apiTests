import pytest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.requests.create_user_requester import CreateUserRequester
from src.main.api.requests.create_account_requester import CreateAccountRequester
from src.main.api.requests.credit_request_requester import CreditRequestRequester




@pytest.mark.api
class TestCreditRequest:
    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('John2s1s11', 5000),
            ('John2r1r11', 8000),
            ('John21rr1r', 15000),
        ]
    )
    def test_credit_request_valid_amount(self, username, credit_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_CREDIT_SECRET")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        response = CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post(credit_request_request)
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Johny23141', 4999),
            ('Johnyy23411', 15001),
        ]
    )
    def test_credit_request_invalid_credit_amount(self, username, credit_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_CREDIT_SECRET")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_bad()
        ).post(credit_request_request)


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('Jqohn2u11', 5000),
            ('Jqohnu2u1', 15000),
        ]
    )
    def test_credit_request_invalid_role(self, username, credit_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_USER")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert response.balance == 0
        credit_secret_user_account_id = response.id

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_forbidden()
        ).post(credit_request_request)


    @pytest.mark.parametrize(
        'username, credit_amount',
        [
            ('John1yx3', 5000),
            ('John1yx1', 8000),
            ('Joh1yx3', 5000),
        ]
    )
    def test_one_credit_account_only(self, username, credit_amount):
        create_user_request = CreateUserRequest(username=username, password="Pas!sw0rd", role="ROLE_CREDIT_SECRET")
        CreateUserRequester(
            request_spec=RequestSpecs().auth_headers(username="admin", password="123456"),
            response_spec=ResponseSpecs().request_ok(),
        ).post(create_user_request)

        first_credit_secret_user_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert first_credit_secret_user_response.balance == 0
        first_credit_secret_user_account_id = first_credit_secret_user_response.id

        second_credit_secret_user_response = CreateAccountRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post()
        assert second_credit_secret_user_response.balance == 0
        second_credit_secret_user_account_id = second_credit_secret_user_response.id

        first_credit_request_request = CreditRequestRequest(accountId=first_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        first_credit_request_response = CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post(first_credit_request_request)
        assert first_credit_request_response.balance == credit_amount
        assert first_credit_request_response.account_id == first_credit_secret_user_account_id

        second_credit_request_request = CreditRequestRequest(accountId=second_credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_not_found()                                      # Рассинхрон с документацией? Должно быть 403
        ).post(second_credit_request_request)
