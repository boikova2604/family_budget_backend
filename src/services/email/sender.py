"""SMTP email sender service."""

import asyncio
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from config import email_cfg
from utils.logger import get_logger

logger = get_logger(__name__)

# Token TTL for reset/verify links (seconds)
PASSWORD_RESET_TOKEN_TTL = 3600  # 1 hour
EMAIL_VERIFY_TOKEN_TTL = 86400 * 2  # 2 days


def _send_sync(
    *,
    to_email: str,
    subject: str,
    body_text: str,
    body_html: str | None = None,
) -> None:
    """Send one email via SMTP (blocking)."""
    if not email_cfg.enabled:
        logger.info(
            "Email disabled (EMAIL_ENABLED=false), skip send: to=%s subject=%s",
            to_email,
            subject,
        )
        return

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"{email_cfg.from_name} <{email_cfg.from_email}>"
    msg["To"] = to_email

    msg.attach(MIMEText(body_text, "plain", "utf-8"))
    if body_html:
        msg.attach(MIMEText(body_html, "html", "utf-8"))

    use_tls = email_cfg.use_tls
    if email_cfg.port == 465:
        use_tls = True  # implicit TLS

    try:
        if email_cfg.port == 465:
            with smtplib.SMTP_SSL(
                email_cfg.host,
                email_cfg.port,
                timeout=email_cfg.timeout,
            ) as server:
                if email_cfg.user and email_cfg.password:
                    server.login(email_cfg.user, email_cfg.password)
                server.sendmail(email_cfg.from_email, [to_email], msg.as_string())
        else:
            with smtplib.SMTP(
                email_cfg.host,
                email_cfg.port,
                timeout=email_cfg.timeout,
            ) as server:
                if use_tls:
                    server.starttls()
                if email_cfg.user and email_cfg.password:
                    server.login(email_cfg.user, email_cfg.password)
                server.sendmail(email_cfg.from_email, [to_email], msg.as_string())
    except Exception as e:
        logger.exception("Failed to send email to %s: %s", to_email, e)
        raise


class EmailService:
    """Service for sending transactional emails."""

    async def send_email(
        self,
        *,
        to_email: str,
        subject: str,
        body_text: str,
        body_html: str | None = None,
    ) -> None:
        """Send a single email (async wrapper around SMTP)."""
        await asyncio.to_thread(
            _send_sync,
            to_email=to_email,
            subject=subject,
            body_text=body_text,
            body_html=body_html,
        )

    async def send_password_reset(
        self,
        *,
        to_email: str,
        reset_token: str,
        reset_link: str | None = None,
    ) -> None:
        """Send password reset email with link."""
        if reset_link is None:
            reset_link = f"{email_cfg.frontend_base_url.rstrip('/')}/reset-password?token={reset_token}"
        subject = "Сброс пароля — Family Budget"
        body_text = (
            f"Здравствуйте.\n\n"
            f"Вы запросили сброс пароля. Перейдите по ссылке (действует 1 час):\n{reset_link}\n\n"
            f"Если вы не запрашивали сброс, проигнорируйте это письмо.\n\n"
            f"— Family Budget"
        )
        body_html = (
            f"<p>Здравствуйте.</p>"
            f"<p>Вы запросили сброс пароля. <a href=\"{reset_link}\">Перейти к сбросу пароля</a> (ссылка действует 1 час).</p>"
            f"<p>Если вы не запрашивали сброс, проигнорируйте это письмо.</p>"
            f"<p>— Family Budget</p>"
        )
        await self.send_email(
            to_email=to_email,
            subject=subject,
            body_text=body_text,
            body_html=body_html,
        )

    async def send_verification(
        self,
        *,
        to_email: str,
        verify_token: str,
        verify_link: str | None = None,
    ) -> None:
        """Send email verification letter with link."""
        if verify_link is None:
            verify_link = f"{email_cfg.frontend_base_url.rstrip('/')}/verify-email?token={verify_token}"
        subject = "Подтверждение email — Family Budget"
        body_text = (
            f"Здравствуйте.\n\n"
            f"Подтвердите адрес электронной почты, перейдя по ссылке:\n{verify_link}\n\n"
            f"Ссылка действительна 48 часов.\n\n"
            f"— Family Budget"
        )
        body_html = (
            f"<p>Здравствуйте.</p>"
            f"<p><a href=\"{verify_link}\">Подтвердить email</a> (ссылка действительна 48 часов).</p>"
            f"<p>— Family Budget</p>"
        )
        await self.send_email(
            to_email=to_email,
            subject=subject,
            body_text=body_text,
            body_html=body_html,
        )


email_service = EmailService()
