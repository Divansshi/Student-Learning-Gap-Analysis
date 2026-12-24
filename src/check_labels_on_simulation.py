from concurrent.futures import ProcessPoolExecutor
from itertools import product

import pandas as pd

from labels import add_pace, label_answer, main_reason
from paths import OUTPUTS
from simulate import NOISE, REASONS, simulate

RUNS = 200
OUT = OUTPUTS / "simulation"


def label_mistakes(answers):
    # drop the true reasons so the rules can't use them
    visible = add_pace(answers.drop(columns=["true_reason", "main_reason"]))
    answers = answers.copy()
    answers["label"] = [
        label_answer(c, conf, pace)
        for c, conf, pace in zip(visible["is_correct"], visible["confidence"], visible["pace"])
    ]
    return answers[~answers["is_correct"]]


def one_run(noise_level, seed):
    mistakes = label_mistakes(simulate(noise_level, seed))
    right = mistakes["label"] == mistakes["true_reason"]

    students = mistakes.groupby("student_id").agg(
        true_main=("main_reason", "first"), label_main=("label", main_reason)
    )
    named = students[students["label_main"].isin(REASONS)]

    score = {
        "noise": noise_level,
        "seed": seed,
        "mistakes": len(mistakes),
        "labels_right": right.mean(),
        "always_guess_commonest": mistakes["true_reason"].value_counts(normalize=True).max(),
        "students_given_a_main_reason": len(named) / len(students),
        "main_reason_right": (named["label_main"] == named["true_main"]).mean(),
    }
    for reason in REASONS:
        score[f"found: {reason}"] = right[mistakes["true_reason"] == reason].mean()
        score[f"correct when labelled: {reason}"] = right[mistakes["label"] == reason].mean()

    mix_up = mistakes.groupby(["true_reason", "label"]).size().rename("mistakes").reset_index()
    return score, mix_up.assign(noise=noise_level)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    noise_levels, seeds = zip(*product(NOISE, range(RUNS)))
    with ProcessPoolExecutor() as pool:
        scores, mix_ups = zip(*pool.map(one_run, noise_levels, seeds, chunksize=20))

    scores = pd.DataFrame(scores)
    scores.to_csv(OUT / "scores_by_run.csv", index=False)

    numbers = scores.drop(columns=["seed"]).groupby("noise", sort=False)
    summary = numbers.mean().T
    summary.round(3).to_csv(OUT / "summary.csv")

    mix_ups = pd.concat(mix_ups).groupby(["noise", "true_reason", "label"], sort=False)["mistakes"].sum().reset_index()
    total = mix_ups.groupby(["noise", "true_reason"])["mistakes"].transform("sum")
    mix_ups["share_of_true_reason"] = (mix_ups["mistakes"] / total).round(3)
    mix_ups.to_csv(OUT / "mix_ups.csv", index=False)

    print(summary.round(3).to_string())
    print(numbers["labels_right"].quantile([0.025, 0.975]).unstack().round(3).to_string())
    print(mix_ups.pivot_table(index=["noise", "true_reason"], columns="label", values="share_of_true_reason", sort=False).to_string())


if __name__ == "__main__":
    main()
