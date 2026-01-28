from __future__ import annotations

from dataclasses import dataclass
from typing import Dict
import logging

from src.report_builder import SupervisorReport
from src.email_sender import OutlookDesktopSender


@dataclass(frozen=True)
class SendSummary:
    total: int
    sent: int
    failed: int


def send_reports(
    reports: Dict[str, SupervisorReport],
    sender_smtp: str | None,
    dry_run: bool,
    logger: logging.Logger,
) -> SendSummary:
    total = len(reports)
    sent = 0
    failed = 0

    if dry_run:
        logger.info("Envio desativado (modo teste).")
        return SendSummary(total=total, sent=0, failed=0)

    import pythoncom
    pythoncom.CoInitialize()

    try:
        mailer = OutlookDesktopSender(sender_smtp=sender_smtp)

        for email, rep in reports.items():
            try:
                subject = f"Relatório de Vendas - {rep.report_date}"
                mailer.send_mail(
                    to_email=email,
                    subject=subject,
                    html_body=rep.html_body,
                )
                sent += 1
                logger.info(f"E-mail enviado: {email}")
            except Exception as e:
                failed += 1
                logger.error(f"Falha ao enviar para {email}: {e}")

        return SendSummary(total=total, sent=sent, failed=failed)
    finally:
        pythoncom.CoUninitialize()
