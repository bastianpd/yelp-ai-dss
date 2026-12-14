# Deploy guide

## 1) Publish on GitHub (raw data stays out)
```bash
git init && git add . && git commit -m "Yelp AI DSS"
git branch -M main && git remote add origin https://github.com/<you>/yelp-ai-dss.git && git push -u origin main
```
`.gitignore` blocks `data/raw|interim|processed`, `*.zip`, `yelp_academic_dataset_*`. Only `data/marts/` (≈9 MB) and `models/` are versioned.

## 2) Fill the review-based parts (question 4, sentiment model, recommender evaluation)
Open `notebooks/02_colab_build_review_marts.ipynb` in Colab, run it, push the generated `data/marts/*` and `models/*`.

## 3) Go live – Streamlit Community Cloud (free)
1. share.streamlit.io → *New app* → pick the repo, branch `main`, main file `app/Home.py`.
2. Python 3.12. It installs `requirements.txt` automatically. Done – you get `https://<name>.streamlit.app`.

Alternatives: **Hugging Face Spaces** (SDK: Docker, uses the included `Dockerfile`, port 8501→ set `app_port: 8501` in the README header), **Render/Fly.io/Cloud Run** (Dockerfile).

## 4) Use it on your personal website
- Link button/card to the app URL, or embed:
```html
<iframe src="https://<name>.streamlit.app/?embed=true" style="width:100%;height:900px;border:0" loading="lazy"></iframe>
```
- If you host on Hugging Face Spaces, use the *Embed this Space* URL.

## Keeping the app awake (Streamlit Community Cloud)
Idle apps are put to sleep (~12 h without visitors). A plain HTTP request does not wake them: a real browser must open the app.
`.github/workflows/keep-alive.yml` runs `scripts/keep_alive.py` (headless Chromium) every 6 h and clicks the wake-up button if needed.
- Set a repository variable `APP_URL` (Settings → Secrets and variables → Actions → Variables) if your URL changes.
- GitHub pauses scheduled workflows after 60 days without repository activity – re-enable it in the Actions tab if that happens.
- It is a best-effort workaround, not a guarantee (scheduled runs can be delayed).
