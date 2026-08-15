import os
from pathlib import Path


class Settings:
    PROJECT_NAME: str = "Web Extractor Studio"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"

    # Base Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent.parent
    OUTPUT_DIR: Path = BASE_DIR.parent / "output"
    TEMP_DIR: Path = BASE_DIR / "temp"

    # Fetcher settings
    DEFAULT_TIMEOUT: int = 15
    MAX_RESPONSE_SIZE: int = 25 * 1024 * 1024  # 25 MB max page HTML size
    USER_AGENT: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 WebExtractorStudio/1.0"
    )

    def __init__(self):
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        self.TEMP_DIR.mkdir(parents=True, exist_ok=True)


settings = Settings()
