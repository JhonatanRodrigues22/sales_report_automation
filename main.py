from __future__ import annotations

from pathlib import Path

from config.settings import load_settings
from src.logger import build_logger
from src.file_finder import find_latest_xlsx
from src.data_loader import load_sales_data
from src.report_builder import build_reports
from src.mailer import send_reports
from src.state_manager import load_state, save_state, build_file_id, RunState
from src.paths import preview_dir


def main(logger_hook=None):
    settings = load_settings()
    logger = build_logger()

    if logger_hook:
        logger_hook(logger)

    logger.info("Iniciando automação")

    xlsx_path = find_latest_xlsx(settings.reports_dir)
    logger.info(f"Arquivo encontrado: {xlsx_path.name}")

    current_file_id = build_file_id(xlsx_path)
    state = load_state()

    already_processed = state.last_file_id == current_file_id
    if already_processed:
        logger.info("Arquivo já processado anteriormente. Envio será bloqueado para evitar duplicidade.")

    df = load_sales_data(xlsx_path)
    reports = build_reports(df, template_html=None)
    logger.info(f"Relatórios gerados: {len(reports)}")

    out_dir = preview_dir()

    for email, rep in reports.items():
        safe_name = email.replace("@", "_at_").replace(".", "_")
        (out_dir / f"{safe_name}.html").write_text(rep.html_body, encoding="utf-8")

    effective_dry_run = settings.dry_run or already_processed

    summary = send_reports(
        reports=reports,
        sender_smtp=settings.sender_smtp,
        dry_run=effective_dry_run,
        logger=logger,
    )

    if not effective_dry_run:
        save_state(RunState(last_file_id=current_file_id))

    logger.info(f"Resumo do envio | Total: {summary.total} | Enviados: {summary.sent} | Falhas: {summary.failed}")
    logger.info("Finalizado com sucesso")
