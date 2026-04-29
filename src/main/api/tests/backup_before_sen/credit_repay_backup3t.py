import pytest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.requests.credit_repay_requester import CreditRepayRequester
from src.main.api.requests.create_user_requester import CreateUserRequester
from src.main.api.requests.create_account_requester import CreateAccountRequester
from src.main.api.requests.credit_request_requester import CreditRequestRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs


class TestCreditRepay():
    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johnry14', 5000, 5000),
            ('Johnyhd1', 8000, 8000),
            ('Johnys31', 15000, 15000),
        ]
    )
    def test_valid_credit_repay(self, username, credit_amount, repay_amount):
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

        credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount,
                                                      termMonths=12)
        response = CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post(credit_request_request)
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id
        credit_id = response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = CreditRepayRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok()
        ).post(credit_repay_request)
        assert response.amountDeposited == repay_amount
        assert response.creditId == credit_id


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johny4f2', 5000, 5000),
            ('Johny12f', 8000, 8000),
            ('Johnyf2f', 15000, 15000),
        ]
    )
    def test_credit_request_after_credit_repay(self, username, credit_amount, repay_amount):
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
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id
        credit_id = response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = CreditRepayRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok()
        ).post(credit_repay_request)
        assert response.amountDeposited == repay_amount
        assert response.creditId == credit_id

        repeat_credit_request_request = CreditRequestRequest(accountId=credit_secret_user_account_id, amount=credit_amount, termMonths=12)
        CreditRequestRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_created()
        ).post(repeat_credit_request_request)


    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johny1vo', 5000, 2500),
            ('Johny1gf', 8000, 4000),
            ('Johny1gn', 15000, 7500),
        ]
    )
    def test_partial_credit_repay(self, username, credit_amount, repay_amount):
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
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id
        credit_id = response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        CreditRepayRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_unprocessable_content()
        ).post(credit_repay_request)

    @pytest.mark.parametrize(
        'username, credit_amount, repay_amount',
        [
            ('Johny1ff', 5000, 5000),
            ('Johny1vf', 8000, 8000),
            ('Johny1nt', 15000, 15000),
        ]
    )
    def test_twice_credit_repay(self, username, credit_amount, repay_amount):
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
        assert response.balance == credit_amount
        assert response.account_id == credit_secret_user_account_id
        credit_id = response.creditId

        credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        response = CreditRepayRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_ok()
        ).post(credit_repay_request)
        assert response.amountDeposited == repay_amount
        assert response.creditId == credit_id

        second_credit_repay_request = CreditRepayRequest(creditId=credit_id, accountId=credit_secret_user_account_id, amount=repay_amount)
        CreditRepayRequester(
            request_spec=RequestSpecs().auth_headers(username=username, password="Pas!sw0rd"),
            response_spec=ResponseSpecs().request_unprocessable_content()
        ).post(second_credit_repay_request)












