# NDHS 2024: Double burden of malnutrition among Nigerian women

**Publication status:** Accepted by BMC Nutrition (author-reported); article DOI pending.

**Accepted study:** Sociodemographic and Socioeconomic Factors Associated with Underweight and Overweight/Obesity Among Nigerian Women Aged 20–49: A Cross-Sectional Multinomial Analysis of the 2024 Nigeria Demographic and Health Survey.

The accepted study analyzed 9,896 eligible women aged 20–49. Survey-weighted prevalence was 13.42% for underweight and 30.05% for overweight/obesity. The primary analysis used a survey-weighted multinomial model with normal weight as reference, 25 category-specific Wald contrasts and Holm adjustment. Independent R replication was documented in the manuscript supplement.

**Repository migration in progress:** The publication companion code has been prepared and locally smoke-tested, but has not yet been transferred into this repository. The notebook below is an earlier exploratory analysis, not the accepted analysis. Do not cite its estimates as the accepted findings.

Restricted DHS microdata must be obtained separately from https://dhsprogram.com/ and must never be committed.

## Historical exploratory snapshot

# 🇳🇬 NDHS 2024 Overweight & Obesity Analysis

> **Version notice:** This repository currently contains an earlier exploratory analysis snapshot, not the revised manuscript analysis. The eligibility criteria, model specifications and results below are historical and should not be cited as the final research findings. The revised code is being reviewed for a separate release. Restricted DHS data must not be committed.

> A comprehensive secondary analysis of the **2024 Nigeria Demographic and Health Survey (NDHS)** examining the prevalence and determinants of overweight and obesity among women of reproductive age using Python.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Google Colab](https://img.shields.io/badge/Google-Colab-F9AB00?logo=googlecolab)
![Status](https://img.shields.io/badge/Status-Earlier%20snapshot-lightgrey)
![Public Health](https://img.shields.io/badge/Domain-Public%20Health-success)

---

## 📖 Overview

Overweight and obesity are growing public health concerns in low- and middle-income countries, including Nigeria. This project investigates the prevalence and socio-demographic determinants of overweight and obesity among women aged 15–49 years using nationally representative data from the **2024 Nigeria Demographic and Health Survey (NDHS)**.

The project demonstrates a complete epidemiological data analysis workflow, from data cleaning to regression modelling, using Python.

---

## 📊 Results at a Glance

- **Sample:** 14,161 women of reproductive age (15–49) with valid BMI data from the 2024 NDHS
- **National weighted prevalence of overweight/obesity:** 24.58%
- **Strongest predictors** (adjusted odds ratios, weighted logistic regression, final model N = 11,976):

| Predictor | AOR | 95% CI | p-value |
|---|---|---|---|
| Richest wealth quintile (vs. poorest) | 5.91 | 4.78–7.29 | <0.001 |
| Age 45–49 (vs. 15–19) | 13.09 | 10.55–16.23 | <0.001 |
| Higher education (vs. none) | 1.90 | 1.60–2.26 | <0.001 |

Prevalence rose sharply with wealth (9.0% in the poorest quintile → 45.8% in the richest) and with age, consistent with Nigeria's ongoing nutrition transition. Urban residence was **not** an independent predictor once wealth and education were controlled for.

*Full methodology, model diagnostics, and complete regression tables are in the notebook below.*

---

## 🎯 Objectives

This study aimed to:

- Estimate the prevalence of overweight and obesity.
- Describe the characteristics of women included in the analysis.
- Assess selection bias between included and excluded participants.
- Evaluate associations between socio-demographic factors and overweight/obesity.
- Compare determinants of underweight and overweight/obesity using multinomial logistic regression.
- Apply DHS survey weights during statistical analysis.

---

## 📊 Dataset

**Source**

Nigeria Demographic and Health Survey (NDHS) 2024

The original dataset is available from: <https://dhsprogram.com/>

⚠️ The raw DHS dataset is **not included** in this repository due to DHS data-use restrictions.

---

## 🛠 Tools & Technologies

- Python
- Google Colab
- Pandas
- NumPy
- SciPy
- Statsmodels
- Pyreadstat
- Matplotlib

---

## 🔬 Analytical Workflow

```
Raw DHS Dataset
        │
        ▼
Data Cleaning
        │
        ▼
BMI Computation
        │
        ▼
BMI Classification
        │
        ▼
Descriptive Statistics
        │
        ▼
Selection Bias Assessment
        │
        ▼
Chi-square Tests
        │
        ▼
Weighted Logistic Regression
        │
        ▼
Multinomial Logistic Regression
        │
        ▼
Interpretation
```

---

## 📁 Repository Structure

```
ndhs-2024-overweight-obesity-nigeria/
│
├── NDHS_Analysis (1).ipynb
├── README.md
├── requirements.txt
├── LICENSE
└── .gitignore
```

---

## 📈 Methods

The analysis included:

- Data cleaning
- BMI calculation
- BMI categorisation
- Weighted prevalence estimation
- Selection bias assessment
- Chi-square tests
- Binary logistic regression
- Multinomial logistic regression
- Model diagnostics (VIF, Nagelkerke R², McFadden R²)

Note: the notebook documents the full modelling process, including an initial model, a corrected model (underweight excluded, normal weight as clean reference), and a final model (parity removed after VIF assessment flagged collinearity). The model reported above was the final model for this historical notebook only; it is not the primary model of the revised manuscript.

---

## 🚀 Reproducing the Analysis

Clone this repository

```
git clone https://github.com/olajidehammed/ndhs-2024-overweight-obesity-nigeria.git
```

Install dependencies

```
pip install -r requirements.txt
```

Open `NDHS_Analysis (1).ipynb` and run all cells. (Note: you will need your own DHS data access to reproduce the raw-data steps — see Dataset section above.)

---

## 📚 Skills Demonstrated

This project demonstrates proficiency in:

- Epidemiological data analysis
- Public health research
- Data cleaning
- Survey data analysis
- Logistic regression
- Multinomial logistic regression
- Statistical modelling
- Python programming
- Reproducible research

---

## 👨‍💻 Author

**Olajide Hammed Abolade**
Department of Human Nutrition and Dietetics
University of Ibadan, Nigeria
ORCID: <https://orcid.org/0009-0008-9834-7358>

Interested in: Public Health · Nutrition · Data Science · Biostatistics · Health Informatics · AI for Health

---

## 📄 Citation

If you use this repository, please cite the associated publication when available.

---

## ⭐ Acknowledgements

Data used in this study were obtained from the DHS Program. The interpretations presented in this repository are those of the author and do not necessarily represent the views of the DHS Program.
