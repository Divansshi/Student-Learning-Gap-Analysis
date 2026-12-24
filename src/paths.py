import os
from pathlib import Path

PROJECT = Path(__file__).parent.parent
SQL = PROJECT / "sql"
OUTPUTS = PROJECT / "outputs"

# set EEDI_DATA if the data is somewhere else
DATA = Path(os.environ.get("EEDI_DATA", PROJECT / "data"))
RAW = DATA / "raw"
DATABASE = str(DATA / "eedi.duckdb")
STUDENT_LEVEL = DATA / "student_level"
