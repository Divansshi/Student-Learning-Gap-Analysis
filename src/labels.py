"""Rules for the reason labels. Cut-offs are explained in docs/01-decisions-made-first.md."""

import pandas as pd

CONFIDENT_FROM = 75  # confidence out of 100
FAST_BELOW = 0.5  # share of the student's usual pace
MIN_MISTAKES = 3  # labelled mistakes needed to name a main reason

ACTIONS = {
    "Rushed": "Practise pacing and checking",
    "Possible misconception": "Reteach the idea",
    "Knowledge gap": "Go over the basics",
    "Shaky": "Short practice set",
    "Secure": "None",
    "Mixed": "Talk through two mistakes",
    "Not enough to say": "Ask how sure they were",
}


def add_pace(answers):
    # pace = 1 is normal for this student, 0.5 is twice as fast
    answers = answers.copy()
    question_time = answers.groupby("question_id")["seconds"].transform("median")
    answers["time_vs_question"] = answers["seconds"] / question_time
    usual_pace = answers.groupby("student_id")["time_vs_question"].transform("median")
    answers["pace"] = answers["time_vs_question"] / usual_pace
    return answers


def label_answer(is_correct, confidence, pace=None):
    if not is_correct and pace is not None and pace < FAST_BELOW:
        return "Rushed"
    if pd.isna(confidence):
        return None
    confident = confidence >= CONFIDENT_FROM
    if not is_correct:
        return "Possible misconception" if confident else "Knowledge gap"
    return "Secure" if confident else "Shaky"


def main_reason(labels):
    counts = labels.value_counts()  # ignores mistakes with no label
    if counts.sum() < MIN_MISTAKES:
        return "Not enough to say"
    if len(counts) > 1 and counts.iloc[0] == counts.iloc[1]:
        return "Mixed"
    return counts.index[0]
