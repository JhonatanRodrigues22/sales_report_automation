# Automação de Relatórios de Vendas (Outlook)

App desktop (Windows) que lê uma planilha Excel de vendas, separa por supervisor e envia relatórios por e-mail via Outlook.

## Funcionalidades
- Seleção de pasta das planilhas (salva como padrão)
- Envio automático de e-mails com resumo + tabela
- Proteção contra envio duplicado do mesmo arquivo
- UI simples com log de execução

## Requisitos
- Windows
- Outlook instalado e configurado (conta logada)
- Python 3.11+ (para rodar pelo código)

## Rodar pelo código
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python run_ui.py