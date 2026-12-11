import glob, os, sys
from pathlib import Path
from streamlit.testing.v1 import AppTest
APP = Path(__file__).resolve().parents[1] / "app"
os.chdir(APP)
bad = 0
for f in [APP / "Home.py"] + sorted(APP.glob("pages/*.py")):
    at = AppTest.from_file(str(f), default_timeout=180).run()
    print(f.name, "FAIL" if at.exception else "ok")
    bad += bool(at.exception)
sys.exit(bad)
