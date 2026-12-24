"""Compare three ways of choosing which 20 students a teacher sees."""

import duckdb
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from paths import DATABASE, OUTPUTS, SQL, STUDENT_LEVEL

TODAY = "2020-02-17"
TRAINING_TODAY = "2019-11-25"
SLOTS, GROUP_SIZE, GROUPS = 20, 150, 1000
SLOT_CHOICES = [10, 15, 20, 25, 30, 40]  # for the dashboard
FEATURES = ["pct_correct", "change_in_pct", "pct_wrong_and_confident", "answers_before"]
METHODS = {
    "Lowest marks first": "lowest_marks",
    "Points rule": "points_score",
    "Logistic regression": "model_chance",
}


def students_on(db, today):
    return db.execute((SQL / "02_students.sql").read_text().format(today=today)).df()


def points(s):
    # 0 to 4 points
    return (
        np.select([s["pct_correct"] < 50, s["pct_correct"] < 65], [2, 1], 0)
        + (s["change_in_pct"] <= -15).astype(int)
        + (s["pct_wrong_and_confident"] >= 20).astype(int)
    )


def add_scores(students, model):
    # higher score = see sooner, for all three methods
    s = students.copy()
    s["points"] = points(s)
    s["lowest_marks"] = -s["pct_correct"]
    s["points_score"] = s["points"] * 1000 - s["pct_correct"]  # ties go to the lower mark
    s["model_chance"] = model.predict_proba(s[FEATURES])[:, 1]
    return s


def compare(students, slots=SLOTS, seed=1):
    rng = np.random.default_rng(seed)
    struggled = students["struggled"].to_numpy()
    scores = {name: students[column].to_numpy() for name, column in METHODS.items()}
    rows = []
    for _ in range(GROUPS):
        group = rng.choice(len(students), GROUP_SIZE, replace=False)
        row = {name: struggled[group[np.argsort(-score[group], kind="stable")[:slots]]].sum()
               for name, score in scores.items()}
        row["Picking at random"] = struggled[group].mean() * slots
        row["Struggled in whole group"] = struggled[group].sum()
        rows.append(row)
    return pd.DataFrame(rows)


def summarise(results, label):
    rows = []
    for name in ["Picking at random", *METHODS]:
        gap = results[name] - results["Lowest marks first"]
        rows.append({
            "students": label,
            "method": name,
            "struggled_of_20": results[name].mean(),
            "groups_better_than_lowest_marks": (gap > 0).mean(),
            "groups_same": (gap == 0).mean(),
            "groups_worse": (gap < 0).mean(),
            "struggled_in_group_of_150": results["Struggled in whole group"].mean(),
        })
    return pd.DataFrame(rows)


def main():
    with duckdb.connect(DATABASE, read_only=True) as db:
        training = students_on(db, TRAINING_TODAY)
        students = students_on(db, TODAY)

    model = make_pipeline(StandardScaler(), LogisticRegression())
    model.fit(training[FEATURES], training["struggled"])
    students = add_scores(students, model)

    scored = students[students["answers_with_confidence"] >= 5].reset_index(drop=True)
    summary = pd.concat([
        summarise(compare(students), "All eligible students"),
        summarise(compare(scored), "At least 5 confidence scores"),
    ])

    (OUTPUTS / "who").mkdir(parents=True, exist_ok=True)
    STUDENT_LEVEL.mkdir(parents=True, exist_ok=True)
    summary.round(3).to_csv(OUTPUTS / "who" / "comparison.csv", index=False)
    by_slots = pd.concat([
        compare(students, slots)[["Picking at random", *METHODS]].mean().rename_axis("method")
        .rename("struggled").reset_index().assign(slots=slots)
        for slots in SLOT_CHOICES
    ])
    by_slots.round(3).to_csv(OUTPUTS / "who" / "by_slots.csv", index=False)
    weights = pd.Series(model[-1].coef_[0], FEATURES, name="weight")
    weights.round(3).to_csv(OUTPUTS / "who" / "regression_weights.csv", index_label="feature")
    students.to_parquet(STUDENT_LEVEL / "students.parquet", index=False)

    print(f"{len(training):,} training students, {len(students):,} test students, {len(scored):,} with 5+ confidence scores")
    print(summary.round(3).to_string(index=False))
    print(weights.round(3).to_string())


if __name__ == "__main__":
    main()
