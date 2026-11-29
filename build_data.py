"""Builds data.json (Nifty 500 RS rank, stages, setups). Used by the launcher and the daily GitHub job."""
import io, json, os
import pandas as pd, requests, yfinance as yf

BASE = os.path.dirname(os.path.abspath(__file__))
URL = "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv"
CSV = os.path.join(BASE, "nifty500.csv")

try:
    r = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    r.raise_for_status()
    text = r.text
    open(CSV, "w", encoding="utf-8").write(text)
except Exception as e:
    if not os.path.exists(CSV):
        raise SystemExit(f"Could not download the NSE list ({e}). Download ind_nifty500list.csv from niftyindices.com, save it as nifty500.csv next to this script, and run again.")
    print(f"NSE download failed ({e}); using saved nifty500.csv")
    text = open(CSV, encoding="utf-8").read()

uni = pd.read_csv(io.StringIO(text))  # columns: Company Name, Industry, Symbol, ...
ind = dict(zip(uni["Symbol"], uni["Industry"]))
tick = [s + ".NS" for s in ind]

px = yf.download(tick, period="2y", auto_adjust=True, progress=False, threads=True)["Close"]
px = px.dropna(axis=1, thresh=300)
px.columns = [c.replace(".NS", "") for c in px.columns]
if px.empty:
    raise SystemExit("No price data came back (Yahoo may be rate-limiting). Try again later.")

def ret(n): return px.iloc[-1] / px.iloc[-1 - n] - 1
blend = 0.4 * ret(63) + 0.2 * ret(126) + 0.2 * ret(189) + 0.2 * ret(252)
rs = (blend.rank(pct=True) * 98 + 1).round()

ma150, ma50 = px.rolling(150).mean(), px.rolling(50).mean()
rising = ma150 > ma150.shift(20)
above = px > ma150
stage2_hist = above & rising

out = []
for s in px.columns:
    p, m150, m50 = px[s].iloc[-1], ma150[s].iloc[-1], ma50[s].iloc[-1]
    if pd.isna(m150) or pd.isna(rs[s]): continue
    up, ab = bool(rising[s].iloc[-1]), bool(above[s].iloc[-1])
    stage = 2 if ab and up else 3 if ab else 4 if not up else 1
    hi, lo = px[s].iloc[-252:].max(), px[s].iloc[-252:].min()
    ext = (p / m150 - 1) * 100
    pos = (p - lo) / (hi - lo) * 100 if hi > lo else 0
    m50_up = m50 > ma50[s].iloc[-6]
    if stage == 2 and p < m50: setup = "Slipping"
    elif stage == 2 and ext > 40: setup = "Extended"
    elif stage == 2 and p >= 0.98 * hi: setup = "Breakout"
    elif stage == 2 and m50_up and 0 <= (p / m50 - 1) <= 0.03: setup = "Pullback"
    elif stage == 2 and rs[s] >= 70: setup = "Holding"
    else: setup = "Watch"
    out.append(dict(s=s, ind=ind.get(s, "-"), px=round(float(p), 2), rs=int(rs[s]), stage=stage,
                    setup=setup, ext=round(float(ext), 1), pos=round(float(pos)),
                    chg=round(float((p / px[s].iloc[-2] - 1) * 100), 2),
                    new2=bool(stage == 2 and not stage2_hist[s].iloc[-10:].all())))

json.dump(dict(asof=str(px.index[-1].date()), stocks=out), open(os.path.join(BASE, "data.json"), "w"))
print(f"{len(out)} stocks written to data.json (as of {px.index[-1].date()})")
