"""
Complete statistical analysis for:
"Sociodemographic and Socioeconomic Factors Associated with Underweight and Overweight/Obesity Among Nigerian Women Aged 20–49: A Cross-Sectional Multinomial Analysis of the 2024 Nigeria Demographic and Health Survey"

Covers: sample flow and exclusions; missing-covariate and strata checks; weight-rescaling check;
prevalence with design-based 95% CIs; Table 1; joint multinomial model (Table 2) with
category-specific Wald tests and Holm-adjusted sensitivity P-values; crude estimates; four-category
model; categorical-parity sensitivity with joint Wald tests; VIF and GVIF; pregnancy-only sensitivity.

Input : NGIR8BFL.sav (2024 NDHS individual recode). Path given as argument.
Output: results/ folder with text and CSV files.
Requires: numpy, scipy, pandas (sav_reader.py and multinomial_logit.py included).
"""
import sys, os, json
import numpy as np, pandas as pd
from scipy import stats
from sav_reader import SavReader
from multinomial_logit import multinomial_logit_full_design, or_table, wald_discordance_test

SAV = sys.argv[1] if len(sys.argv) > 1 else "NGIR8BFL.sav"
OUT = "results"; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "results_all.txt"), "w", encoding="utf-8")
def say(*a):
    s = " ".join(str(x) for x in a); print(s); LOG.write(s + "\n")

# ---------------------------------------------------------------- 1. data and sample flow
WANT = ['V005','V021','V022','V445','V213','V222','V013','V025','V106','V190','V501',
        'V024','V717','V201','V208','V008','B3$01','B19$01']
reader = SavReader(SAV)
available = set(reader.var_names())
WANT = [v for v in WANT if v in available]
rows = list(reader.iter_rows(WANT))
reader.close()
df = pd.DataFrame(rows).astype(float)
if 'V208' not in df.columns:
    raise RuntimeError('V208 is required to apply the DHS standard recent-birth rule.')
if 'B19$01' in df.columns and df['B19$01'].notna().sum() > 0 and df['B19$01'].dropna().nunique() > 1:
    df['child_age_months'] = df['B19$01']
elif {'V008', 'B3$01'}.issubset(df.columns):
    df['child_age_months'] = df['V008'] - df['B3$01']
else:
    raise RuntimeError('Could not derive age of most recent child (need B19$01 or V008 and B3$01).')
df['bmi'] = df['V445'] / 100
say("== 1. SAMPLE FLOW ==")
say("Women enumerated (15-49):", len(df))
has_v445 = df['V445'].notna()
say("V445 record present (includes nonmeasurement flags):", int(has_v445.sum()))
# The published 2024 NDHS report identifies 14,922 women eligible for anthropometry.
# The IR file itself cannot distinguish by-design nonselection from eligible nonresponse
# among women with a missing V445 value; those counts are reconciled using the report.
N_ANTHRO_ELIGIBLE_REPORT = 14922
say("Eligible for anthropometry (2024 NDHS report):", N_ANTHRO_ELIGIBLE_REPORT)
say("Not selected for anthropometry by design (report-based):", len(df) - N_ANTHRO_ELIGIBLE_REPORT)
say("Eligible but without a V445 record (report minus observed records):", N_ANTHRO_ELIGIBLE_REPORT - int(has_v445.sum()))
flag = has_v445 & df['V445'].isin([9998, 9999])
say("Flagged / not measured (codes 9998, 9999):", int(flag.sum()))
valid = has_v445 & ~df['V445'].isin([9998, 9999]) & df.bmi.between(12, 60)
say("Valid BMI 12-60 (15-49):", int(valid.sum()))
say("Outside 12-60 after flags removed:", int((has_v445 & ~df['V445'].isin([9998,9999]) & ~df.bmi.between(12,60)).sum()))
adol = valid & (df.V013 == 1)
say("Aged 15-19 excluded:", int(adol.sum()))
a20 = valid & df.V013.between(2, 7)
say("Aged 20-49 valid BMI:", int(a20.sum()))
preg = a20 & (df.V213 == 1)
recent_birth_eligible = (df['V208'].eq(0) | df['child_age_months'].ge(2)).fillna(False)
rec = a20 & (df.V213 != 1) & ~recent_birth_eligible
say("Currently pregnant (V213=1):", int(preg.sum()))
say("Excluded under DHS recent-birth rule, not pregnant:", int(rec.sum()))
A = df[a20 & (df.V213 != 1) & recent_birth_eligible].copy()
N = len(A)
say("ANALYTIC SAMPLE N:", N)
say("Pregnancy-only rule (sensitivity) N:", int((a20 & (df.V213 != 1)).sum()))

# ---------------------------------------------------------------- 2. checks
say("\n== 2. CHECKS ==")
say("Missing values in covariates (V013,V025,V106,V190,V024,V717,V501,V201):",
    int(A[['V013','V025','V106','V190','V024','V717','V501','V201']].isna().sum().sum()))
say("Clusters in analytic sample:", A.V021.nunique(), " Strata:", A.V022.nunique())
A['w'] = A.V005 / 1e6; A['w'] = A.w * (N / A.w.sum())
p_raw = (A.V005 * (A.bmi < 18.5)).sum() / A.V005.sum()
p_res = (A.w * (A.bmi < 18.5)).sum() / A.w.sum()
say(f"Weighted underweight, raw V005 vs rescaled: {p_raw*100:.4f} vs {p_res*100:.4f}")
A['Cl'] = A.V021.astype(int); A['St'] = A.V022.astype(int)

# ---------------------------------------------------------------- 3. derived variables
A['UW'] = (A.bmi < 18.5).astype(float)
A['OW'] = ((A.bmi >= 25) & (A.bmi < 30)).astype(float)
A['OB'] = (A.bmi >= 30).astype(float)
A['OWOB'] = (A.bmi >= 25).astype(float)
if (A.V717 == 96).any():
    say("V717=96 BMI counts (Underweight, Normal, Overweight/obesity):",
        int(A.loc[(A.V717 == 96) & (A.bmi < 18.5)].shape[0]),
        int(A.loc[(A.V717 == 96) & (A.bmi >= 18.5) & (A.bmi < 25)].shape[0]),
        int(A.loc[(A.V717 == 96) & (A.bmi >= 25)].shape[0]))
A['Age'] = A.V013.map({2:'20-24',3:'25-29',4:'30-34',5:'35-39',6:'40-44',7:'45-49'})
A['Res'] = A.V025.map({1:'Urban', 2:'Rural'})
A['Edu'] = A.V106.map({0:'No education',1:'Primary',2:'Secondary',3:'Higher'})
A['Wealth'] = A.V190.map({1:'Poorest',2:'Poorer',3:'Middle',4:'Richer',5:'Richest'})
A['Reg'] = A.V024.map({1:'North Central',2:'North East',3:'North West',4:'South East',5:'South South',6:'South West'})
# DHS V717=96 is labelled 'Other'. Only six eligible respondents have this code;
# to preserve N=9,896 and avoid a separate six-person category, it is pooled with
# the residual occupation group, labelled Services/manual/other in the documentation.
A['Occ'] = A.V717.map({0:'Not working',1:'Professional/clerical',2:'Professional/clerical',3:'Sales',4:'Agricultural',7:'Services/manual/other',8:'Services/manual/other',9:'Services/manual/other',96:'Services/manual/other'})
say("V717=96 ('Other') records retained in the analysis and grouped as Services/manual/other:", int((A.V717 == 96).sum()))
A['Mar'] = A.V501.map({0:'Never',1:'Married',2:'Other',3:'Other',4:'Other',5:'Other'})
A['Par'] = A.V201
D = {
 'Urban': A.Res.eq('Urban'),
 'Age_25_29': A.Age.eq('25-29'), 'Age_30_34': A.Age.eq('30-34'), 'Age_35_39': A.Age.eq('35-39'),
 'Age_40_44': A.Age.eq('40-44'), 'Age_45_49': A.Age.eq('45-49'),
 'Edu_Primary': A.Edu.eq('Primary'), 'Edu_Secondary': A.Edu.eq('Secondary'), 'Edu_Higher': A.Edu.eq('Higher'),
 'Wealth_Poorer': A.Wealth.eq('Poorer'), 'Wealth_Middle': A.Wealth.eq('Middle'),
 'Wealth_Richer': A.Wealth.eq('Richer'), 'Wealth_Richest': A.Wealth.eq('Richest'),
 'Region_North_East': A.Reg.eq('North East'), 'Region_North_West': A.Reg.eq('North West'),
 'Region_South_East': A.Reg.eq('South East'), 'Region_South_South': A.Reg.eq('South South'),
 'Region_South_West': A.Reg.eq('South West'),
 'Occ_Professional': A.Occ.eq('Professional/clerical'), 'Occ_Sales': A.Occ.eq('Sales'),
 'Occ_Agricultural': A.Occ.eq('Agricultural'), 'Occ_Services': A.Occ.eq('Services/manual/other'),
 'Marital_Never': A.Mar.eq('Never'), 'Marital_Other': A.Mar.eq('Other'),
 'Parity': A.Par,
 'P12': A.Par.between(1, 2), 'P34': A.Par.between(3, 4), 'P5': A.Par >= 5,
}
for k, v in D.items(): A[k] = v.astype(float)
PRED = ['Age_25_29','Age_30_34','Age_35_39','Age_40_44','Age_45_49','Urban',
        'Edu_Primary','Edu_Secondary','Edu_Higher','Wealth_Poorer','Wealth_Middle','Wealth_Richer',
        'Wealth_Richest','Region_North_East','Region_North_West','Region_South_East','Region_South_South',
        'Region_South_West','Occ_Professional','Occ_Sales','Occ_Agricultural','Occ_Services',
        'Parity','Marital_Never','Marital_Other']
PAR_CAT = [p for p in PRED if p != 'Parity'] + ['P12','P34','P5']
GROUPS = {'Age':PRED[0:5], 'Residence':['Urban'], 'Education':PRED[6:9], 'Wealth':PRED[9:13],
          'Region':PRED[13:18], 'Occupation':PRED[18:22], 'Marital':['Marital_Never','Marital_Other'],
          'Parity':['Parity']}

def fit(preds, ycols, data=A):
    X = np.column_stack([np.ones(len(data))] + [data[p].values for p in preds])
    Y = np.column_stack([data[y].values for y in ycols])
    B, C, *_ = multinomial_logit_full_design(X, Y, data.w.values, data.Cl.values, data.St.values)
    return B, C, ['Intercept'] + preds

# ---------------------------------------------------------------- 4. prevalence with design CIs
def prev(y, mask=None):
    s = A if mask is None else A[mask]
    w = s.w.values; yy = s[y].values
    p = (w * yy).sum() / w.sum()
    z = s.assign(z=w * (yy - p) / w.sum()).groupby(['St','Cl']).z.sum().reset_index()
    var = 0.0
    for _, g in z.groupby('St'):
        zz = g.z.values; nh = len(zz)
        if nh > 1: var += nh / (nh - 1) * ((zz - zz.mean())**2).sum()
    se = np.sqrt(var)
    return p*100, (p-1.96*se)*100, (p+1.96*se)*100
say("\n== 3. PREVALENCE (weighted, design-based 95% CI) ==")
for y, lab in [('UW','Underweight'),('OW','Overweight'),('OB','Obesity'),('OWOB','Overweight/obese')]:
    m = prev(y); say(f"{lab:20s} {m[0]:.2f} ({m[1]:.2f}-{m[2]:.2f})")
strat_rows = []
for var in ['Res','Edu','Wealth','Age']:
    for lvl in sorted(A[var].dropna().unique()):
        msk = A[var] == lvl
        o = prev('OWOB', msk); u = prev('UW', msk)
        strat_rows.append([var, lvl, int(msk.sum()), o[0], o[1], o[2], u[0], u[1], u[2]])
pd.DataFrame(strat_rows, columns=['var','level','n','OWOB','OWOB_lo','OWOB_hi','UW','UW_lo','UW_hi']
             ).to_csv(os.path.join(OUT,'table2_prevalence.csv'), index=False)

# ---------------------------------------------------------------- 5. Table 1
say("\n== 4. TABLE 1 (weighted %) ==")
def wt(col):
    g = A.groupby(col).w.sum(); return (g / g.sum() * 100).round(2), A[col].value_counts()
for col in ['Age','Res','Edu','Wealth','Reg','Occ','Mar']:
    pct, n = wt(col); say(col, pd.DataFrame({'n':n,'wpct':pct}).to_string())
A['BMIcat'] = pd.cut(A.bmi, [0,18.5,25,30,1000], right=False,
                     labels=['Underweight','Normal','Overweight','Obese'])
pct, n = wt('BMIcat'); say('BMIcat', pd.DataFrame({'n':n,'wpct':pct}).to_string())

# ---------------------------------------------------------------- 6. main joint model + Wald
say("\n== 5. MAIN JOINT MULTINOMIAL MODEL (Table 2) ==")
B, C, names = fit(PRED, ['UW','OWOB'])
k = len(names)
tu = or_table(B[0], C[0:k,0:k], names); to = or_table(B[1], C[k:2*k,k:2*k], names)
W = wald_discordance_test(B[0], B[1], C, k)
rows = []
for i in range(1, k):
    rows.append([names[i], tu.iloc[i].OR, tu.iloc[i].CI_low, tu.iloc[i].CI_high, tu.iloc[i].p,
                 to.iloc[i].OR, to.iloc[i].CI_low, to.iloc[i].CI_high, to.iloc[i].p, W[i][3]])
t3 = pd.DataFrame(rows, columns=['term','UW_RRR','UW_lo','UW_hi','UW_p','OWOB_RRR','OWOB_lo','OWOB_hi','OWOB_p','Wald_p'])
# Holm adjustment across the 25 Wald contrasts (sensitivity for multiplicity)
pw = t3.Wald_p.values; order = np.argsort(pw); m = len(pw)
holm = np.empty(m); run = 0
for rank, idx in enumerate(order):
    run = max(run, (m - rank) * pw[idx]); holm[idx] = min(1, run)
t3['Wald_p_Holm'] = holm
t3.to_csv(os.path.join(OUT,'table2_main_model.csv'), index=False)
# Machine-readable full-precision coefficient table for independent software comparison.
raw_coef_rows = []
for i in range(1, k):
    for eq, outcome in [(0, 'Underweight'), (1, 'Overweight/obese')]:
        beta = float(B[eq][i])
        cov_idx = eq * k + i
        se = float(np.sqrt(C[cov_idx, cov_idx]))
        zval = beta / se if se > 0 else np.nan
        pval = float(2 * stats.norm.sf(abs(zval))) if np.isfinite(zval) else np.nan
        raw_coef_rows.append({
            'term': names[i], 'outcome': outcome, 'beta': beta, 'SE': se,
            'RRR': float(np.exp(beta)), 'CI_low': float(np.exp(beta - 1.96 * se)),
            'CI_high': float(np.exp(beta + 1.96 * se)), 'P': pval
        })
pd.DataFrame(raw_coef_rows).to_csv(os.path.join(OUT, 'python_model_coefficients_unrounded.csv'), index=False)
say('Full-precision model coefficients written to python_model_coefficients_unrounded.csv')
say(t3.round(4).to_string(index=False))
say(f"Number of Wald contrasts: {m}; Holm-adjusted significant at 0.05: {(holm<0.05).sum()}")

# ---------------------------------------------------------------- 7. crude estimates
say("\n== 6. CRUDE (UNIVARIABLE) ESTIMATES ==")
crude = []
for g, ps in GROUPS.items():
    Bc, Cc, nc = fit(ps, ['UW','OWOB']); kc = len(nc)
    cu = or_table(Bc[0], Cc[0:kc,0:kc], nc); co = or_table(Bc[1], Cc[kc:2*kc,kc:2*kc], nc)
    for i in range(1, kc):
        crude.append([g, nc[i], cu.iloc[i].OR, cu.iloc[i].CI_low, cu.iloc[i].CI_high,
                      co.iloc[i].OR, co.iloc[i].CI_low, co.iloc[i].CI_high])
pd.DataFrame(crude, columns=['group','term','UW_RRR','UW_lo','UW_hi','OWOB_RRR','OWOB_lo','OWOB_hi']
             ).to_csv(os.path.join(OUT,'crude_estimates.csv'), index=False)
say(f"{len(crude)} crude contrasts written to crude_estimates.csv")

# ---------------------------------------------------------------- 8. four-category model
say("\n== 7. FOUR-CATEGORY MODEL ==")
X4 = np.column_stack([np.ones(N)] + [A[p].values for p in PRED])
Y4 = np.column_stack([A.UW.values, A.OW.values, A.OB.values])
B4, C4, *_ = multinomial_logit_full_design(X4, Y4, A.w.values, A.Cl.values, A.St.values)
k4 = len(PRED) + 1
for j, lab in enumerate(['Underweight','Overweight','Obese']):
    t = or_table(B4[j], C4[j*k4:(j+1)*k4, j*k4:(j+1)*k4], ['Intercept'] + PRED)
    t.to_csv(os.path.join(OUT, f'four_category_{lab.lower()}.csv'), index=False)
    say(lab, "written")

# ---------------------------------------------------------------- 9. categorical parity + joint Wald
say("\n== 8. CATEGORICAL PARITY SENSITIVITY ==")
Bp, Cp, nP = fit(PAR_CAT, ['UW','OWOB']); kp = len(nP)
idx = [nP.index(x) for x in ['P12','P34','P5']]
def jw(j):
    b = Bp[j][idx]; V = np.array([[Cp[j*kp+a, j*kp+c] for c in idx] for a in idx])
    st = float(b @ np.linalg.solve(V, b)); return st, 1 - stats.chi2.cdf(st, 3)
for j, lab in [(0,'Underweight'),(1,'Overweight/obese')]:
    st, p = jw(j); say(f"{lab}: joint Wald chi2(3) = {st:.2f}, P = {p:.3f}")
    t = or_table(Bp[j], Cp[j*kp:(j+1)*kp, j*kp:(j+1)*kp], nP)
    say(t[t.Variable.str.startswith('P')].round(3).to_string(index=False))

# ---------------------------------------------------------------- 10. VIF and GVIF
say("\n== 9. VIF AND GVIF ==")
Xd = A[PRED].values
R = np.corrcoef(Xd, rowvar=False)
def gvif(group):
    gi = [PRED.index(p) for p in group]; oi = [i for i in range(len(PRED)) if i not in gi]
    return np.linalg.det(R[np.ix_(gi,gi)]) * np.linalg.det(R[np.ix_(oi,oi)]) / np.linalg.det(R)
def vif_with_intercept(j):
    y = Xd[:, j]; X = np.column_stack([np.ones(len(Xd)), np.delete(Xd, j, axis=1)])
    beta = np.linalg.lstsq(X, y, rcond=None)[0]; res = y - X @ beta
    return 1 / (1 - (1 - (res**2).sum() / ((y - y.mean())**2).sum()))
vif = {PRED[j]: vif_with_intercept(j) for j in range(len(PRED))}
say("Max per-term VIF:", round(max(vif.values()), 2), "(", max(vif, key=vif.get), ")")
for g, ps in [('Age',GROUPS['Age']),('Education',GROUPS['Education']),('Wealth',GROUPS['Wealth']),
              ('Region',GROUPS['Region']),('Occupation',GROUPS['Occupation'])]:
    say(f"GVIF^(1/2df) {g}: {gvif(ps)**(1/(2*len(ps))):.3f}")

say("\nDone. Outputs in:", OUT)
LOG.close()
