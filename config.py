import os
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./schemas.db")
SCHEMAS_ROOT = Path(os.getenv("SCHEMAS_ROOT", "./data/schemas"))
ALLOW_DUPLICATE_CONTENT = os.getenv("ALLOW_DUPLICATE_CONTENT", "false").lower() == "true"

# Ensure schemas directory exists
SCHEMAS_ROOT.mkdir(parents=True, exist_ok=True)