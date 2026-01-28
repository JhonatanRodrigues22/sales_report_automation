from __future__ import annotations

from dataclasses import dataclass
from typing import Dict
import pandas as pd


DEFAULT_TEMPLATE = """<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Relatório de Vendas</title>
  </head>

  <body style="font-family: Arial, Helvetica, sans-serif; font-size: 14px; color: #111;">
    <p>Olá {{supervisor_name}},</p>

    <p>
      Seguem suas vendas do dia <strong>{{report_date}}</strong>.
      O seu lucro total foi de <strong>{{total_profit}}</strong>.
    </p>

    <div style="margin-top: 12px; margin-bottom: 12px;">
      {{sales_table}}
    </div>

    <p style="margin-top: 18px;">Atenciosamente,<br />Gerência</p>
  </body>
</html>
"""


@dataclass(frozen=True)
class SupervisorReport:
    supervisor_email: str
    supervisor_name: str
    report_date: str
    total_profit_value: float
    total_profit_text: str
    html_body: str


def _format_brl(value: float) -> str:
    s = f"{value:,.2f}"
    s = s.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def _extract_report_date(df: pd.DataFrame) -> str:
    if "Data" not in df.columns or df["Data"].dropna().empty:
        return "—"

    first = df["Data"].dropna().iloc[0]
    if hasattr(first, "strftime"):
        return first.strftime("%d/%m/%Y")
    return str(first)


def _build_sales_table(df_subset: pd.DataFrame) -> str:
    cols = ["Pedido", "Data", "Região", "Valor Venda", "Lucro Liquido"]
    view = df_subset[cols].copy()

    for col in ["Valor Venda", "Lucro Liquido"]:
        view[col] = pd.to_numeric(view[col], errors="coerce").fillna(0).apply(_format_brl)

    if "Data" in view.columns:
        def _fmt_date(x):
            if hasattr(x, "strftime"):
                return x.strftime("%d/%m/%Y")
            return str(x)
        view["Data"] = view["Data"].apply(_fmt_date)

    html = view.to_html(index=False, border=0)

    html = html.replace(
        '<table border="0" class="dataframe">',
        '<table border="0" cellpadding="0" cellspacing="0" '
        'style="border-collapse:separate; border-spacing:0;">'
    )
    html = html.replace(
        "<th>",
        '<th style="padding:4px 18px; text-align:left; white-space:nowrap;">'
    )
    html = html.replace(
        "<td>",
        '<td style="padding:4px 18px; white-space:nowrap;">'
    )

    return html


def build_reports(df: pd.DataFrame, template_html: str | None = None) -> Dict[str, SupervisorReport]:
    reports: Dict[str, SupervisorReport] = {}

    template = template_html or DEFAULT_TEMPLATE
    report_date = _extract_report_date(df)

    grouped = df.groupby("Email_Supervisor", dropna=True)

    for email, g in grouped:
        if not isinstance(email, str) or not email.strip():
            continue

        supervisor_name = str(g["Supervisor"].dropna().iloc[0]) if not g["Supervisor"].dropna().empty else "Supervisor"
        total_profit = float(pd.to_numeric(g["Lucro Liquido"], errors="coerce").fillna(0).sum())
        total_profit_text = _format_brl(total_profit)

        sales_table = _build_sales_table(g)

        html_body = (
            template
            .replace("{{supervisor_name}}", supervisor_name)
            .replace("{{report_date}}", report_date)
            .replace("{{total_profit}}", total_profit_text)
            .replace("{{sales_table}}", sales_table)
        )

        reports[email] = SupervisorReport(
            supervisor_email=email,
            supervisor_name=supervisor_name,
            report_date=report_date,
            total_profit_value=total_profit,
            total_profit_text=total_profit_text,
            html_body=html_body,
        )

    return reports
