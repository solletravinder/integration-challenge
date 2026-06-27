import asyncio

from pydantic import ValidationError

from src.config.settings import Settings
from src.exceptions.api_error import ApiError, RateLimitError
from src.exceptions.auth_exception import AuthException
from src.exceptions.mfa_exception import MFAException
from src.exceptions.validation_exception import ValidationException
from src.services.account_service import AccountService
from src.services.auth_service import AuthService
from src.utils.fake_data import generate_banking_request, generate_payment_request
from src.utils.http_client import ApiClient
from src.utils.logger import setup_logger
import aiohttp

logger = setup_logger(__name__)


async def run() -> None:
    try:
        settings = Settings()
    except (ValidationError, ValidationException) as exc:
        logger.error("Invalid configuration: %s", exc)
        raise SystemExit(1) from exc

    logger = setup_logger(__name__, structured=settings.STRUCTURED_LOGGING, level=settings.LOG_LEVEL)

    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=settings.REQUEST_TIMEOUT)) as session:
        client = ApiClient(settings, session)
        auth = AuthService(settings, client)

        logger.info("Requesting MFA token")
        token_resp = await auth.request_token()
        if not token_resp.mfa_required or not token_resp.mfa_token:
            raise AuthException(f"Unexpected token response: {token_resp}")

        logger.info("Verifying MFA")
        auth_resp = await auth.verify_mfa(token_resp.mfa_token)
        bearer = auth_resp.access_token

        account = AccountService(settings, client, bearer)

        logger.info("Updating banking details")
        banking_req = generate_banking_request()
        banking = await account.update_banking(
            routing_number=banking_req.routing_number,
            account_number=banking_req.account_number,
        )
        logger.info(
            "Banking updated: routing_masked=%s, account_masked=%s",
            banking.routing_masked,
            banking.account_masked,
        )

        logger.info("Updating payment card")
        payment_req = generate_payment_request()
        payment = await account.update_payment(
            cardholder_name=payment_req.cardholder_name,
            card_number=payment_req.card_number,
            exp_month=payment_req.exp_month,
            exp_year=payment_req.exp_year,
            cvc=payment_req.cvc,
        )
        logger.info(
            "Payment updated: card_brand=%s, last4=%s, exp=%02d/%d",
            payment.card_brand,
            payment.last4,
            payment.exp_month,
            payment.exp_year,
        )


def main() -> None:
    try:
        asyncio.run(run())
    except MFAException as exc:
        logger.error("MFA error: %s", exc)
        raise SystemExit(3) from exc
    except AuthException as exc:
        logger.error("Authentication error: %s", exc)
        raise SystemExit(2) from exc
    except ValidationException as exc:
        logger.error("Validation error: %s", exc)
        raise SystemExit(4) from exc
    except RateLimitError as exc:
        logger.error("Rate limit error: %s", exc)
        raise SystemExit(6) from exc
    except ApiError as exc:
        logger.error("API error: %s", exc)
        raise SystemExit(7) from exc
    except aiohttp.ClientError as exc:
        logger.error("Network error: %s", exc)
        raise SystemExit(5) from exc


if __name__ == "__main__":
    main()
