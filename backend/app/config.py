import os

class Settings:
    PROJECT_NAME: str = "Jewelry Virtual Try-On"
    API_V1_STR: str = "/api/v1"
    ASSETS_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../assets"))

SETTINGS = Settings()
