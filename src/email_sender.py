from typing import Optional, List
import win32com.client


class OutlookDesktopSender:
    def __init__(self, sender_smtp: Optional[str] = None):
        self.sender_smtp = sender_smtp
        self.outlook = self._connect_outlook()

    def _connect_outlook(self):
        try:
            return win32com.client.gencache.EnsureDispatch("Outlook.Application")
        except Exception:
            return win32com.client.Dispatch("Outlook.Application")

    def _pick_account(self):
        session = self.outlook.Session
        if not self.sender_smtp:
            return None

        for i in range(1, session.Accounts.Count + 1):
            acc = session.Accounts.Item(i)
            if str(acc.SmtpAddress).lower() == self.sender_smtp.lower():
                return acc

        raise RuntimeError(f"Conta do Outlook não encontrada: {self.sender_smtp}")

    def send_mail(self, to_email: str, subject: str, html_body: str, cc: Optional[List[str]] = None):
        mail = self.outlook.CreateItem(0)
        mail.To = to_email
        mail.Subject = subject
        mail.HTMLBody = html_body

        if cc:
            mail.CC = ";".join(cc)

        account = self._pick_account()
        if account is not None:
            mail.SendUsingAccount = account

        mail.Send()
