# Would you recommend your workplace to a friend?

**[Read the Jupyter notebook](employee_advocacy.ipynb)** · **[Run it in Google Colab](https://colab.research.google.com/github/poping0228-hub/employee-advocacy-analysis/blob/main/employee_advocacy.ipynb)** · [One-page report](reports/Employee_Advocacy.pdf) · [Excel workbook](reports/Employee_Survey.xlsx)

When I worked in sales at Dell, I filled out the Tell Dell employee survey. I remember my manager sharing the results. I was less sure what changed because of our feedback. If I were the person presenting the results, what would I ask the team next?

I explored that question using 715 responses to four surveys at an online education company. Two of the 39 questions caught my attention. From October 2022 to May 2024, the share who felt supported by their supervisor rose from 88.7% to 91.7%, while the share who would recommend the company fell from 88.7% to 76.7%.

## What the averages missed

In May 2024, **189 of 206** respondents felt supported. Among those 189, 153 would recommend the company to a friend. Of the other 36, **29 chose the midpoint**. I wanted to understand what might be behind that hesitation.

Career growth showed the largest gap of the six topics examined, at **56.7 percentage points**. Two survey items helped distinguish knowing how to advance from seeing an opportunity to do so.

| Among respondents who felt supported | Recommendation 4–5 (n = 153) | Recommendation 1–3 (n = 36) |
| --- | ---: | ---: |
| See a real opportunity to grow here (Q29) | 108 / 153 (70.6%) | 5 / 36 (13.9%) |
| Know what to do to build a career here (Q28) | 116 / 153 (75.8%) | 9 / 36 (25.0%) |

The table counts scores of 4 or 5. In the group of 36, **27 gave both questions a score below 4**. Four said they knew what steps to take but were less sure an opportunity existed.

**My question for the team** would be *“Think of a role you'd like to grow into. What would help you take the first step, and where could you try it here?”* I would ask managers to agree on one assignment with each interested employee, then share how many assignments had actually started after 90 days.

## Try the analysis

1. [Open the notebook in Colab](https://colab.research.google.com/github/poping0228-hub/employee-advocacy-analysis/blob/main/employee_advocacy.ipynb) and choose **Runtime → Run all**. The first cell loads the survey data from this repository. Use **File → Save a copy in Drive** to keep your changes.
2. In section 2, switch `wave` to `"2023-10"` and rerun from that cell. Does career growth still have the largest gap?
3. In section 4, switch `follow_up` from `"Q28"` to `"Q30"` to see how understanding promotion criteria relates to seeing an opportunity.

## How strong is the evidence?

In section 3, all six May 2024 gaps were significant after Holm adjustment (two-sided Fisher tests, all adjusted p < 0.001). The growth gap was 56.7 percentage points (95% CI 40.1 to 67.0). Its 9.5-point lead over pay fairness was inconclusive (exploratory Welch test, p = 0.341).

Section 5 uses the original 1–5 ratings from all 206 May respondents. Only workplace climate met the 5% threshold after Holm adjustment across seven regression slopes (HC3 robust standard errors, adjusted p = 0.0034). Career growth had an adjusted p-value of 0.093. These associations cannot establish what caused the ratings. The surveys do not track individuals over time.

<details>
<summary>Run locally and check the Excel results</summary>

From the repository folder, using Python 3.10 or later, run the following commands.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m jupyter lab employee_advocacy.ipynb
```

On Windows, activate the environment with `.venv\Scripts\activate` and use `python` for the other commands.

- `python3 analysis.py` writes four CSV tables with the wave summaries, group comparisons, correlations and regression results to `output/`.
- `python3 verify_workbook.py` checks the raw rows and saved Excel calculations against the NumPy analysis. In Excel, change **Analysis!B17** to switch surveys. The Regression sheet uses May 2024.
- `python3 build_report.py` creates the one-page PDF. The optional [workbook generator](build_workbook.mjs) uses Node.js and a runtime with `@oai/artifact-tool`.

</details>

## Source and project notes

Vitalii Kaplan, [Employee Engagement Survey, version 3](https://www.kaggle.com/datasets/vitaliikaplan/employee-engagement-survey), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). The [combined JSON](data/survey.json) preserves the original questions and response rows. The analysis adds item codes, topic labels and calculations. Credit the creator, indicate changes and respect the noncommercial license when reusing the data.

Tell Dell inspired the question. All responses come from the online education company in the Kaggle dataset. The workbook's Item Guide compares survey themes with the [SAP Integrated Report 2025](https://www.sap.com/docs/download/investors/2025/sap-2025-integrated-report.pdf#page=160).

I used AI assistance to draft the code and write-up. The notebook shows the calculations behind the findings.
