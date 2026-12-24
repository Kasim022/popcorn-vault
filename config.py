import os 
from pathlib import Path

APP_NAME = "Popcorn Vault"
APP_FOLDER = "PopcornVault"
APP_VERSION = "1.0.0" 
GITHUB_URL = "https://github.com/Kasim022/popcorn-vault"

DATA_DIR = Path(os.getenv("APPDATA", Path.home())) / APP_FOLDER
DATA_FILE = DATA_DIR / "library.json"

#TMDB
TMDB_API_BASE = "https://api.themoviedb.org/3"
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/"

#Colours
BG = '#121212'
SIDEBAR_BG = '#1A1A1A'
CARD_BG = '#1F1F1F'
ACCENT = '#FFC107'
TEXT = '#FFFFFF'
TEXT_MUTED ='#9E9E9E'
HOVER_BG = "#2A2A2A"