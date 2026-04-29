from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_request import CreateCreditUserRequest
from src.main.api.models.credit_request_request import CreditRequestRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.foundation.endpoint import Endpoint


class UserSteps(BaseSteps):
    def create_account(self, create_user_request: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs().auth_headers(username= create_user_request.username, password= create_user_request.password),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs().request_created()
        ).post()
        return response

    def account_deposit(self, create_user_request: CreateUserRequest, account_deposit_request: AccountDepositRequest, response_spec = None):
        if response_spec is None:
            return ValidateCrudRequester(
                RequestSpecs().auth_headers(username=create_user_request.username, password=create_user_request.password),
                Endpoint.ACCOUNT_DEPOSIT,
                ResponseSpecs().request_ok()
            ).post(account_deposit_request)

        return CrudRequester(
            RequestSpecs().auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.ACCOUNT_DEPOSIT,
            response_spec
        ).post(account_deposit_request)


    def transfer(self, create_user_request: CreateUserRequest, account_transfer_request: AccountTransferRequest, response_spec = None):
        if response_spec is None:
            return ValidateCrudRequester(
                RequestSpecs().auth_headers(username=create_user_request.username, password=create_user_request.password),
                Endpoint.ACCOUNT_TRANSFER,
                ResponseSpecs().request_ok()
            ).post(account_transfer_request)

        return CrudRequester(
            RequestSpecs().auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.ACCOUNT_TRANSFER,
            response_spec
        ).post(account_transfer_request)


    def account_transactions(self, create_user_request: CreateUserRequest, account_id: int):
        response = ValidateCrudRequester(
            RequestSpecs().auth_headers(username=create_user_request.username, password=create_user_request.password),
            Endpoint.ACCOUNT_TRANSACTIONS,
            ResponseSpecs().request_ok()
        ).get(account_id)
        return response

    def credit_request(self, create_credit_user_request: CreateCreditUserRequest, credit_request_request: CreditRequestRequest, response_spec = None ):
        if response_spec is None:
            return ValidateCrudRequester(
                RequestSpecs.auth_headers(username=create_credit_user_request.username, password=create_credit_user_request.password),
                Endpoint.CREDIT_REQUEST,
                ResponseSpecs().request_created()
            ).post(credit_request_request)

        return CrudRequester(
            RequestSpecs.auth_headers(username=create_credit_user_request.username, password=create_credit_user_request.password),
            Endpoint.CREDIT_REQUEST,
            response_spec
        ).post(credit_request_request)

    def credit_repay(self, create_credit_user_request: CreateCreditUserRequest, credit_repay_request: CreditRepayRequest, response_spec = None ):
        if response_spec is None:
            return ValidateCrudRequester(
                RequestSpecs.auth_headers(username=create_credit_user_request.username, password=create_credit_user_request.password),
                Endpoint.CREDIT_REPAY,
                ResponseSpecs().request_ok()
            ).post(credit_repay_request)

        return CrudRequester(
            RequestSpecs.auth_headers(username=create_credit_user_request.username, password=create_credit_user_request.password),
            Endpoint.CREDIT_REPAY,
            response_spec
        ).post(credit_repay_request)



