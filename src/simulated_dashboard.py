"""Data for the public dashboard. Every student in it is simulated."""

import numpy as np
import pandas as pd

from labels import ACTIONS, add_pace, label_answer, main_reason
from paths import OUTPUTS
from simulate import simulate

NOISE_LEVEL, SEED = "Medium", 0  # first seed tried
GROUP_SIZE, SLOTS = 150, 20
NOISE_NAMES = {"Low": "1 Low", "Medium": "2 Medium", "High": "3 High"}  # the numbers keep them in order
FOLDER = OUTPUTS / "simulated_dashboard"

PACE_EDGES = [0, 0.5, 0.75, 1, 1.25, 1.5, np.inf]
PACE_NAMES = ["0 to 0.5", "0.5 to 0.75", "0.75 to 1", "1 to 1.25", "1.25 to 1.5", "Over 1.5"]


def label_answers(answers):
    visible = add_pace(answers.drop(columns=["true_reason", "main_reason"]))
    visible["label"] = [
        label_answer(c, conf, pace)
        for c, conf, pace in zip(visible["is_correct"], visible["confidence"], visible["pace"])
    ]
    return visible.assign(true_reason=answers["true_reason"])


def weekly_list(answers):
    group = answers[answers["student_id"] <= GROUP_SIZE]
    mistakes = group[~group["is_correct"]].groupby("student_id")["label"]
    students = pd.DataFrame({
        "pct_correct": group.groupby("student_id")["is_correct"].mean() * 100,
        "labelled_mistakes": mistakes.count(),
        "reason": mistakes.agg(main_reason),
    }).reset_index()
    flagged = students.sort_values(["pct_correct", "student_id"]).head(SLOTS)
    return flagged.assign(student=[f"Simulated {n:02d}" for n in range(1, SLOTS + 1)])


def dashboard_rows(answers, flagged):
    rows = flagged.merge(answers, on="student_id")
    mistake = ~rows["is_correct"]
    right_reason = rows["label"] == rows["true_reason"]
    sure = rows["confidence"] >= 75
    return pd.DataFrame({
        "Student": rows["student"],
        "Correct": np.floor(rows["pct_correct"] + 0.5).astype(int).astype(str) + "%",
        "Likely reason": rows["reason"],
        "Based on": rows["labelled_mistakes"].astype(int).astype(str) + " mistakes",
        "What to do": rows["reason"].map(ACTIONS),
        "Question": rows["question_id"].map("Question {:02d}".format),
        "Time against usual pace": pd.cut(rows["pace"], PACE_EDGES, labels=PACE_NAMES, right=False),
        "Answer type": rows["label"],
        "Kind": mistake.map({True: "Mistake", False: "Right answer"}),
        "Result": rows["is_correct"].map({True: "Right", False: "Wrong"}),
        "How sure": sure.map({True: "Sure", False: "Unsure"}),
        "Reason check": right_reason.map({True: "Right", False: "Wrong"}),
        "Percent correct": rows["is_correct"] * 100,
        "Percent confident": sure.mul(100).where(mistake),
        "Percent right reason": right_reason.mul(100).where(mistake),
        "Share of answers": 100 / rows.groupby("student")["student"].transform("size"),
        "Answers": 1,
        "Ring": 0,
    }).round(6)


def label_checks():
    summary = pd.read_csv(OUTPUTS / "simulation" / "summary.csv", index_col=0)
    prefix = "correct when labelled: "
    rows = summary[summary.index.str.startswith(prefix)].rename(columns=NOISE_NAMES)
    trust = (rows * 100).round(1).rename_axis("Label given").reset_index()
    trust["Label given"] = trust["Label given"].str.removeprefix(prefix)
    return trust.melt("Label given", var_name="Noise", value_name="Percent right")


def mix_ups():
    mix = pd.read_csv(OUTPUTS / "simulation" / "mix_ups.csv")
    return pd.DataFrame({
        "Noise": mix["noise"].map(NOISE_NAMES),
        "True reason": mix["true_reason"],
        "Label given": mix["label"],
        "Outcome": (mix["true_reason"] == mix["label"]).map({True: "Right label", False: "Wrong label"}),
        "Percent of mistakes": (mix["share_of_true_reason"] * 100).round(1),
    })


def main():
    answers = label_answers(simulate(NOISE_LEVEL, SEED))
    flagged = weekly_list(answers)
    FOLDER.mkdir(parents=True, exist_ok=True)
    dashboard_rows(answers, flagged).to_csv(FOLDER / "simulated_answers.csv", index=False)
    label_checks().to_csv(FOLDER / "simulated_label_trust.csv", index=False)
    mix_ups().to_csv(FOLDER / "simulated_label_check.csv", index=False)
    print(flagged.to_string(index=False))


if __name__ == "__main__":
    main()
