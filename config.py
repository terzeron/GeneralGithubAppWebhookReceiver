import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    GITHUB_APP_ID = int(os.getenv("GITHUB_APP_ID", 0))
    GITHUB_PRIVATE_KEY_PATH = os.getenv("GITHUB_PRIVATE_KEY_PATH")
    GITHUB_WEBHOOK_SECRET = os.getenv("GITHUB_WEBHOOK_SECRET")

    @classmethod
    def get_private_key(cls) -> str:
        if not cls.GITHUB_PRIVATE_KEY_PATH:
            raise ValueError("GITHUB_PRIVATE_KEY_PATH not set")
        with open(cls.GITHUB_PRIVATE_KEY_PATH, "r") as f:
            return f.read()
