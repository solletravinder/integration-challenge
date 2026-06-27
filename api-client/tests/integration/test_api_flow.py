import aiohttp
import pytest

from src.config.settings import Settings
from src.services.account_service import AccountService
from src.services.auth_service import AuthService
from src.utils.fake_data import generate_banking_request, generate_payment_request


@pytest.fixture(scope="session")
def settings():
    return Settings()


@pytest.fixture
async def session():
    async with aiohttp.ClientSession() as client:
        yield client
        await client.close()


@pytest.fixture
async def client(session, settings):
    from src.utils.http_client import ApiClient
    return ApiClient(settings, session)


@pytest.fixture
async def bearer_token(client, settings):
    auth = AuthService(settings, client)
    token_resp = await auth.request_token()
    if not token_resp.mfa_required or not token_resp.mfa_token:
        pytest.skip("MFA token not required; unexpected API response")
    auth_resp = await auth.verify_mfa(token_resp.mfa_token)
    return auth_resp.access_token


@pytest.mark.integration
@pytest.mark.asyncio
async def test_full_api_flow(client, settings, bearer_token):
    account = AccountService(settings, client, bearer_token)

    banking_req = generate_banking_request()
    banking = await account.update_banking(
        routing_number=banking_req.routing_number,
        account_number=banking_req.account_number,
    )
    assert banking.routing_masked
    assert banking.account_masked
    assert banking.token

    payment_req = generate_payment_request()
    payment = await account.update_payment(
        cardholder_name=payment_req.cardholder_name,
        card_number=payment_req.card_number,
        exp_month=payment_req.exp_month,
        exp_year=payment_req.exp_year,
        cvc=payment_req.cvc,
    )
    assert payment.card_brand
    assert payment.last4
    assert payment.token
