"""Generate all figures and key numbers for the asteroid-mining research paper.

All economic inputs are illustrative scenario parameters or public list-price
approximations, documented inline. Run: python figures.py
Outputs: figures/*.pdf and numbers.json
"""
import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.dpi": 150,
})
NAVY = "#1f3a5f"
TEAL = "#2a9d8f"
ORANGE = "#e76f51"
GREY = "#6c757d"
GOLD = "#e9c46a"

numbers = {}

# ---------------------------------------------------------------- Figure 1
# Approximate cost to LEO per kg = list price / claimed LEO capacity (expendable).
# Shuttle value is the commonly cited NASA order-of-magnitude figure.
launch = [
    ("Space Shuttle\n(1981)", 1981, 54500),
    ("Delta IV Heavy\n(2004)", 2004, 12000),
    ("Falcon 9\n(2010)", 2010, 2720),
    ("Falcon Heavy\n(2019)", 2019, 1520),
]
fig, ax = plt.subplots(figsize=(6.2, 3.4))
years = [l[1] for l in launch]
costs = [l[2] for l in launch]
ax.semilogy(years, costs, "-o", color=NAVY, lw=1.6, ms=6)
for name, y, c in launch:
    ax.annotate(f"{name}\n≈ ${c:,}/kg", (y, c), textcoords="offset points",
                xytext=(6, 6), fontsize=7.5)
ax.set_xlabel("Year of introduction")
ax.set_ylabel("Cost to LEO, USD/kg (log scale)")
ax.set_xlim(1975, 2024)
ax.set_ylim(800, 150000)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_launch_cost.pdf"))
plt.close(fig)
numbers["launch_decline_factor"] = round(54500 / 1520, 1)

# ---------------------------------------------------------------- Figure 2
# Break-even: annualised mission cost spread over delivered propellant mass.
def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)

r, n = 0.10, 10
ann = crf(r, n)
M = np.logspace(1, 4.3, 300)  # tonnes per year, 10 to ~20,000
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for C, col in [(0.5e9, TEAL), (1.0e9, NAVY), (2.0e9, ORANGE)]:
    cost_per_kg = C * ann / (M * 1000)
    ax.loglog(M, cost_per_kg, color=col, lw=1.8,
              label=f"Mission cost ${C/1e9:.1f} B")
ax.axhline(2720, color=GREY, ls="--", lw=1)
ax.text(11, 2900, "Falcon 9 list ≈ $2,720/kg", fontsize=7.5, color=GREY)
ax.axhline(1520, color=GREY, ls=":", lw=1)
ax.text(11, 1650, "Falcon Heavy list ≈ $1,520/kg", fontsize=7.5, color=GREY)
ax.set_xlabel("Delivered propellant per year (t, log scale)")
ax.set_ylabel("Annualised cost per kg delivered (USD/kg)")
ax.legend(frameon=False, fontsize=8, loc="upper right")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_breakeven.pdf"))
plt.close(fig)
numbers["crf_10y_10pct"] = round(ann, 4)
numbers["breakeven_t_per_yr_1B_vs_F9"] = round(1e9 * ann / 2720 / 1000, 1)
numbers["breakeven_t_per_yr_1B_vs_FH"] = round(1e9 * ann / 1520 / 1000, 1)

# ---------------------------------------------------------------- NPV model
# Illustrative Psyche-class metal venture (not a forecast).
BASE = dict(
    capex=1.2,       # USD bn, spent in year 0 (lognormal median in MC)
    rev=0.5,         # USD bn/yr recovered-metal revenue at steady state
    opex_share=0.35,  # opex as share of revenue
    r=0.12,          # discount rate
    start=4,         # first operating year
    years=10,        # operating years
)


def npv(capex, rev, opex_share, r, start, years, recog=1.0, retain=0.25):
    """Deterministic NPV in USD bn. recog: share of revenue retained if title
    is recognised (1.0) or contested (retain)."""
    cf = 0.0
    for t in range(start, start + years):
        cf += rev * recog * (1 - opex_share) / (1 + r) ** t
    return -capex + cf


base_npv = npv(**{k: BASE[k] for k in BASE})
numbers["base_npv_bn"] = round(base_npv, 3)

# Tornado: low/high for each parameter
tornado_params = [
    ("Metal revenue (±40%)", "rev", 0.3, 0.7),
    ("Discount rate (±3 pp)", "r", 0.15, 0.09),
    ("Capex (±30%)", "capex", 1.56, 0.84),
    ("Operating opex share (±10 pp)", "opex_share", 0.45, 0.25),
    ("Operating life (8 vs 12 yrs)", "years", 8, 12),
]
rows = []
for label, key, lo, hi in tornado_params:
    p_lo = dict(BASE); p_lo[key] = lo
    p_hi = dict(BASE); p_hi[key] = hi
    rows.append((label, npv(**p_lo), npv(**p_hi)))
rows.sort(key=lambda x: abs(x[2] - x[1]))

# Legal title recognition: share of revenue retained if contested, as a
# separate tornado-style row computed via recog.
legal_lo = npv(**BASE, recog=0.25)
legal_hi = base_npv
rows.append(("Title contested (25% retained)", legal_lo, legal_hi))
rows.sort(key=lambda x: abs(x[2] - x[1]))
numbers["tornado"] = [[a, round(b, 3), round(c, 3)] for a, b, c in rows]

fig, ax = plt.subplots(figsize=(6.2, 3.2))
for i, (label, lo, hi) in enumerate(rows):
    ax.barh(i, lo - base_npv, left=base_npv, color=ORANGE, alpha=0.85)
    ax.barh(i, hi - base_npv, left=base_npv, color=TEAL, alpha=0.85)
ax.axvline(base_npv, color="black", lw=0.8)
ax.axvline(0, color=GREY, ls="--", lw=0.8)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r_[0] for r_ in rows], fontsize=8)
ax.set_xlabel(f"NPV, USD bn (base case = {base_npv:.2f}, dashed line = 0)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_tornado.pdf"))
plt.close(fig)

# Monte Carlo under three legal-certainty regimes
rng = np.random.default_rng(2026)
N = 20000
scen = {"Low certainty": 0.40, "Medium certainty": 0.75, "High certainty": 0.95}
mc = {}
for name, p in scen.items():
    capex = rng.lognormal(np.log(1.2), 0.25, N)
    rev = rng.triangular(0.2, 0.5, 1.2, N)
    opex = rng.triangular(0.25, 0.35, 0.50, N)
    rr = rng.triangular(0.08, 0.12, 0.18, N)
    recognised = rng.random(N) < p
    recog = np.where(recognised, 1.0, 0.25)
    vals = np.empty(N)
    # vectorised NPV
    t = np.arange(4, 14)
    disc = 1.0 / (1 + rr[:, None]) ** t[None, :]
    cf = (rev[:, None] * recog[:, None] * (1 - opex[:, None]) * disc).sum(axis=1)
    vals = -capex + cf
    mc[name] = vals
numbers["mc"] = {}
for name, vals in mc.items():
    numbers["mc"][name] = {
        "p_neg": round(float((vals < 0).mean()), 3),
        "median": round(float(np.median(vals)), 3),
        "p5": round(float(np.percentile(vals, 5)), 3),
        "p95": round(float(np.percentile(vals, 95)), 3),
    }

fig, ax = plt.subplots(figsize=(6.2, 3.4))
colors = [ORANGE, GOLD, TEAL]
bins = np.linspace(-1.5, 3.5, 90)
for (name, vals), col in zip(mc.items(), colors):
    ax.hist(vals, bins=bins, histtype="stepfilled", alpha=0.45, color=col,
            density=True, label=f"{name} (P(NPV<0) = {(vals<0).mean():.0%})")
ax.axvline(0, color="black", lw=0.8)
ax.set_xlabel("NPV, USD bn")
ax.set_ylabel("Probability density")
ax.legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_mc_npv.pdf"))
plt.close(fig)

# Cost-of-capital view: required discount premium to make NPV zero vs title prob
ps = np.linspace(0.2, 1.0, 40)
req_r = []
for p in ps:
    lo, hi = 0.0, 0.8
    for _ in range(60):
        mid = (lo + hi) / 2
        # expected NPV at discount mid with title-probability weighting
        e = p * npv(**BASE, recog=1.0) + (1 - p) * npv(**BASE, recog=0.25)
        # recompute with discount mid
        cfp = lambda rr_, recog: npv(BASE["capex"], BASE["rev"], BASE["opex_share"], rr_,
                                     BASE["start"], BASE["years"], recog=recog)
        e = p * cfp(mid, 1.0) + (1 - p) * cfp(mid, 0.25)
        if e > 0:
            lo = mid
        else:
            hi = mid
    req_r.append(lo)
req_r = np.array(req_r)
fig, ax = plt.subplots(figsize=(6.2, 3.2))
ax.plot(ps, req_r * 100, color=NAVY, lw=2)
ax.fill_between(ps, 12, req_r * 100, where=req_r * 100 > 12, alpha=0.15, color=ORANGE)
ax.axhline(12, color=GREY, ls="--", lw=1)
ax.text(0.22, 12.4, "base-case discount rate 12%", fontsize=7.5, color=GREY)
ax.set_xlabel("Probability that title to recovered metal is recognised, p")
ax.set_ylabel("Break-even discount rate (%)")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_breakeven_rate.pdf"))
plt.close(fig)
numbers["breakeven_rate_at_p"] = {
    "0.40": round(float(np.interp(0.40, ps, req_r)) * 100, 2),
    "0.75": round(float(np.interp(0.75, ps, req_r)) * 100, 2),
    "0.95": round(float(np.interp(0.95, ps, req_r)) * 100, 2),
}

# ---------------------------------------------------------------- Figure 5
# Analyst coding of national regimes (0 = absent, 1 = partial/implicit, 2 = explicit)
countries = ["United States\n(2015)", "Luxembourg\n(2017)", "UAE\n(2019)", "Japan\n(2021)"]
criteria = [
    "Explicit right to\nrecovered resources",
    "Licensing /\nauthorisation regime",
    "Explicit claim of\nconsistency with OST Art. II",
    "Scope covers asteroids\nexplicitly",
]
scores = np.array([
    [2, 2, 2, 2],
    [2, 2, 2, 2],
    [1, 2, 2, 1],
    [2, 2, 2, 2],
])
scores = scores.T  # rows: countries, cols: criteria
scores = np.array([
    [2, 2, 2, 2],  # US
    [2, 2, 2, 2],  # LU
    [1, 2, 2, 1],  # UAE
    [2, 2, 2, 2],  # JP
])
fig, ax = plt.subplots(figsize=(6.4, 3.0))
im = ax.imshow(scores, cmap="YlGnBu", vmin=0, vmax=2, aspect="auto")
ax.set_xticks(range(len(criteria)))
ax.set_xticklabels(criteria, fontsize=7)
ax.set_yticks(range(len(countries)))
ax.set_yticklabels(countries, fontsize=8)
ax.grid(False)
for i in range(scores.shape[0]):
    for j in range(scores.shape[1]):
        ax.text(j, i, ["Absent", "Partial", "Explicit"][scores[i, j]],
                ha="center", va="center", fontsize=7.5,
                color="white" if scores[i, j] == 2 else "black")
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig_legal_heatmap.pdf"))
plt.close(fig)

with open(os.path.join(HERE, "numbers.json"), "w", encoding="utf-8") as f:
    json.dump(numbers, f, indent=2, ensure_ascii=False)
print(json.dumps(numbers, indent=2, ensure_ascii=False))
