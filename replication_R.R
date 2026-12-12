# Independent design-based replication of the primary three-category multinomial model.
# Updated 2026-10-21: explicit V717 occupation-code mapping and N=9,896 audit.
# Required packages: haven, dplyr, survey, VGAM, svyVGAM.
# Place NGIR8BFL.sav in the working directory or set NDHS_DATA_PATH.
# Outputs: replication_output/R_replication_estimates.csv,
#          replication_output/R_vs_Python_comparison.csv,
#          replication_output/R_sample_flow.csv, R_run_log.txt, sessionInfo.txt.

options(repos = c(CRAN = "https://cloud.r-project.org"))
required_pkgs <- c("haven", "dplyr", "survey", "VGAM", "svyVGAM")
missing_pkgs <- required_pkgs[!vapply(required_pkgs, requireNamespace, logical(1), quietly = TRUE)]
if (length(missing_pkgs)) {
  install.packages(missing_pkgs, dependencies = TRUE)
}
invisible(lapply(required_pkgs, library, character.only = TRUE))

out_dir <- "replication_output"
dir.create(out_dir, showWarnings = FALSE, recursive = TRUE)
log_path <- file.path(out_dir, "R_run_log.txt")
sink(log_path, split = TRUE)
cat("Run timestamp:", format(Sys.time(), "%Y-%m-%d %H:%M:%S %Z"), "\n")
cat("Software:", R.version.string, "\n")
cat("Package versions:\n")
for (p in required_pkgs) cat("  ", p, ": ", as.character(packageVersion(p)), "\n", sep = "")

DATA_PATH <- Sys.getenv("NDHS_DATA_PATH", unset = "NGIR8BFL.sav")
if (!file.exists(DATA_PATH)) {
  stop("Cannot find NGIR8BFL.sav. Put it in the working directory or set NDHS_DATA_PATH to its full path.")
}

# Analytic import: retain haven's default conversion of SPSS user-defined missings to NA.
# This keeps the model sample/coding consistent with the validated analysis. For the
# sample-flow audit only, make a second, V445-only read with user_na=TRUE so codes
# 9998/9999 that SPSS metadata marks as user-missing are counted as observed flags,
# not silently reclassified as absent records by haven's default import.
raw <- haven::read_sav(DATA_PATH) |> haven::zap_labels()
v445_flow <- as.numeric(haven::read_sav(
  DATA_PATH, user_na = TRUE, col_select = "V445"
)$V445)
flow_has_v445 <- !is.na(v445_flow)
flow_flagged_v445 <- flow_has_v445 & v445_flow %in% c(9998, 9999)
needed <- c("V005", "V012", "V021", "V022", "V024", "V025", "V106", "V190",
            "V201", "V445", "V501", "V717", "V213", "V208")
missing_vars <- setdiff(needed, names(raw))
if (length(missing_vars)) stop("Required variables missing: ", paste(missing_vars, collapse = ", "))

# Follow the DHS BMI-indicator recent-birth rule. Prefer V222 (months since
# last birth), which is available in the user's NGIR8BFL file and reproduces the
# verified eligibility count. Use child-age variables only as fallbacks.
if ("V222" %in% names(raw) && sum(!is.na(as.numeric(raw$V222))) > 0) {
  months_since_last_birth <- as.numeric(raw$V222)
  last_birth_source <- "V222 (months since last birth)"
} else {
  b19_name <- intersect(c("B19$01", "B19.01", "B19_01"), names(raw))
  b3_name <- intersect(c("B3$01", "B3.01", "B3_01"), names(raw))
  if (length(b19_name) > 0 && sum(!is.na(raw[[b19_name[1]]])) > 0 &&
      length(unique(stats::na.omit(raw[[b19_name[1]]]))) > 1) {
    months_since_last_birth <- as.numeric(raw[[b19_name[1]]])
    last_birth_source <- paste0("fallback child-age variable: ", b19_name[1])
  } else if ("V008" %in% names(raw) && length(b3_name) > 0) {
    months_since_last_birth <- as.numeric(raw$V008 - raw[[b3_name[1]]])
    last_birth_source <- paste0("fallback V008 - ", b3_name[1])
  } else {
    stop("Cannot find V222 or calculate age of the most recent child; check V222, B19_01, V008 and B3_01.")
  }
}

bmi <- as.numeric(raw$V445) / 100
valid_bmi <- !is.na(raw$V445) & !(raw$V445 %in% c(9998, 9999)) & bmi >= 12 & bmi <= 60
age_20_49 <- as.numeric(raw$V012) >= 20 & as.numeric(raw$V012) <= 49
not_pregnant <- !is.na(raw$V213) & as.numeric(raw$V213) != 1
recent_birth_eligible <- (as.numeric(raw$V208) == 0) | (months_since_last_birth >= 2)
recent_birth_eligible[is.na(recent_birth_eligible)] <- FALSE

# The report gives 14,922 women eligible for anthropometry. The IR file only
# exposes V445 values/flags, so 465 eligible women without a V445 record are
# inferred as 14,922 - 14,457; they are distinct from by-design nonselection.
flow <- data.frame(
  Stage = c("Women enumerated, 15-49", "Eligible for anthropometry (report)",
            "Women with a nonmissing V445 record (including flags)",
            "Eligible for anthropometry but no V445 record (inferred)",
            "Not selected for anthropometry by design (inferred from report)",
            "Flagged V445 values (9998/9999)", "Valid BMI 12-60, ages 15-49",
            "Valid BMI, ages 20-49", "Currently pregnant among valid BMI ages 20-49",
            "Excluded by DHS recent-birth rule among non-pregnant women",
            "Final analytic sample"),
  N = c(nrow(raw), 14922, sum(flow_has_v445),
        14922 - sum(flow_has_v445), nrow(raw) - 14922,
        sum(flow_flagged_v445),
        sum(valid_bmi), sum(valid_bmi & age_20_49),
        sum(valid_bmi & age_20_49 & !is.na(raw$V213) & raw$V213 == 1),
        sum(valid_bmi & age_20_49 & not_pregnant & !recent_birth_eligible),
        sum(valid_bmi & age_20_49 & not_pregnant & recent_birth_eligible)),
  stringsAsFactors = FALSE
)
write.csv(flow, file.path(out_dir, "R_sample_flow.csv"), row.names = FALSE)
cat("\nV445 sample-flow audit read: haven::read_sav(user_na=TRUE, col_select='V445');\n")
cat("analytic model data remain imported with user_na=FALSE (default), so user-missing BMI codes are excluded from analysis.\n")
if (sum(flow_has_v445) != 14457 || sum(flow_flagged_v445) != 296) {
  warning("V445 flow counts differ from the expected NGIR8BFL.sav audit (14,457 recorded, 296 flagged). Confirm the exact input file and inspect the sample-flow table.")
}
cat("\nRecent-birth eligibility variable:", last_birth_source, "\n")
print(flow, row.names = FALSE)

analysis <- data.frame(
  wt = as.numeric(raw$V005) / 1000000,
  psu = as.numeric(raw$V021), stratum = as.numeric(raw$V022), bmi = bmi,
  V012 = as.numeric(raw$V012), V025 = as.numeric(raw$V025), V106 = as.numeric(raw$V106),
  V190 = as.numeric(raw$V190), V024 = as.numeric(raw$V024), V717 = as.numeric(raw$V717),
  V501 = as.numeric(raw$V501), V201 = as.numeric(raw$V201)
)
keep <- valid_bmi & age_20_49 & not_pregnant & recent_birth_eligible
analysis <- analysis[keep, , drop = FALSE]

analysis$BMIcat <- ifelse(analysis$bmi < 18.5, "Underweight",
                          ifelse(analysis$bmi < 25, "Normal", "Overweight/obese"))
analysis$BMIcat <- factor(analysis$BMIcat, levels = c("Normal", "Underweight", "Overweight/obese"))
# Define age bands directly from age in years.
analysis$Age <- cut(analysis$V012, breaks = c(19, 24, 29, 34, 39, 44, 49),
                    labels = c("20-24", "25-29", "30-34", "35-39", "40-44", "45-49"), right = TRUE)
analysis$Residence <- factor(analysis$V025, levels = c(2, 1), labels = c("Rural", "Urban"))
analysis$Education <- factor(analysis$V106, levels = 0:3,
                             labels = c("No education", "Primary", "Secondary", "Higher"))
analysis$Wealth <- factor(analysis$V190, levels = 1:5,
                          labels = c("Poorest", "Poorer", "Middle", "Richer", "Richest"))
analysis$Region <- factor(analysis$V024, levels = 1:6,
                          labels = c("North Central", "North East", "North West", "South East", "South South", "South West"))
# Explicitly preserve all observed V717 codes in the prespecified grouped
# occupation predictor. DHS code 96 is labelled "Other"; because it has only
# six eligible records, it is pooled into the broad residual occupation group.
# The group is labelled transparently as "Services/manual/other" rather than
# implying that all code-96 responses were service/manual jobs.
observed_occ_codes <- sort(unique(stats::na.omit(analysis$V717)))
allowed_occ_codes <- c(0, 1, 2, 3, 4, 7, 8, 9, 96)
unmapped_occ_codes <- setdiff(observed_occ_codes, allowed_occ_codes)
if (length(unmapped_occ_codes)) {
  stop("Unmapped V717 occupation codes found: ", paste(unmapped_occ_codes, collapse = ", "))
}
analysis$Occupation <- factor(dplyr::case_when(
  analysis$V717 == 0 ~ "Not working",
  analysis$V717 %in% c(1, 2) ~ "Professional/clerical",
  analysis$V717 == 3 ~ "Sales",
  analysis$V717 == 4 ~ "Agricultural",
  analysis$V717 %in% c(7, 8, 9, 96) ~ "Services/manual/other",
  TRUE ~ NA_character_),
  levels = c("Not working", "Professional/clerical", "Sales", "Agricultural", "Services/manual/other"))
cat("\nEligible respondents with V717=96 (Other):", sum(analysis$V717 == 96, na.rm = TRUE), "\n")
cat("V717=96 BMI distribution:\n")
print(table(analysis$BMIcat[analysis$V717 == 96], useNA = "ifany"))
analysis$Marital <- factor(dplyr::case_when(
  analysis$V501 == 1 ~ "Married", analysis$V501 == 0 ~ "Never married", TRUE ~ "Other"),
  levels = c("Married", "Never married", "Other"))
analysis$Parity <- analysis$V201

cat("\nAnalytic N:", nrow(analysis), "\n")
if (nrow(analysis) != 9896) stop("Expected N=9,896; inspect sample-flow diagnostics before interpreting model output.")
cat("Occupation grouping: V717 codes 7, 8, 9 and 96 are mapped to Services/manual/other.\n")
cat("Missing analysis covariates:\n")
print(colSums(is.na(analysis[, c("BMIcat", "Age", "Residence", "Education", "Wealth", "Region", "Occupation", "Marital", "Parity", "wt", "psu", "stratum")])))

# Survey design. Normalising weights by a constant does not change estimates or
# Taylor-linearised covariance; survey::svydesign/svy_vglm handles internal rescaling.
design <- survey::svydesign(id = ~psu, strata = ~stratum, weights = ~wt,
                            data = analysis, nest = TRUE)
fit <- svyVGAM::svy_vglm(
  BMIcat ~ Age + Residence + Education + Wealth + Region + Occupation + Marital + Parity,
  design = design, family = VGAM::multinomial(refLevel = "Normal")
)

b <- stats::coef(fit)
V <- stats::vcov(fit)
coef_names <- names(b)
cat("\nCoefficient names returned by svy_vglm:\n")
print(coef_names)

# Map R's factor contrast labels to the names in results/table2_main_model.csv.
term_map <- c(
  "Age25-29"="Age_25_29", "Age30-34"="Age_30_34", "Age35-39"="Age_35_39",
  "Age40-44"="Age_40_44", "Age45-49"="Age_45_49", "ResidenceUrban"="Urban",
  "EducationPrimary"="Edu_Primary", "EducationSecondary"="Edu_Secondary", "EducationHigher"="Edu_Higher",
  "WealthPoorer"="Wealth_Poorer", "WealthMiddle"="Wealth_Middle", "WealthRicher"="Wealth_Richer",
  "WealthRichest"="Wealth_Richest", "RegionNorth East"="Region_North_East", "RegionNorth West"="Region_North_West",
  "RegionSouth East"="Region_South_East", "RegionSouth South"="Region_South_South", "RegionSouth West"="Region_South_West",
  "OccupationProfessional/clerical"="Occ_Professional", "OccupationSales"="Occ_Sales",
  "OccupationAgricultural"="Occ_Agricultural", "OccupationServices/manual/other"="Occ_Services",
  "Parity"="Parity", "MaritalNever married"="Marital_Never", "MaritalOther"="Marital_Other"
)

# svy_vglm uses suffix :1 for Underweight and :2 for Overweight/obesity,
# because those are the non-reference BMIcat levels in the factor definition above.
rows <- list()
wald_rows <- list()
for (r_term in names(term_map)) {
  nm1 <- paste0(r_term, ":1")
  nm2 <- paste0(r_term, ":2")
  i1 <- match(nm1, coef_names); i2 <- match(nm2, coef_names)
  if (is.na(i1) || is.na(i2)) {
    # A diagnostic is printed and missing terms are not silently treated as concordant.
    cat("WARNING: Could not map term", r_term, "to both outcome coefficients.\n")
    next
  }
  for (j in 1:2) {
    idx <- if (j == 1) i1 else i2
    est <- unname(b[idx]); se <- sqrt(V[idx, idx])
    rows[[length(rows)+1]] <- data.frame(
      term = unname(term_map[r_term]), outcome = if (j == 1) "Underweight" else "Overweight/obese",
      beta = est, SE = se, RRR = exp(est), CI_low = exp(est - 1.96 * se),
      CI_high = exp(est + 1.96 * se), P = 2 * stats::pnorm(abs(est / se), lower.tail = FALSE)
    )
  }
  d <- unname(b[i1] - b[i2])
  vd <- unname(V[i1, i1] + V[i2, i2] - 2 * V[i1, i2])
  p_wald <- stats::pchisq(d^2 / vd, df = 1, lower.tail = FALSE)
  wald_rows[[length(wald_rows)+1]] <- data.frame(term = unname(term_map[r_term]), Wald_P = p_wald)
}

r_long <- dplyr::bind_rows(rows)
r_wald <- dplyr::bind_rows(wald_rows)
write.csv(r_long, file.path(out_dir, "R_replication_estimates.csv"), row.names = FALSE)
write.csv(r_wald, file.path(out_dir, "R_replication_Wald_tests.csv"), row.names = FALSE)

# Compare full-precision coefficients, standard errors, RRRs, confidence intervals,
# and coefficient-level P-values with the Python implementation when available.
py_coef_file <- file.path("results", "python_model_coefficients_unrounded.csv")
if (file.exists(py_coef_file)) {
  py <- utils::read.csv(py_coef_file, stringsAsFactors = FALSE)
  comp <- merge(r_long, py, by = c("term", "outcome"), suffixes = c("_R", "_Python"), all = TRUE)
  for (v in c("beta", "SE", "RRR", "CI_low", "CI_high", "P")) {
    comp[[paste0("diff_", v)]] <- comp[[paste0(v, "_R")]] - comp[[paste0(v, "_Python")]]
  }
  write.csv(comp, file.path(out_dir, "R_vs_Python_coefficient_comparison.csv"), row.names = FALSE)
  cat("\nCoefficient comparison vs full-precision Python output:\n")
  print(comp[, intersect(c("term", "outcome", "beta_R", "beta_Python", "SE_R", "SE_Python",
                           "RRR_R", "RRR_Python", "P_R", "P_Python"), names(comp))], row.names = FALSE)
  for (v in c("beta", "SE", "RRR", "CI_low", "CI_high", "P")) {
    dv <- comp[[paste0("diff_", v)]]
    cat("Maximum absolute difference in", v, ":", max(abs(dv), na.rm = TRUE), "\n")
  }
  py_tab <- utils::read.csv(file.path("results", "table2_main_model.csv"), stringsAsFactors = FALSE)
  comparison_wald <- merge(r_wald, py_tab[, c("term", "Wald_p", "Wald_p_Holm")], by = "term", all = TRUE)
  comparison_wald$diff_Wald_P <- comparison_wald$Wald_P - comparison_wald$Wald_p
  write.csv(comparison_wald, file.path(out_dir, "R_vs_Python_Wald_comparison.csv"), row.names = FALSE)
  cat("Maximum absolute difference in category-specific Wald P-values:",
      max(abs(comparison_wald$diff_Wald_P), na.rm = TRUE), "\n")
  if (nrow(comp) != nrow(py) || anyNA(comp$beta_R) || anyNA(comp$beta_Python)) {
    warning("Some coefficient rows did not map to both implementations. Review R_vs_Python_coefficient_comparison.csv; do not claim concordance until resolved.")
  }
} else {
  cat("\nPython full-precision coefficient file not found at ", py_coef_file,
      ". Run the Python pipeline from the package root before interpreting cross-validation.\n", sep = "")
}

cat("\nOutput files written under:", normalizePath(out_dir), "\n")
sink()
writeLines(capture.output(sessionInfo()), file.path(out_dir, "sessionInfo.txt"))
cat("R replication complete. Inspect the warnings, N, coefficient mapping, and comparison file before using results in the manuscript.\n")
