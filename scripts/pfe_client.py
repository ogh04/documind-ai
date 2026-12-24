"""Small client for the local DocuMind API, shared by the PFE scripts."""
from __future__ import annotations

import os
import secrets
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"


class DocuMindClient:
    def __init__(self) -> None:
        load_dotenv(ENV_PATH)
        port = os.getenv("BACKEND_PORT", "8000")
        self.base = os.getenv("DOCUMIND_API_BASE_URL", f"http://localhost:{port}")
        self.session = requests.Session()
        self.email, self.password = self._local_account()
        self._login()

    def _local_account(self) -> tuple[str, str]:
        """Read the local account from .env, or create it there the first time."""
        email = os.getenv("DOCUMIND_EMAIL")
        password = os.getenv("DOCUMIND_PASSWORD")
        if email and password:
            return email, password
        email, password = "pfe@example.com", secrets.token_urlsafe(12)
        with ENV_PATH.open("a", encoding="utf-8") as env_file:
            env_file.write(f"\nDOCUMIND_EMAIL={email}\nDOCUMIND_PASSWORD={password}\n")
        return email, password

    def _login(self) -> None:
        credentials = {"username": self.email, "password": self.password}
        response = self.session.post(f"{self.base}/auth/login", data=credentials, timeout=30)
        if response.status_code == 401:
            self.session.post(
                f"{self.base}/auth/register",
                json={"full_name": "PFE", "email": self.email, "password": self.password},
                timeout=30,
            ).raise_for_status()
            response = self.session.post(f"{self.base}/auth/login", data=credentials, timeout=30)
        response.raise_for_status()
        self.session.headers["Authorization"] = f"Bearer {response.json()['access_token']}"

    def post(self, path: str, **kwargs) -> dict:
        """POST that waits on the rate limit (429) and logs in again when the token expires."""
        kwargs.setdefault("timeout", 900)
        for _ in range(20):
            response = self.session.post(f"{self.base}{path}", **kwargs)
            if response.status_code == 429:
                time.sleep(int(response.headers.get("Retry-After", 10)))
            elif response.status_code == 401:
                self._login()
            else:
                response.raise_for_status()
                return response.json()
        raise RuntimeError(f"Gave up on {path}")
