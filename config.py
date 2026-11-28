from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = os.getenv("RISK_DB_PATH", str(DATA_DIR / "risksentinel.db"))
RISK_THRESHOLD = int(os.getenv("RISK_THRESHOLD", "60"))
