# 🇳🇬 NDHS 2024 Overweight & Obesity Analysis

> A comprehensive secondary analysis of the **2024 Nigeria Demographic and Health Survey (NDHS)** examining the prevalence and determinants of overweight and obesity among women of reproductive age using Python.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Google Colab](https://img.shields.io/badge/Google-Colab-F9AB00?logo=googlecolab)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)
![Public Health](https://img.shields.io/badge/Domain-Public%20Health-success)

---

# 📖 Overview

Overweight and obesity are growing public health concerns in low- and middle-income countries, including Nigeria. This project investigates the prevalence and socio-demographic determinants of overweight and obesity among women aged 15–49 years using nationally representative data from the **2024 Nigeria Demographic and Health Survey (NDHS).**

The project demonstrates a complete epidemiological data analysis workflow, from data cleaning to regression modelling, using Python.

---

# 🎯 Objectives

This study aimed to:

- Estimate the prevalence of overweight and obesity.
- Describe the characteristics of women included in the analysis.
- Assess selection bias between included and excluded participants.
- Evaluate associations between socio-demographic factors and overweight/obesity.
- Compare determinants of underweight and overweight/obesity using multinomial logistic regression.
- Apply DHS survey weights during statistical analysis.

---

# 📊 Dataset

**Source**

Nigeria Demographic and Health Survey (NDHS) 2024

The original dataset is available from:

https://dhsprogram.com/

⚠️ The raw DHS dataset is **not included** in this repository due to DHS data-use restrictions.

---

# 🛠 Tools & Technologies

- Python
- Google Colab
- Pandas
- NumPy
- SciPy
- Statsmodels
- Pyreadstat
- Matplotlib

---

# 🔬 Analytical Workflow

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

# 📁 Repository Structure

```
NDHS-2024-Overweight-Obesity-Analysis/

│
├── NDHS_Overweight_Obesity_Analysis.ipynb
├── README.md
├── requirements.txt
├── figures/
└── outputs/
```

---

# 📈 Methods

The analysis included:

- Data cleaning
- BMI calculation
- BMI categorisation
- Weighted prevalence estimation
- Selection bias assessment
- Chi-square tests
- Binary logistic regression
- Multinomial logistic regression
- Model diagnostics

---

# 📌 Key Findings

The notebook reports:

- National prevalence of overweight and obesity
- BMI distribution
- Weighted prevalence estimates
- Wealth and education comparisons
- Regression models
- Crude and adjusted odds ratios
- Model performance statistics

---

# 🚀 Reproducing the Analysis

Clone this repository

```bash
git clone https://github.com/YOUR_USERNAME/NDHS-2024-Overweight-Obesity-Analysis.git
```

Install dependencies

```bash
pip install -r requirements.txt
```

Open

```
NDHS_Overweight_Obesity_Analysis.ipynb
```

Run all cells.

---

# 📚 Skills Demonstrated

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

# 👨‍💻 Author

Olajide Hammed Abolade

Department of Human Nutrition and Dietetics

University of Ibadan

Nigeria
ORCID ID: https://orcid.org/0009-0008-9834-7358
Interested in:

- Public Health
- Nutrition
- Data Science
- Biostatistics
- Health Informatics
- Artificial Intelligence for Health

---

# 📄 Citation

If you use this repository, please cite the associated publication when available.

---

# ⭐ Acknowledgements

Data used in this study were obtained from the DHS Program.

The interpretations presented in this repository are those of the author and do not necessarily represent the views of the DHS Program.
