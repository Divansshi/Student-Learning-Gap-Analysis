import duckdb
import numpy as np
import pandas as pd

from labels import ACTIONS, label_answer, main_reason
from paths import DATABASE, OUTPUTS, SQL, STUDENT_LEVEL
from simulated_dashboard import mix_ups
from who import GROUP_SIZE, SLOTS, TODAY

GROUP_SEED = 1  # first seed tried


def main_reasons(mistakes):
    by_student = mistakes.groupby("student_id")["label"]
    return by_student.agg(labelled_mistakes="count", main_reason=main_reason)


def check_consistency(mistakes):
    before = main_reasons(mistakes[mistakes["period"] == "before"])
    after = main_reasons(mistakes[mistakes["period"] == "after"])
    both = before.join(after, lsuffix="_before", rsuffix="_after", how="inner")
    both = both[(both["labelled_mistakes_before"] >= 5) & (both["labelled_mistakes_after"] >= 5)]
    both = both[(both["main_reason_before"] != "Mixed") & (both["main_reason_after"] != "Mixed")]

    # chance of a match if before and after were unrelated
    share_before = both["main_reason_before"].value_counts(normalize=True)
    share_after = both["main_reason_after"].value_counts(normalize=True)
    return pd.Series({
        "students": len(both),
        "same_main_reason": (both["main_reason_before"] == both["main_reason_after"]).mean(),
        "expected_by_chance": (share_before * share_after).sum(),
    })


def check_confident_habit(students, reasons, habit):
    s = students[students["answers_with_confidence"] >= 5]
    s = s.merge(reasons, on="student_id").merge(habit, on="student_id")
    misconception = s[s["main_reason"] == "Possible misconception"]
    return pd.Series({
        "misconception_students": len(misconception),
        "confident_on_90pct_or_more": (misconception["pct_confident"] >= 90).mean(),
    })


def weekly_list(students, reasons):
    scored = students[students["answers_with_confidence"] >= 5]
    group = scored.sample(GROUP_SIZE, random_state=GROUP_SEED)
    flagged = group.sort_values(["pct_correct", "student_id"]).head(SLOTS).join(reasons, on="student_id")
    flagged["labelled_mistakes"] = flagged["labelled_mistakes"].fillna(0).astype(int)
    flagged["main_reason"] = flagged["main_reason"].fillna("Not enough to say")
    flagged["action"] = flagged["main_reason"].map(ACTIONS)
    flagged["student"] = [f"Student {n:02d}" for n in range(1, SLOTS + 1)]
    return flagged


def dashboard_rows(db, flagged):
    # one row per answer
    db.register("flagged", flagged[["student_id", "student", "main_reason", "action", "labelled_mistakes"]])
    query = (SQL / "04_dashboard_answers.sql").read_text().format(today=TODAY)
    rows = db.execute(query).df()
    rows["label"] = [
        label_answer(c, conf) or "No confidence score" for c, conf in zip(rows["is_correct"], rows["confidence"])
    ]

    # makes each student's bar add up to 100%
    has_score = rows["confidence"].notna()
    rows["share_of_scored"] = has_score * 100 / has_score.groupby(rows["student"]).transform("sum")

    is_mistake = has_score & (rows["is_correct"] == 0)
    pct_correct = (rows["is_correct"] * 100).groupby(rows["student"]).transform("mean")
    return pd.DataFrame({
        "Student": rows["student"],
        "Correct": np.floor(pct_correct + 0.5).astype(int).astype(str) + "%",
        "Likely reason": rows["main_reason"],
        "Based on": rows["labelled_mistakes"].map(lambda n: f"{n} mistake" if n == 1 else f"{n} mistakes"),
        "What to do": rows["action"],
        "Topic": rows["topic"].fillna("Unknown"),
        "Week": pd.to_datetime(rows["week"]).dt.date,
        "Answer type": rows["label"],
        "Result": rows["is_correct"].map({1: "Right", 0: "Wrong"}),
        "Confidence score": has_score.map({True: "Given", False: "Missing"}),
        "Percent correct": rows["is_correct"] * 100,
        "Percent scored": has_score * 100,
        "Percent confident": (rows["confidence"] >= 75).mul(100).where(is_mistake),
        "Share of scored answers": rows["share_of_scored"].round(6),
        "Answers": 1,
        "Ring": 0,
    })


def write_checks_for_dashboard(folder):
    who = pd.read_csv(OUTPUTS / "who" / "by_slots.csv")
    who.rename(columns={"method": "Method", "struggled": "Went on to struggle", "slots": "Students flagged"}).to_csv(
        folder / "who_check.csv", index=False
    )
    mix_ups().to_csv(folder / "simulated_label_check.csv", index=False)


def main():
    students = pd.read_parquet(STUDENT_LEVEL / "students.parquet")
    with duckdb.connect(DATABASE, read_only=True) as db:
        query = (SQL / "03_labelled_mistakes.sql").read_text().format(today=TODAY)
        mistakes = db.execute(query).df()
        reasons = main_reasons(mistakes[mistakes["period"] == "before"])
        flagged = weekly_list(students, reasons)
        rows = dashboard_rows(db, flagged)
        habit = db.execute((SQL / "05_confidence_habit.sql").read_text().format(today=TODAY)).df()

    checks = pd.concat([check_consistency(mistakes), check_confident_habit(students, reasons, habit)])
    (OUTPUTS / "why").mkdir(parents=True, exist_ok=True)
    checks.round(3).to_csv(OUTPUTS / "why" / "checks.csv", header=["value"])

    folder = STUDENT_LEVEL / "dashboard"
    folder.mkdir(parents=True, exist_ok=True)
    rows.to_csv(folder / "weekly_answers.csv", index=False)
    write_checks_for_dashboard(folder)

    print(checks.round(3).to_string())
    print(flagged[["student", "pct_correct", "main_reason", "labelled_mistakes", "action"]].to_string(index=False))


if __name__ == "__main__":
    main()
