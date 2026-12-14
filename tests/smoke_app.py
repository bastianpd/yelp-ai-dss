import os, sys
from pathlib import Path
from streamlit.testing.v1 import AppTest
APP = Path(__file__).resolve().parents[1] / "app"
os.chdir(APP)
WRAP = "import sys; sys.path.insert(0, r'{app}'); import utils; utils.inject_css(); exec(compile(open(r'{f}').read(), r'{f}', 'exec'))"
bad = 0
at = AppTest.from_file(str(APP / "Home.py"), default_timeout=180).run()
print("Home(entry)", "FAIL" if at.exception else "ok", [str(e.value)[:200] for e in at.exception]); bad += bool(at.exception)
for f in sorted(p for p in (APP / "views").glob("*.py") if p.name != "home.py"):
    at = AppTest.from_string(WRAP.format(app=APP, f=f), default_timeout=180).run()
    print(f.name, "FAIL" if at.exception else "ok", [str(e.value)[:200] for e in at.exception])
    bad += bool(at.exception)
sys.exit(bad)
