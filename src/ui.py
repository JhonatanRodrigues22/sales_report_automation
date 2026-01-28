from __future__ import annotations

import threading
import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from tkinter import filedialog
import logging

from main import main as run_main
from config.settings import load_settings, save_settings, Settings


class FilteredTextHandler(logging.Handler):
    def __init__(self, text_widget: ScrolledText):
        super().__init__()
        self.text_widget = text_widget
        self.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))

        self.allowed_phrases = (
            "Iniciando automação",
            "Arquivo encontrado",
            "Relatórios gerados",
            "E-mail enviado",
            "Resumo do envio",
            "Finalizado com sucesso",
            "Falha ao enviar",
            "Arquivo já processado",
            "Envio desativado",
        )

    def emit(self, record):
        msg = record.getMessage()
        if not any(p in msg for p in self.allowed_phrases):
            return

        line = self.format(record)
        self.text_widget.after(0, self._append, line)

    def _append(self, line: str):
        self.text_widget.insert(tk.END, line + "\n")
        self.text_widget.see(tk.END)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Automação de Relatórios")
        self.geometry("560x260")
        self.minsize(520, 240)
        self.resizable(False, False)

        self.status_var = tk.StringVar(value="Pronto")
        self.settings = load_settings()

        top = tk.Frame(self)
        top.pack(fill="x", padx=10, pady=(10, 6))

        self.btn_run = tk.Button(top, text="Executar", width=12, command=self._run)
        self.btn_run.pack(side="left")

        self.btn_folder = tk.Button(top, text="Pasta...", width=10, command=self._pick_folder)
        self.btn_folder.pack(side="left", padx=(8, 0))

        status = tk.Label(top, textvariable=self.status_var, anchor="e")
        status.pack(side="right", fill="x", expand=True)

        self.log_box = ScrolledText(self, height=9)
        self.log_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _set_status(self, text: str):
        self.status_var.set(text)

    def _pick_folder(self):
        current = self.settings.reports_dir
        chosen = filedialog.askdirectory(title="Selecione a pasta das planilhas", initialdir=current)
        if not chosen:
            return

        self.settings = Settings(
            reports_dir=chosen,
            log_dir=self.settings.log_dir,
            sender_smtp=self.settings.sender_smtp,
            dry_run=self.settings.dry_run,
        )
        save_settings(self.settings)
        self.log_box.insert(tk.END, f"Pasta definida: {chosen}\n")
        self.log_box.see(tk.END)

    def _run(self):
        self.btn_run.config(state="disabled")
        self.btn_folder.config(state="disabled")
        self.log_box.delete("1.0", tk.END)
        self._set_status("Rodando...")

        def worker():
            try:
                def hook(logger: logging.Logger):
                    logger.addHandler(FilteredTextHandler(self.log_box))

                run_main(logger_hook=hook)
                self.log_box.after(0, lambda: self._set_status("Concluído ✅"))
            except Exception as e:
                self.log_box.after(0, self.log_box.insert, tk.END, f"ERRO: {e}\n")
                self.log_box.after(0, lambda: self._set_status("Erro ❌"))
            finally:
                self.btn_run.after(0, lambda: self.btn_run.config(state="normal"))
                self.btn_folder.after(0, lambda: self.btn_folder.config(state="normal"))

        threading.Thread(target=worker, daemon=True).start()


def run():
    app = App()
    app.mainloop()
