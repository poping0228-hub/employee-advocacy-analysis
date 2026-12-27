"""Reproduce the employee survey results from the four published waves."""

import csv
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "data" / "survey.json"
OUTPUT = ROOT / "output"
LATEST = "EES-2024-05"
AGREE = 4
SUPPORT = 22
RECOMMEND = 17
ITEMS = {
    29: "Career growth",
    12: "Workplace climate",
    25: "Employee voice",
    23: "Review fairness",
    36: "Work-life balance",
    9: "Pay fairness",
}
PREDICTORS = {SUPPORT: "Supervisor support", **ITEMS}


def read_waves():
    """Each raw row starts with the department followed by Q01 through Q39."""
    waves = json.loads(INPUT.read_text(encoding="utf-8"))
    expected = {"EES-2022-10": 151, "EES-2023-05": 170, "EES-2023-10": 188, LATEST: 206}
    names = [Path(wave["name"]).stem for wave in waves]
    if names != list(expected):
        raise ValueError("Unexpected survey waves or order.")
    for name, wave in zip(names, waves):
        if wave["fields"] != waves[0]["fields"] or len(wave["fields"]) != 40:
            raise ValueError(f"Question order differs in {name}.")
        scores = np.array([row[1:] for row in wave["rows"]], dtype=float)
        if scores.shape != (expected[name], 39) or not np.isin(scores, range(1, 6)).all():
            raise ValueError(f"Check completeness and score range in {name}.")
        yield name, scores


def compare_groups(name, scores):
    """Compare two recommendation groups within the high-support subgroup."""
    supported = scores[:, SUPPORT - 1] >= AGREE
    recommend = scores[:, RECOMMEND - 1] >= AGREE
    higher = supported & recommend
    lower = supported & ~recommend
    summary = {
        "wave": name,
        "responses": len(scores),
        "support_n": supported.sum(),
        "recommend_n": recommend.sum(),
        "support_rate": supported.mean(),
        "recommend_rate": recommend.mean(),
        "both_n": higher.sum(),
        "support_only_n": lower.sum(),
    }
    if not higher.any() or not lower.any():
        raise ValueError(f"Both comparison groups need responses in {name}.")

    comparisons = []
    for code, label in ITEMS.items():
        favorable = scores[:, code - 1] >= AGREE
        group_a, group_b = favorable[higher], favorable[lower]
        comparisons.append(
            {
                "wave": name,
                "question": f"Q{code:02}",
                "item": label,
                "q17_4_5_n": len(group_a),
                "q17_1_3_n": len(group_b),
                "q17_4_5_agree_n": group_a.sum(),
                "q17_1_3_agree_n": group_b.sum(),
                "q17_4_5_rate": group_a.mean(),
                "q17_1_3_rate": group_b.mean(),
                "gap_pp": (group_a.mean() - group_b.mean()) * 100,
            }
        )
    return summary, comparisons


def fit_regression(scores):
    """Fit Q17 on seven original 1-5 ratings using all May 2024 responses."""
    outcome = scores[:, RECOMMEND - 1]
    predictors = scores[:, np.array(list(PREDICTORS)) - 1]
    design = np.column_stack([np.ones(len(outcome)), predictors])
    coefficients, _, rank, _ = np.linalg.lstsq(design, outcome, rcond=None)
    residual_df = len(outcome) - rank
    if rank < design.shape[1] or residual_df <= 0:
        raise ValueError(
            "Model requires full column rank and positive residual degrees of freedom."
        )

    residuals = outcome - design @ coefficients
    sum_squared_errors = residuals @ residuals
    total_variation = np.sum((outcome - outcome.mean()) ** 2)
    r_squared = 1 - sum_squared_errors / total_variation
    residual_variance = sum_squared_errors / residual_df
    covariance = residual_variance * np.linalg.inv(design.T @ design)
    standard_errors = np.sqrt(np.diag(covariance))

    results = []
    for j, (code, label) in enumerate({0: "Intercept", **PREDICTORS}.items()):
        results.append(
            {
                "question": f"Q{code:02}" if j else "Constant",
                "item": label,
                "coefficient": coefficients[j],
                "standard_error": standard_errors[j],
                "pearson_r": np.corrcoef(outcome, design[:, j])[0, 1] if j else None,
                "item_mean": design[:, j].mean() if j else None,
            }
        )
    return results, r_squared


def analyze():
    waves = dict(read_waves())
    summaries, contrasts = [], []
    for name, scores in waves.items():
        summary, comparisons = compare_groups(name, scores)
        summaries.append(summary)
        contrasts.extend(comparisons)
    estimates, r_squared = fit_regression(waves[LATEST])
    return summaries, contrasts, estimates, r_squared


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    summaries, comparisons, estimates, r_squared = analyze()
    OUTPUT.mkdir(exist_ok=True)
    write_csv(OUTPUT / "waves.csv", summaries)
    write_csv(OUTPUT / "group_comparisons.csv", comparisons)
    write_csv(OUTPUT / "regression.csv", estimates)
    fit = [{"wave": LATEST, "responses": summaries[-1]["responses"], "r_squared": r_squared}]
    write_csv(OUTPUT / "model_fit.csv", fit)
    print("Wave          Responses    Supervisor support    Recommendation")
    for row in summaries:
        print(
            f"{row['wave']} {row['responses']:10} {row['support_rate']:21.1%} {row['recommend_rate']:17.1%}"
        )
    print("\nMay 2024 | Agreement gaps among respondents rating supervisor support 4 or 5")
    for row in comparisons:
        if row["wave"] == LATEST:
            print(f"{row['item']:24} {row['gap_pp']:+6.1f} percentage points")
    print(f"\nMay 2024 | Seven-predictor OLS, R-squared = {r_squared:.3f}")
    for row in estimates:
        print(f"{row['item']:24} {row['coefficient']:+.3f}  SE {row['standard_error']:.3f}")
    print(f"\nWrote four tables to {OUTPUT.name}/")


if __name__ == "__main__":
    main()
