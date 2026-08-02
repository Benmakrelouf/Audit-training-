import warnings, json
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

rng = np.random.default_rng(2026)
D = pd.read_excel("data/Donnees_Simulees_Hopitaux_Risque_Incendie.xlsx")
W = ["size", "age", "urban", "maintenance_score"]
R = {}

# ---------------------------------------------------------------- 1. profils
g = D.groupby("fire_safety_protocol")
prof = g.agg(n=("id", "size"), size_m=("size", "mean"), age_m=("age", "mean"),
             urban_m=("urban", "mean"), maint_m=("maintenance_score", "mean"),
             taux=("fire_incident", "mean"), cout=("damage_cost", "mean"))
print("=== PROFILS PAR GROUPE ===\n", prof.round(3), "\n")
R["profils"] = prof.to_dict()

smd = {}
for v in W:
    x1 = D.loc[D.fire_safety_protocol == 1, v]; x0 = D.loc[D.fire_safety_protocol == 0, v]
    smd[v] = (x1.mean() - x0.mean()) / np.sqrt((x1.var(ddof=1) + x0.var(ddof=1)) / 2)
print("SMD :", {k: round(v, 3) for k, v in smd.items()}, "\n")
R["smd"] = smd

# ---------------------------------------------------------------- 2. naif
r1n = D.loc[D.fire_safety_protocol == 1, "fire_incident"].mean()
r0n = D.loc[D.fire_safety_protocol == 0, "fire_incident"].mean()
or_n = (r1n / (1 - r1n)) / (r0n / (1 - r0n))
print(f"NAIF  r1={r1n:.4f}  r0={r0n:.4f}  RD={r1n-r0n:+.4f}  OR={or_n:.3f}\n")
R["naif"] = dict(r1=r1n, r0=r0n, rd=r1n - r0n, orr=or_n)

# ---------------------------------------------------------------- 3. predictif
idx = rng.permutation(len(D)); ntr = int(round(0.7 * len(D)))
tr, te = D.iloc[idx[:ntr]], D.iloc[idx[ntr:]]
f0 = "fire_incident ~ fire_safety_protocol + size + age + urban + maintenance_score"
mp = smf.glm(f0, data=tr, family=sm.families.Binomial()).fit()
p_te = mp.predict(te)
pred = (p_te > 0.5).astype(int)
acc = (pred.values == te.fire_incident.values).mean()
order = np.argsort(p_te.values); yv = te.fire_incident.values[order]
n1, n0 = yv.sum(), len(yv) - yv.sum()
ranks = stats.rankdata(p_te.values)
auc = (ranks[te.fire_incident.values == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
tp = int(((pred.values == 1) & (te.fire_incident.values == 1)).sum())
fp = int(((pred.values == 1) & (te.fire_incident.values == 0)).sum())
fn = int(((pred.values == 0) & (te.fire_incident.values == 1)).sum())
tn = int(((pred.values == 0) & (te.fire_incident.values == 0)).sum())
print(f"PREDICTIF (test n={len(te)})  Accuracy={acc:.4f}  AUC={auc:.4f}")
print(f"  TN={tn} FP={fp} FN={fn} TP={tp}  Sens={tp/(tp+fn):.3f}  Spec={tn/(tn+fp):.3f}\n")
R["pred"] = dict(n=len(te), acc=acc, auc=auc, tn=tn, fp=fp, fn=fn, tp=tp)

# ---------------------------------------------------------------- 4. causal
f1 = f0 + " + I(size**2) + I(age**2)"
m0 = smf.glm(f0, data=D, family=sm.families.Binomial()).fit()
m1 = smf.glm(f1, data=D, family=sm.families.Binomial()).fit()
print(f"AIC complet : lineaire={m0.aic:.2f}  quadratique={m1.aic:.2f}  delta={m1.aic-m0.aic:+.2f}")
mt0 = smf.glm(f0, data=tr, family=sm.families.Binomial()).fit()
mt1 = smf.glm(f1, data=tr, family=sm.families.Binomial()).fit()
print(f"AIC train   : lineaire={mt0.aic:.2f}  quadratique={mt1.aic:.2f}\n")
R["aic"] = dict(full0=m0.aic, full1=m1.aic, tr0=mt0.aic, tr1=mt1.aic)

ORt = pd.DataFrame({"OR": np.exp(m0.params),
                    "lo": np.exp(m0.conf_int()[0]), "hi": np.exp(m0.conf_int()[1]),
                    "p": m0.pvalues})
print("=== ODDS RATIOS (echantillon complet) ===\n", ORt.round(4), "\n")
R["OR"] = ORt.to_dict()

def gcomp(model, data, col="fire_safety_protocol"):
    d1 = data.copy(); d1[col] = 1
    d0 = data.copy(); d0[col] = 0
    return model.predict(d1).mean(), model.predict(d0).mean()

r1, r0 = gcomp(m0, D); ate = r1 - r0
r1q, r0q = gcomp(m1, D); ateq = r1q - r0q
print(f"G-COMPUTATION  E[Y(1)]={r1:.4f}  E[Y(0)]={r0:.4f}  ATE={ate:+.4f}  RR={r1/r0:.4f}")
print(f"  specification quadratique : ATE={ateq:+.4f}")

B = 2000; bs = np.empty(B)
for b in range(B):
    s = D.iloc[rng.integers(0, len(D), len(D))]
    mb = smf.glm(f0, data=s, family=sm.families.Binomial()).fit()
    a, c = gcomp(mb, s); bs[b] = a - c
lo, hi = np.percentile(bs, [2.5, 97.5])
print(f"  IC 95% bootstrap ({B} rep.) : [{lo:+.4f} ; {hi:+.4f}]\n")
R["gcomp"] = dict(r1=r1, r0=r0, ate=ate, ateq=ateq, lo=lo, hi=hi, rr=r1 / r0)

# ---------------------------------------------------------------- 5. positivite
mps = smf.glm("fire_safety_protocol ~ size + age + urban + maintenance_score",
              data=D, family=sm.families.Binomial()).fit()
D["ps"] = mps.predict(D)
q = D.groupby("fire_safety_protocol")["ps"].describe(percentiles=[.25, .5, .75])
print("=== SCORE DE PROPENSION ===\n", q.round(4), "\n")
R["ps"] = q.to_dict()

fig, ax = plt.subplots(figsize=(9, 4.6))
for v, col, lab in [(0, "#B03A2E", "Sans protocole (n = 901)"), (1, "#1B3A63", "Avec protocole (n = 299)")]:
    x = D.loc[D.fire_safety_protocol == v, "ps"]
    k = stats.gaussian_kde(x); xs = np.linspace(0, max(D.ps) * 1.05, 400)
    ax.fill_between(xs, k(xs), color=col, alpha=.38, lw=0)
    ax.plot(xs, k(xs), color=col, lw=2.2, label=lab)
ax.set_xlabel("Score de propension  P(protocole | caractéristiques de l'hôpital)", fontsize=11.5, color="#3C4A57")
ax.set_ylabel("Densité", fontsize=11.5, color="#3C4A57")
ax.legend(frameon=False, fontsize=11.5, loc="upper right")
for sp in ("top", "right"): ax.spines[sp].set_visible(False)
for sp in ("left", "bottom"): ax.spines[sp].set_color("#D6E2EF")
ax.tick_params(colors="#7A8A99", labelsize=10)
ax.grid(axis="y", color="#E8F0F9", lw=.9)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig("figures/chevauchement_positivite.png", dpi=200, transparent=True)
print("figure enregistree\n")

# ---------------------------------------------------------------- 6. IPW
w = np.where(D.fire_safety_protocol == 1, 1 / D.ps, 1 / (1 - D.ps))
t = D.fire_safety_protocol == 1
ate_ipw = (np.average(D.fire_incident[t], weights=w[t])
           - np.average(D.fire_incident[~t], weights=w[~t]))
print(f"IPW  ATE={ate_ipw:+.4f}\n")
R["ipw"] = ate_ipw

# ---------------------------------------------------------------- 7. E-value
rr = r1 / r0
rrs = 1 / rr if rr < 1 else rr
ev = rrs + np.sqrt(rrs * (rrs - 1))
rr_lo = None
# borne de confiance sur le RR par bootstrap
bsrr = np.empty(500)
for b in range(500):
    s = D.iloc[rng.integers(0, len(D), len(D))]
    mb = smf.glm(f0, data=s, family=sm.families.Binomial()).fit()
    a, c = gcomp(mb, s); bsrr[b] = a / c
rr_hi = np.percentile(bsrr, 97.5)
ev_ci = (1 / rr_hi) + np.sqrt((1 / rr_hi) * ((1 / rr_hi) - 1)) if rr_hi < 1 else 1.0
print(f"E-VALUE  RR={rr:.4f}  E-value(estimation)={ev:.2f}  E-value(borne IC, RR_hi={rr_hi:.4f})={ev_ci:.2f}\n")
R["evalue"] = dict(rr=rr, ev=ev, rr_hi=rr_hi, ev_ci=ev_ci)

# ---------------------------------------------------------------- 8. couts
mc = smf.ols("damage_cost ~ fire_safety_protocol + size + age + urban + maintenance_score", data=D).fit()
c1, c0 = gcomp(mc, D); ate_cost = c1 - c0
bsc = np.empty(1000)
for b in range(1000):
    s = D.iloc[rng.integers(0, len(D), len(D))]
    mb = smf.ols("damage_cost ~ fire_safety_protocol + size + age + urban + maintenance_score", data=s).fit()
    a, c = gcomp(mb, s); bsc[b] = a - c
clo, chi = np.percentile(bsc, [2.5, 97.5])
print(f"VOIE 1  ATE sur le cout = {ate_cost:+.0f}  IC95 [{clo:+.0f} ; {chi:+.0f}]")

cpi = D.loc[D.fire_incident == 1, "damage_cost"].mean()
nnc = int((D.fire_safety_protocol == 0).sum())
econ_et = abs(ate) * cpi
print(f"VOIE 2  cout moyen/incident = {cpi:,.0f} | par etab = {econ_et:,.0f} | total ({nnc} etab) = {econ_et*nnc:,.0f}")

inc = D[D.fire_incident == 1]
gg = inc.groupby("fire_safety_protocol")["damage_cost"].agg(["size", "mean", "std"])
tt = stats.ttest_ind(inc.loc[inc.fire_safety_protocol == 1, "damage_cost"],
                     inc.loc[inc.fire_safety_protocol == 0, "damage_cost"], equal_var=False)
print("\nGRAVITE conditionnelle aux incidents :\n", gg.round(1))
print(f"  test de Welch : t={tt.statistic:.3f}  p={tt.pvalue:.4f}")
print(f"  mediane cout/incident = {inc.damage_cost.median():,.0f}  max = {inc.damage_cost.max():,.0f}\n")
R["cout"] = dict(ate_cost=ate_cost, clo=clo, chi=chi, cpi=cpi, nnc=nnc,
                 econ_et=econ_et, econ_tot=econ_et * nnc,
                 grav_p=tt.pvalue, grav=gg.to_dict(), med=float(inc.damage_cost.median()))

json.dump(R, open("results/resultats_python.json", "w"), default=float, indent=1)
print("=== SYNTHESE ===")
print(f"{'Naif':32s} {(r1n-r0n)*100:+6.1f} pts")
print(f"{'g-computation (GLM lineaire)':32s} {ate*100:+6.1f} pts   IC95 [{lo*100:+.1f} ; {hi*100:+.1f}]")
print(f"{'g-computation (quadratique)':32s} {ateq*100:+6.1f} pts")
print(f"{'IPW':32s} {ate_ipw*100:+6.1f} pts")
