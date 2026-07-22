import random
import logging

from django.conf import settings

from ..models import OneTimePassword

logger = logging.getLogger(__name__)


class OTPSendError(Exception):
    """Raised when we fail to generate/store/send an OTP."""
    pass


def _generate_otp_code():
    return f"{random.randint(0, 9999):04d}"


def send_otp(user, purpose="register"):
    """
    Generates a fresh OTP, stores it on OneTimePassword, and delivers it —
    via Twilio in production, or via console print when settings.DEBUG is
    True (so local dev never breaks on missing Twilio credentials).
    """
    code = _generate_otp_code()

    otp_obj = OneTimePassword.objects.create(
        user=user,
        otp=code,
        purpose=purpose,
    )

    if settings.DEBUG:
        print(f"[DEV OTP] {user.phone_number} -> {code} (purpose={purpose})")
        logger.info(f"[DEV OTP] {user.phone_number} -> {code} (purpose={purpose})")
        return otp_obj

    try:
        from twilio.rest import Client
        from twilio.base.exceptions import TwilioRestException
    except ImportError:
        otp_obj.delete()
        raise OTPSendError("twilio package is not installed (pip install twilio)")

    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(
            body=f"Your Mirchi Portal verification code is {code}. It expires in 2 hours.",
            from_=settings.TWILIO_PHONE_NUMBER,
            to=user.phone_number,
        )
    except TwilioRestException as e:
        otp_obj.delete()
        logger.error(f"Twilio send failed for {user.phone_number}: {e}")
        raise OTPSendError(str(e))

    return otp_obj