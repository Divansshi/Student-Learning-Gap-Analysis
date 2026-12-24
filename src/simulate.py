"""Simulated students, not real ones. Assumptions are in docs/01-decisions-made-first.md."""

import numpy as np
import pandas as pd

STUDENTS, QUESTIONS = 300, 12
REASONS = ["Possible misconception", "Knowledge gap", "Rushed"]
MAIN_REASON_SHARE = [0.4, 0.4, 0.2]
FROM_MAIN_REASON = 0.7

CONFIDENCE_CENTRE = {"Possible misconception": 75, "Knowledge gap": 30, "Rushed": 55, "Right": 65}
TIME_EFFECT = {"Possible misconception": 1.0, "Knowledge gap": 1.1, "Rushed": 0.4, "Right": 1.0}

NOISE = {
    "Low": {"confidence": 12, "time": 0.20, "looks_like_another": 0.05},
    "Medium": {"confidence": 25, "time": 0.35, "looks_like_another": 0.15},
    "High": {"confidence": 40, "time": 0.60, "looks_like_another": 0.30},
}


def other_reason(reason, rng):
    return rng.choice([r for r in REASONS if r != reason])


def simulate(noise_level, seed):
    rng = np.random.default_rng(seed)
    noise = NOISE[noise_level]

    ability = rng.normal(0, 1, STUDENTS)
    student_pace = rng.lognormal(0, 0.25, STUDENTS)
    main_reason = rng.choice(REASONS, STUDENTS, p=MAIN_REASON_SHARE)
    difficulty = rng.normal(0, 1, QUESTIONS)
    question_seconds = rng.uniform(40, 120, QUESTIONS)

    rows = []
    for s in range(STUDENTS):
        for q in range(QUESTIONS):
            chance_right = 1 / (1 + np.exp(-(ability[s] - difficulty[q])))
            is_correct = rng.random() < chance_right

            if is_correct:
                true_reason, looks_like = None, "Right"
            else:
                from_main = rng.random() < FROM_MAIN_REASON
                true_reason = main_reason[s] if from_main else other_reason(main_reason[s], rng)
                misleading = rng.random() < noise["looks_like_another"]
                looks_like = other_reason(true_reason, rng) if misleading else true_reason

            confidence = rng.normal(CONFIDENCE_CENTRE[looks_like], noise["confidence"])
            confidence = int(np.clip(round(confidence / 25) * 25, 0, 100))
            seconds = (
                question_seconds[q]
                * student_pace[s]
                * TIME_EFFECT[looks_like]
                * rng.lognormal(0, noise["time"])
            )
            rows.append((s + 1, q + 1, is_correct, confidence, round(seconds, 1), true_reason, main_reason[s]))

    return pd.DataFrame(
        rows,
        columns=["student_id", "question_id", "is_correct", "confidence", "seconds", "true_reason", "main_reason"],
    )
