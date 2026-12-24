"""Dashboard that can be shared. It uses simulated students only."""

import sys
from pathlib import Path

import pandas as pd

from background import NAVY
from workbook import (
    PERCENT, PINK, QUIET, SOFT, SOURCES, WHOLE, Page, action_xml, field, filter_xml, key, pane_xml, ring_sheet,
    save_workbook, sheet_xml, sidebar, simulation_sheets, widths,
)

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from paths import OUTPUTS

FOLDER = OUTPUTS / "simulated_dashboard"
PANELS = [[(14, 360, 182, 110)], [(14, 360, 182, 104)]]

SOURCES["answers"] = (FOLDER / "simulated_answers.csv", {
    "Percent correct": "real", "Percent confident": "real", "Percent right reason": "real",
    "Share of answers": "real", "Answers": "real", "Ring": "real",
}, ["Likely reason", "Answer type", "Result", "How sure", "Reason check"])
SOURCES["trust"] = (FOLDER / "simulated_label_trust.csv", {"Percent right": "real"}, ["Label given"])
SOURCES["sim"] = (FOLDER / "simulated_label_check.csv", {"Percent of mistakes": "real"}, ["True reason"])


def worksheets():
    s = "answers"
    reason = filter_xml(s, "Likely reason", None, shared=True)
    only_mistakes = filter_xml(s, "Kind", ["Mistake"]) + reason
    share, total, right = "sum:Share of answers", "sum:Answers", "sum:Percent right"
    list_rows = ["Student", "Correct", "Likely reason", "Based on", "What to do"]
    return [
        ring_sheet("Correct", "Result", "avg:Percent correct"),
        ring_sheet("Confident mistakes", "How sure", "avg:Percent confident", {"Kind": ["Mistake"]}),
        ring_sheet("Right reason", "Reason check", "avg:Percent right reason", {"Kind": ["Mistake"]}),
        sheet_xml(
            "Who to see", s, "(" + " / ".join(field(s, c) for c in list_rows) + ")", field(s, share),
            [pane_xml(s, "Bar", {"Student": "Student", "Answers that look like": "Answer type", "Share (%)": share},
                      colour="Answer type", size=1)],
            [*list_rows, "Answer type", share], reason, ["Likely reason"],
            axes=[(share, "cols")], formats={share: WHOLE},
            style=widths(s, {"Student": 90, "Correct": 54, "Likely reason": 138, "Based on": 82, "What to do": 122}),
        ),
        sheet_xml(
            "Questions", s, field(s, "Question"), field(s, total),
            [pane_xml(s, "Bar", {"Question": "Question", "Kind of mistake": "Answer type", "Mistakes": total},
                      colour="Answer type", label=total, size=1.4, label_colour="#FFFFFF")],
            ["Question", "Answer type", total], only_mistakes, ["Kind", "Likely reason"], axes=[(total, "cols")],
            sort=f"<sort class='computed' column='{field(s, 'Question')}' direction='DESC' using='{field(s, total)}' />",
            style=widths(s, {"Question": 90}), formats={total: WHOLE},
        ),
        sheet_xml(
            "Mistakes by speed", s, field(s, total), field(s, "Time against usual pace"),
            [pane_xml(s, "Bar", {"Time against usual pace": "Time against usual pace",
                                 "Kind of mistake": "Answer type", "Mistakes": total},
                      colour="Answer type", size=1.2)],
            ["Time against usual pace", "Answer type", total], only_mistakes, ["Kind", "Likely reason"],
            formats={total: WHOLE},
            style="<style-rule element='axis'>"
            f"<format attr='title' class='0' field='{field(s, total)}' scope='rows' value='' /></style-rule>",
        ),
        sheet_xml(
            "How often a label is right", "trust", f"({field('trust', 'Noise')} / {field('trust', 'Label given')})",
            field("trust", right),
            [pane_xml("trust", "Bar", {"Label given": "Label given", "Right (%)": right},
                      colour="Label given", label=right, size=1.2, label_size=12, label_colour="#FFFFFF")],
            ["Noise", "Label given", right], axes=[(right, "cols")], formats={right: PERCENT},
            style=widths("trust", {"Noise": 80, "Label given": 150}),
        ),
        *simulation_sheets(),
    ]


def pages():
    scores = pd.read_csv(OUTPUTS / "simulation" / "summary.csv", index_col=0)

    first = Page("Weekly list")
    sidebar(first)
    first.text((20, 335, 170, 24), ("SHOW ONLY", 9, SOFT, True))
    first.choice((22, 366, 166, 98), "Who to see", "answers", "Likely reason", "checklist")
    first.text((20, 490, 170, 200),
               ("Click a student's bar to see only their answers.\n\n", 10, "#FFFFFF", False),
               ("Cmd-click or Ctrl-click a second bar to see two students together.\n\n", 10, "#FFFFFF", False),
               ("Click the same bar again to go back to all 20.", 10, "#FFFFFF", False))
    first.text((226, 14, 1140, 62), ("20 simulated students to see this week\n", 20, NAVY, True),
               ("SIMULATED DATA. ", 10, PINK, True),
               ("Nobody here is a real student. The 20 lowest marks in a made-up group of 150, at medium noise.",
                10, QUIET, False))
    cards = [
        ("Correct", "Correct answers", "Out of 12 questions for each student shown"),
        ("Confident mistakes", "Confident mistakes", "Pink: sure but wrong. Purple: wrong and unsure."),
        ("Right reason", "Right reason", "Mistakes where the label matches the true reason"),
    ]
    for i, (sheet, title, note) in enumerate(cards):
        x = 224 + i * 390
        first.sheet((x + 6, 90, 116, 116), sheet)
        first.text((x + 128, 112, 236, 76), (title + "\n", 13, NAVY, True), (note, 9, QUIET, False))
    first.text((240, 228, 620, 46), ("Who to see, and why\n", 13, NAVY, True),
               *key(["Possible misconception", "Knowledge gap", "Rushed", "Shaky", "Secure"]))
    first.sheet((236, 274, 636, 356), "Who to see")
    first.text((906, 228, 460, 46), ("Questions they got wrong\n", 13, NAVY, True),
               ("Number of mistakes, by likely reason", 9, QUIET, False))
    first.sheet((902, 274, 466, 356), "Questions")
    first.text((240, 654, 190, 120), ("How fast they answered\n", 13, NAVY, True),
               ("Mistakes by time taken. 1 is the student's usual pace, and under 0.5 is labelled rushed.",
                9, QUIET, False))
    first.sheet((430, 652, 940, 130), "Mistakes by speed")

    second = Page("Does it work")
    sidebar(second)
    second.text((20, 335, 170, 24), ("SIMULATION NOISE", 9, SOFT, True))
    second.choice((22, 366, 166, 92), "Which reasons get mixed up", "sim", "Noise", "radiolist")
    second.text((20, 490, 170, 200),
                ("More noise means confidence and time say less about the true reason.\n\n", 10, "#FFFFFF", False),
                ("The results on real students are in the project's README.", 10, "#FFFFFF", False))
    second.text((226, 14, 1140, 62), ("How often do the rules find the true reason?\n", 20, NAVY, True),
                ("SIMULATED DATA. ", 10, PINK, True),
                ("300 made-up students answering 12 questions, run 200 times at each noise level.", 10, QUIET, False))
    for i, level in enumerate(["Low", "Medium", "High"]):
        x = 224 + i * 390
        second.text((x + 14, 98, 100, 100), (f"{scores.loc['labels_right', level]:.0%}", 24, PINK, True))
        second.text((x + 114, 104, 252, 92), (f"of mistakes given the right reason at {level.lower()} noise\n", 11, NAVY, True),
                    (f"Always guessing the commonest: {scores.loc['always_guess_commonest', level]:.0%}", 9, QUIET, False))
    second.text((240, 228, 540, 46), ("When it names a reason, how often is it right?\n", 13, NAVY, True),
                ("Simulated mistakes, at each noise level", 9, QUIET, False))
    second.sheet((240, 280, 540, 490), "How often a label is right")
    second.text((826, 228, 540, 46), ("Simulated mistakes given the right reason (%)\n", 13, NAVY, True),
                *key(["Knowledge gap", "Possible misconception", "Rushed"]))
    second.sheet((822, 276, 548, 218), "Right labels by noise")
    second.text((826, 524, 540, 46), ("Which reasons get mixed up?\n", 13, NAVY, True),
                ("Each row adds up to 100%. Opens at medium noise; change it on the left.", 9, QUIET, False))
    second.sheet((822, 572, 548, 204), "Which reasons get mixed up")
    return [first, second]


def main():
    all_pages = pages()
    not_speed = [name for name in all_pages[0].sheets if name != "Mistakes by speed"]
    actions = (
        action_xml(1, "Show the chosen students", "Who to see", "Student", ["Who to see"])
        + action_xml(2, "Show the chosen question", "Questions", "Question", not_speed)
    )
    save_workbook(Path(__file__).parent / "simulated_dashboard.twbx", all_pages, worksheets(), actions, PANELS)


if __name__ == "__main__":
    main()
