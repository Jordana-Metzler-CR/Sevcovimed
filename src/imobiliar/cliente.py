import requests
from config import URL_IMOBILIAR, USER_ID, USER_PASS

class ImobiliarClient:
    def __init__(self):
        self.session = requests.Session()
        self.token = None

    def login(self):
        payload = {
            "user": USER_ID,
            "password": USER_PASS
        }

        response = self.session.post(
            f"{URL_IMOBILIAR}/login",
            json=payload
        )

        response.raise_for_status()
        data = response.json()

        self.token = data.get("token")

        if not self.token:
            raise Exception("Token não retornado no login")

        return self.token

    def logout(self):
        if self.token:
            self.session.post(
                f"{URL_IMOBILIAR}/logout",
                headers={"Authorization": f"Bearer {self.token}"}
            )

    def call_action(self, action, payload):
        headers = {
            "Authorization": f"Bearer {self.token}"
        }

        response = self.session.post(
            f"{URL_IMOBILIAR}/{action}",
            json=payload,
            headers=headers
        )

        response.raise_for_status()
        return response.json()