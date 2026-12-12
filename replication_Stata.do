* Replication of Table 2 (DHS-rule sample) with Stata svy: mlogit.
* Input: NGIR8BFL.dta (converted from NGIR8BFL.sav with pyreadstat; see README_stata.md).
* Optional cross-check. Run only if Stata is available. Expected N is 9,896 after the DHS recent-birth rule is verified.

use "NGIR8BFL.dta", clear      * converted from the .sav file in Python (see Colab step)

* ---- analytic sample: valid BMI, ages 20-49, not pregnant, no birth in preceding 2 months
gen bmi = v445/100
drop if missing(v445) | inlist(v445, 9998, 9999) | bmi < 12 | bmi > 60
keep if inrange(v013, 2, 7)
drop if v213 == 1
* DHS-8 women's BMI rule: include if no birth in the preceding 5 years (v208=0)
* OR age of the most recent child is >=2 months. Prefer the imported B19_01 equivalent of the DHS B19$01 field where it has usable values.
gen child_age_months = v008 - b3_01
capture confirm variable b19_01
if !_rc {
    quietly summarize b19_01
    if r(sd) > 0 & r(sd) < . {
        replace child_age_months = b19_01
    }
}
drop if !(v208 == 0 | (!missing(child_age_months) & child_age_months >= 2))
count
display "Analytic N = " r(N) "  (expected 9,896)"

gen wt = v005/1000000

* ---- outcome: 1 = Underweight, 2 = Normal (reference), 3 = Overweight/obese
gen byte bmi3 = 2 if bmi >= 18.5 & bmi < 25
replace bmi3 = 1 if bmi < 18.5
replace bmi3 = 3 if bmi >= 25 & !missing(bmi)
label define b3 1 "Underweight" 2 "Normal" 3 "OWOB"
label values bmi3 b3

* ---- derived covariates
gen byte occ5 = 1 if v717 == 0
replace occ5 = 2 if inlist(v717, 1, 2)
replace occ5 = 3 if v717 == 3
replace occ5 = 4 if v717 == 4
replace occ5 = 5 if missing(occ5)
gen byte mar3 = 1 if v501 == 1
replace mar3 = 2 if v501 == 0
replace mar3 = 3 if missing(mar3)

* ---- survey design: weights, PSU, strata
svyset v021 [pweight = wt], strata(v022) singleunit(centered)

* ---- joint multinomial model; base categories: age 20-24, rural, no education,
*      poorest, North Central, not working, married, Normal weight outcome
svy: mlogit bmi3 ib2.v013 ib2.v025 ib0.v106 ib1.v190 ib1.v024 ib1.occ5 ib1.mar3 v201, baseoutcome(2)

* ---- category-specific Wald tests: underweight coefficient = overweight/obese coefficient
foreach t in 3.v013 4.v013 5.v013 6.v013 7.v013 1.v025 1.v106 2.v106 3.v106 ///
             2.v190 3.v190 4.v190 5.v190 2.v024 3.v024 4.v024 5.v024 6.v024 ///
             2.occ5 3.occ5 4.occ5 5.occ5 2.mar3 3.mar3 v201 {
    quietly test [Underweight]`t' = [OWOB]`t'
    display "`t'  Wald p = " %6.4f r(p)
}
