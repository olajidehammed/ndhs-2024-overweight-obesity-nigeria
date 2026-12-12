# Analysis code accompanying the manuscript: “Sociodemographic and Socioeconomic Factors Associated with Underweight and Overweight/Obesity Among Nigerian Women Aged 20–49: A Cross-Sectional Multinomial Analysis of the 2024 Nigeria Demographic and Health Survey”

Companion code for the manuscript "Sociodemographic and Socioeconomic Factors Associated with Underweight and Overweight/Obesity Among Nigerian Women Aged 20–49: A Cross-Sectional Multinomial Analysis of the 2024 Nigeria Demographic and Health Survey".

## Analytic sample denominator
The final analytic sample contains **9,896 unweighted records** under the eligibility rule documented below. For these eligible records, the sum of the original DHS women's weights (V005 / 1,000,000) is **9,691.4**, which rounds to 9,691 and aligns numerically with the count reported in Table 11.14.1 of the 2024 NDHS Final Report. The unweighted analytic record count and the sum of normalized survey weights are different quantities. Retain N = 9,896 as the number of records analysed; do not remove otherwise eligible records merely to force the unweighted sample size to equal 9,691. The diagnostic script `audit_sample_denominator.py` is included for reproducibility, not as an outstanding submission hold.

## Data
The code uses the 2024 Nigeria Demographic and Health Survey individual recode file (NGIR8BFL.sav). The data are NOT included. Obtain them from the DHS Program (https://dhsprogram.com) after free registration and acceptance of the data-use agreement, then place NGIR8BFL.sav in the working folder.

## Requirements
- Python 3.9 or later: numpy, scipy, pandas, matplotlib, and pyreadstat where available (see requirements.txt).
- R 4.x (optional, for the independent replication): haven, dplyr, survey, VGAM, svyVGAM.
- Stata 14 or later (optional): see replication/replication_Stata.do.

## Run order
Run the commands from the root of this package folder after placing `NGIR8BFL.sav` there.
1. `python code/complete_statistical_analysis.py NGIR8BFL.sav` — full analysis: sample flow, eligibility checks, weighted prevalence with design-based 95% CIs, Table 1, the joint multinomial model with category-specific Wald tests and Holm-adjusted sensitivity P-values, crude estimates, four-category model, categorical-parity sensitivity with joint Wald tests, VIF and GVIF. Writes to `results/`, including the full-precision `python_model_coefficients_unrounded.csv` file used for software comparison.
2. In R, from this same package root, run `source("replication/replication_R.R")` (or `Rscript replication/replication_R.R` from a terminal). Install `haven`, `dplyr`, `survey`, `VGAM`, and `svyVGAM` first if needed. The script writes estimates, model and Wald comparisons, sample flow, package versions, and session information to `replication_output/`.
3. `replication/replication_Stata.do` is an optional further replication with `svy: mlogit`; it requires the data in Stata `.dta` format and has not been run for this revision.

## Method summary
- Sample: women aged 20–49 with valid BMI (12–60 kg/m²), excluding currently pregnant women (V213 = 1) and applying the DHS standard recent-birth rule: V208 = 0 or age of the most recent child is at least 2 months (B19$01, or V008 − B3$01 where B19 is unavailable). Analytic N = 9,896.
- Outcome: BMI category (WHO adult cut-offs); normal weight is the reference.
- Model: joint multinomial logistic regression, estimated by maximum likelihood, with survey-design-based (Taylor-linearised) variance accounting for sampling weights (V005), primary sampling units (V021) and strata (V022).
- Wald tests compare each category-specific underweight coefficient with the corresponding overweight/obese coefficient.

## Outputs (results/)
- `results_all.txt`: complete log of the Python analysis.
- `table2_prevalence.csv`, `table2_main_model.csv`, `python_model_coefficients_unrounded.csv`, `crude_estimates.csv`, and `four_category_*.csv`.

## Notes
- The custom estimator has a simulation-based validation described in Additional File 2. On 22 October 2026, the independent R `svyVGAM` replication was run in the user's R 4.6.1 environment. The audit compared 50 non-intercept outcome-specific coefficient rows and 25 category-specific Wald contrasts, with no missing or duplicate mappings. Maximum absolute R-versus-Python differences were: beta 7.58e-08, SE 3.5034e-05, RRR 3.35e-08, lower CI 2.2008e-05, upper CI 4.1813e-05, coefficient P 3.5526e-05, and Wald P 2.4232e-05. This supports close numerical concordance, not exact equality. The patched R script reads V445 separately with `user_na=TRUE` for sample-flow counts only, because haven's default import converts SPSS user-defined missings to NA; the analytic model import remains unchanged. The patched flow audit was run and passed: 14,457 V445 records including 296 flagged values, 465 eligible women without a V445 record, 14,161 valid BMI records, and final analytic N=9,896.
- The expected unweighted analytic sample size under the stated rule is N = 9,896. The pipeline reports sample-flow diagnostics. If a fresh run gives a different N or materially different estimates, stop and reconcile sample construction and all manuscript tables before using any results.
- V005 is divided by 1,000,000 for numerical convenience and multiplied by a constant so the sum is N. Constant scaling leaves weighted proportions and Taylor-linearised variance unchanged. The DHS final report’s BMI table reports tabulated counts that are not the same thing as the unweighted analytic N.

## Availability and reproducibility
This code package is supplied as an additional file with the manuscript. The DHS microdata are not included and must be obtained separately under the DHS Program data-use agreement. When run with the authorised DHS microdata, the R replication script writes row-level R-versus-Python comparison tables, sample-flow output, and a session log. The completed 22 October 2026 comparison is summarised above; users can regenerate the row-level outputs in their own authorised environment.

## Licence
No open-source licence is asserted in this supplementary package.


## Occupation-code note (updated 21 October 2026)

The final eligible sample contains 9,896 women. Six respondents have DHS occupation code V717=96 (labelled “Other”); their BMI distribution is four normal-weight, two underweight, and zero overweight/obesity. The primary model preserves these records by pooling V717=96 with the residual occupation group (V717 codes 7, 8, 9), which must be described as “Services/manual/other” in manuscript tables and text. A separate six-person occupation category is not estimated. The R script now maps this category explicitly and stops if an unexpected V717 code appears.

Use `replication/replication_R.R` for the independent R check. The abbreviated inline R code used in chat is not the validation script and previously dropped the six code-96 records. The full packaged-script coefficient and Wald comparisons completed successfully for N=9,896. The patched V445 flow-accounting check also passed against the expected counts (14,457 records including 296 flags and 465 eligible women without a V445 record). The script writes row-level comparison CSVs and run logs to `replication_output/` when executed with authorised DHS microdata.
