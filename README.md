# Employee advocacy at an online education company

**When employees feel supported by their manager, what distinguishes those who would recommend the company to a friend?**

[One-page report](reports/Employee_Advocacy.pdf) · [Excel analysis](reports/Employee_Survey.xlsx) · [Python analysis](analysis.py)

The share of respondents who felt supported by their supervisor rose from 88.7% in October 2022 to 91.7% in May 2024. Over the same period, the share willing to recommend the company fell from 88.7% to 76.7%. Four surveys provide 715 responses. The sample and department mix changed across waves, and the data contain no persistent employee identifier.

## What employees reported

In May 2024, 189 of 206 respondents agreed that their supervisor gave them enough support. Of those 189, 153 would recommend their employer and 36 gave a neutral or negative response. **Career growth showed the largest gap** across the six topics examined.

| Share agreeing with each item | Would recommend (n = 153) | Neutral or disagree (n = 36) | Gap in percentage points |
| --- | ---: | ---: | ---: |
| Opportunity to grow | 70.6% | 13.9% | 56.7 |
| Pay reflects skills and results | 66.7% | 19.4% | 47.2 |
| Fair performance reviews | 92.8% | 50.0% | 42.8 |
| Friendly, productive workplace | 95.4% | 52.8% | 42.6 |
| Employee opinions count | 88.9% | 47.2% | 41.7 |
| Work-life balance | 85.6% | 44.4% | 41.2 |

Agreement means a rating of 4 or 5 on the five-point scale. Gaps use unrounded proportions. The analysis groups respondents by Q17 (recommendation) after selecting Q22 (supervisor support) scores of 4 or 5.

## What the regression adds

An exploratory ordinary least squares model uses **all 206 May respondents** and the original 1–5 scores. It estimates the recommendation rating from supervisor support and the six items in the table. Workplace climate had the largest adjusted coefficient. A one-point higher climate rating corresponded to a 0.36-point higher recommendation score, holding the other ratings constant (R² = 0.605).

The group comparison focuses on employees who felt supported. The model examines associations across the entire May sample. The ratings were collected at the same time, so neither analysis establishes causation.

## A practical next step for HR

Pilot career conversations in two teams. Ask each employee and manager to identify a skill and a project where the employee can practice it. Repeat the growth, climate and recommendation questions after 90 days in the pilot and comparison teams. Share the findings and follow-up actions with employees.

## Reproduce the analysis

The [source data](data/survey.json) include the original question text and responses from all four waves. Each row begins with a department followed by the 39 ratings. No account or API key is needed to run the Python analysis.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 analysis.py
python3 verify_workbook.py
python3 build_report.py
```

On Windows, activate the environment with `.venv\Scripts\activate` and use `python` for the remaining commands.

| File | Purpose |
| --- | --- |
| [analysis.py](analysis.py) | Computes wave summaries, group differences, Pearson correlations, OLS coefficients, conventional standard errors and model fit using NumPy. Writes four CSV files to `output/`. |
| [verify_workbook.py](verify_workbook.py) | Checks every raw record and compares Excel's saved formula results with the independent Python calculations. |
| [build_report.py](build_report.py) | Checks the workbook and renders the one-page PDF to `output/` using ReportLab. |
| [build_workbook.mjs](build_workbook.mjs) | Generates the Excel workbook and tests its four-wave selector. This optional step requires Node.js and a runtime with `@oai/artifact-tool` available. |

In the workbook, change **Analysis!B17** to select a survey wave. The Regression sheet uses May 2024 throughout. The report uses the original May selection. To verify a newly generated workbook, run `python3 verify_workbook.py output/Employee_Survey.xlsx`.

## Data and attribution

Vitalii Kaplan, [Employee Engagement Survey, version 3](https://www.kaggle.com/datasets/vitaliikaplan/employee-engagement-survey), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The four survey files were converted to JSON. The workbook adds source row numbers, item codes, topic labels and calculations. Credit the creator, indicate changes and respect the noncommercial license when reusing the data.

The Item Guide includes an independent thematic comparison with the [SAP Integrated Report 2025](https://www.sap.com/docs/download/investors/2025/sap-2025-integrated-report.pdf#page=160). All employee responses come from the online education company described in the Kaggle dataset.
