from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
REFERENCE = ROOT / "data" / "reference"
OUTPUTS = ROOT / "outputs"
BASELINE_XLSX = REFERENCE / "arfigyelo_20250313_napi_termekadatok.xlsx"

# A megszűnés napja (kihirdetés utáni 8. nap), pl. "2026-12-04"
CAP_END_DATE = "2026-12-08"
ANNOUNCEMENT_DATE = "2026-10-19"

# Ezeknél a drogériás lista (15%) érvényes, a többinél az élelmiszeres (10%)
DRUGSTORES = ["dm", "Rossmann", "Müller"]

# Eseményablak napokban
WINDOW = (-14, 56)
