"""Step 1 – build business marts from the Yelp business file (zip, json or parquet).
Usage: python scripts/build_marts.py --business path/to/yelp_academic_dataset_business.json[.zip]|business.parquet
The raw file is NOT part of the repo (see .gitignore)."""
import argparse, json, sys, zipfile, io
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from yelp_dss.clean import load_business_json, clean_business
from yelp_dss.marts import build_all
from yelp_dss.config import MARTS

ap = argparse.ArgumentParser()
ap.add_argument("--business", required=True)
ap.add_argument("--out", default=str(MARTS))
a = ap.parse_args()
p = Path(a.business)
if p.suffix == ".zip":
    with zipfile.ZipFile(p) as z:
        name = [n for n in z.namelist() if n.endswith(".json")][0]
        z.extract(name, p.parent / "_tmp"); p = p.parent / "_tmp" / name
raw = pd.read_parquet(p) if p.suffix == ".parquet" else load_business_json(p)
b = clean_business(raw)
marts, meta = build_all(b)
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
for k, df in marts.items():
    df.to_parquet(out / f"{k}.parquet", index=False, compression="zstd")
meta["rows_raw"] = int(len(raw)); meta["rows_clean"] = int(len(b)); meta["dropped"] = int(len(raw) - len(b))
(out / "meta.json").write_text(json.dumps(meta, indent=2, default=float))
print(json.dumps({k: v for k, v in meta.items() if k != "volume"}, indent=2))
print("volume spearman:", meta["volume"]["spearman_all"], meta["volume"]["spearman_ge50"])
