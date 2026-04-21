from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
TABLE_DIR = PROJECT_ROOT / "data" / "tables"

BOUNDARY_RADIUS_RATIO = 0.015
MIN_BOUNDARY_RADIUS = 4
MAX_BOUNDARY_RADIUS = 24

ALPHA = 1.0
BETA = 1.0
GAMMA = 1.0

LAMBDA1 = 1.0
LAMBDA2 = 1.0
