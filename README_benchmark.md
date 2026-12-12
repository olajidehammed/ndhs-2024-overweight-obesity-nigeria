# Replication of Table 2 (independent survey-based implementation)

Run replication_R.R (R) or replication_Stata.do (Stata) on NGIR8BFL.sav.

Expected results (from the custom Python implementation in the manuscript). Agreement should be
within rounding (second decimal place for RRRs; third for P-values):

| Term | Underweight aRRR (95% CI) | Overweight/obese aRRR (95% CI) | Wald P |
|---|---|---|---|
| Richest vs poorest | 0.64 (0.44–0.92) | 4.21 (2.91–6.09) | <0.001 |
| Never married vs married | 1.41 (1.11–1.80) | 0.73 (0.58–0.90) | <0.001 |
| Urban vs rural | 1.05 (0.85–1.30) | 1.11 (0.94–1.32) | 0.670 |
| Sales vs not working | 0.92 (0.76–1.12) | 1.40 (1.20–1.62) | <0.001 |
| North East vs North Central | 0.96 (0.76–1.21) | 1.08 (0.81–1.43) | 0.520 |
| Parity (continuous) | 1.01 (0.97–1.05) | 0.99 (0.96–1.02) | 0.382 |

Analytic N should be 9,896. Expect small differences in standard errors between implementations.
Report back: the N, the RRR table, and the Wald P-values, or any term that differs beyond rounding.
