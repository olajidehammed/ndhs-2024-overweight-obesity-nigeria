# Occupation coding note — NDHS 2024 analysis

The original DHS V717 field contains six eligible records coded 96 and labelled “Other”. Their BMI distribution is 4 normal weight, 2 underweight, and 0 overweight/obesity. To retain the full prespecified analysis population (N=9,896) without fitting a distinct unstable six-person occupation level, code 96 is pooled with V717 codes 7, 8 and 9 in the residual occupation group. In manuscripts and tables this group should be called **Services/manual/other**. The analysis code must never describe code 96 alone as “services/manual”.

The current R replication script explicitly applies and audits this mapping, stops on unexpected occupation codes, and compares the resulting 50 non-intercept outcome-specific coefficients and 25 category-specific Wald contrasts with the packaged full-precision Python output. Execute it against the same raw NGIR8BFL.sav file, then inspect all comparison rows and warnings before concluding that estimates agree.
