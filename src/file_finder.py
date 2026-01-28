from pathlib import Path


def find_latest_xlsx(reports_dir: str) -> Path:
    p = Path(reports_dir)
    if not p.exists() or not p.is_dir():
        raise FileNotFoundError(f"Pasta de relatórios não encontrada: {reports_dir}")

    files = list(p.glob("*.xlsx"))
    files = [f for f in files if not f.name.startswith("~$")]

    if not files:
        raise FileNotFoundError(f"Nenhum arquivo .xlsx encontrado em: {reports_dir}")

    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    return files[0]
