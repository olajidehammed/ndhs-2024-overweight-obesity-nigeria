"""Reproduce the BMI analytic denominator audit for the 2024 NDHS revision.

Run in the authorised DHS/Colab environment with pyreadstat installed:
  python audit_sample_denominator.py /path/to/NGIR8BFL.sav

The current revision reports an unweighted analytic sample of N=9,896. Its
normalized DHS weight sum is 9,691.4; these are different quantities. This
script is an optional reproducibility diagnostic, not an outstanding submission
hold. It compares recent-birth eligibility definitions; do not alter the stated
analysis population solely to make the unweighted N equal a weighted count.
"""
import sys
import pandas as pd
import pyreadstat

if len(sys.argv) != 2:
    raise SystemExit("Usage: python audit_sample_denominator.py /path/to/NGIR8BFL.sav")
path = sys.argv[1]
vars_needed = ["V445", "V213", "V013", "V208", "V222", "B19$01", "V008", "B3$01"]
df, meta = pyreadstat.read_sav(path, usecols=vars_needed, apply_value_formats=False, user_missing=True)
# Convert SPSS user-missing codes to numeric where possible; keep explicit V445 flags visible.
for c in df.columns:
    df[c] = pd.to_numeric(df[c], errors="coerce")

n = len(df)
v445 = df["V445"]
valid_bmi = v445.notna() & ~v445.isin([9998, 9999]) & v445.between(1200, 6000)
adult = df["V013"].between(2, 7)
pregnant = df["V213"].eq(1)
base = valid_bmi & adult & ~pregnant

print(f"Total women records: {n:,}")
print(f"Nonmissing V445 records incl. flags: {int(v445.notna().sum()):,}")
print(f"V445 flags 9998/9999: {int(v445.isin([9998,9999]).sum()):,}")
print(f"Valid V445 BMI 12–60 kg/m²: {int(valid_bmi.sum()):,}")
print(f"Adult women 20–49 with valid BMI: {int((valid_bmi & adult).sum()):,}")
print(f"Currently pregnant among adult valid-BMI women: {int((valid_bmi & adult & pregnant).sum()):,}")
print("\nRecent-birth eligibility comparison (official rule: V208=0 OR months since last birth >=2):")

for source in ["V222", "B19$01", "derived V008-B3$01"]:
    if source == "V222":
        months = df["V222"]
    elif source == "B19$01":
        months = df["B19$01"]
    else:
        months = df["V008"] - df["B3$01"]
    # Apply logical rule carefully: V208==0 qualifies even if months is missing.
    no_birth_5y = df["V208"].eq(0).fillna(False)
    months_ok = months.ge(2).fillna(False)
    eligible_recent = no_birth_5y | months_ok
    final = base & eligible_recent
    excluded_recent = base & ~eligible_recent
    print(f"{source}: eligible N={int(final.sum()):,}; excluded among nonpregnant adult valid-BMI women={int(excluded_recent.sum()):,}; missing months among V208>0 in base={int((base & df['V208'].gt(0) & months.isna()).sum()):,}")

# Report whether V222 and B19 eligibility differ, without choosing a preferred result.
no_birth_5y = df["V208"].eq(0).fillna(False)
elig_v222 = no_birth_5y | df["V222"].ge(2).fillna(False)
elig_b19 = no_birth_5y | df["B19$01"].ge(2).fillna(False)
print(f"Eligibility disagreements between V222 and B19$01 in base sample: {int((base & (elig_v222 != elig_b19)).sum()):,}")
print("\nReference: 2024 NDHS Final Report, Table 11.14.1, reports 9,691 women aged 20–49 for the BMI table.")
print("If neither variable reproduces the report denominator, do not assume the model is wrong or right: inspect the official recode, missing-value handling, BMI validity rules, and report denominator before changing any estimates.")
