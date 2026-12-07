from pathlib import Path

HOME = Path.home()
LOGS_DIR = HOME / ".feXit" / "logs"

PACKAGE_DIR = Path(__file__).resolve().parent  # fexit/
ROOT = PACKAGE_DIR.parent                      # top level

