import os


class Settings:
    """Runtime configuration read from environment variables."""

    def __init__(self) -> None:
        self.supabase_url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
        self.supabase_key = os.getenv("SUPABASE_SERVICE_KEY", "").strip()
        self.demo_user_id = os.getenv(
            "DEMO_USER_ID", "00000000-0000-0000-0000-000000000001"
        ).strip()


settings = Settings()
