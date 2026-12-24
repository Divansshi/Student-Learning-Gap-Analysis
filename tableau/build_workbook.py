"""Dashboard for the real students. Keep the result private: the data licence doesn't allow sharing it."""

import sys
from pathlib import Path

import pandas as pd

from background import NAVY
from workbook import (
    PINK, QUIET, SOFT, SOURCES, WHOLE, Page, action_xml, field, filter_xml, key, pane_xml, ring_sheet, save_workbook,
    sheet_xml, sidebar, simulation_sheets, widths,
)

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from paths import OUTPUTS, STUDENT_LEVEL

FOLDER = STUDENT_LEVEL / "dashboard"
MISTAKES = ["Possible misconception", "Knowledge gap"]
PANELS = [[(14, 360, 182, 130)], [(14, 374, 182, 162), (14, 580, 182, 104)]]

SOURCES["answers"] = (FOLDER / "weekly_answers.csv", {
    "Week": "date", "Percent correct": "real", "Percent scored": "real", "Percent confident": "real",
    "Share of scored answers": "real", "Answers": "real", "Ring": "real",
}, ["Likely reason", "Answer type", "Result", "Confidence score"])
SOURCES["who"] = (FOLDER / "who_check.csv", {"Went on to struggle": "real", "Students flagged": "integer"}, ["Method"])
SOURCES["sim"] = (FOLDER / "simulated_label_check.csv", {"Percent of mistakes": "real"}, ["True reason"])


def worksheets():
    s = "answers"
    reason = filter_xml(s, "Likely reason", None, shared=True)
    only_mistakes = filter_xml(s, "Answer type", MISTAKES) + reason
    share, total = "sum:Share of scored answers", "sum:Answers"
    list_rows = ["Student", "Correct", "Likely reason", "Based on", "What to do"]
    flagged, struggled = "Students flagged", "sum:Went on to struggle"
    return [
        ring_sheet("Correct", "Result", "avg:Percent correct"),
        ring_sheet("Confident mistakes", "Answer type", "avg:Percent confident", {"Answer type": MISTAKES}),
        ring_sheet("Confidence given", "Confidence score", "avg:Percent scored"),
        sheet_xml(
            "Who to see", s, "(" + " / ".join(field(s, c) for c in list_rows) + ")", field(s, share),
            [pane_xml(s, "Bar", {"Student": "Student", "Answers that look like": "Answer type", "Share (%)": share},
                      colour="Answer type", size=1)], [*list_rows, "Answer type", share],
            filter_xml(s, "Answer type", [*MISTAKES, "Shaky", "Secure"]) + reason, ["Answer type", "Likely reason"],
            axes=[(share, "cols")], formats={share: WHOLE},
            style=widths(s, {"Student": 74, "Correct": 54, "Likely reason": 138, "Based on": 78, "What to do": 146}),
        ),
        sheet_xml(
            "Topics", s, field(s, "Topic"), field(s, total),
            [pane_xml(s, "Bar", {"Topic": "Topic", "Kind of mistake": "Answer type", "Mistakes": total},
                      colour="Answer type", label=total, size=1.4, label_colour="#FFFFFF")],
            ["Topic", "Answer type", total], only_mistakes, ["Answer type", "Likely reason"], axes=[(total, "cols")],
            sort=f"<sort class='computed' column='{field(s, 'Topic')}' direction='DESC' using='{field(s, total)}' />",
            style=widths(s, {"Topic": 190}), formats={total: WHOLE},
        ),
        sheet_xml(
            "Mistakes by week", s, field(s, total), field(s, "Week"),
            [pane_xml(s, "Bar", {"Week starting": "Week", "Kind of mistake": "Answer type", "Mistakes": total},
                      colour="Answer type", size=1.2)], ["Week", "Answer type", total],
            only_mistakes, ["Answer type", "Likely reason"], formats={total: WHOLE, "Week": "*d mmm"},
            style="<style-rule element='axis'>"
            f"<format attr='title' class='0' field='{field(s, total)}' scope='rows' value='' /></style-rule>",
        ),
        sheet_xml(
            "Does the list work", "who", field("who", struggled), field("who", "Method"),
            [pane_xml("who", "Bar", {"Method": "Method", "Went on to struggle": struggled},
                      colour="Method", label=struggled, size=0.6, label_size=14)], ["Method", struggled],
            filter_xml("who", flagged, [20]), [flagged], axes=[(struggled, "rows")],
            sort=f"<sort class='computed' column='{field('who', 'Method')}' direction='DESC' using='{field('who', struggled)}' />",
            formats={struggled: "n#,##0.0;-#,##0.0"},
        ),
        *simulation_sheets(),
    ]


def pages():
    checks = pd.read_csv(OUTPUTS / "why" / "checks.csv", index_col=0)["value"]
    who = pd.read_csv(OUTPUTS / "who" / "comparison.csv").set_index(["students", "method"])["struggled_of_20"]
    who = who["All eligible students"]

    first = Page("Weekly list")
    sidebar(first)
    first.text((20, 335, 170, 24), ("SHOW ONLY", 9, SOFT, True))
    first.choice((22, 366, 166, 118), "Who to see", "answers", "Likely reason", "checklist")
    first.text((20, 510, 170, 200),
               ("Click a student's bar to see only their answers.\n\n", 10, "#FFFFFF", False),
               ("Cmd-click a second bar to see two students together.\n\n", 10, "#FFFFFF", False),
               ("Click the same bar again to go back to all 20.", 10, "#FFFFFF", False))
    first.text((226, 14, 1140, 62), ("20 students to see this week\n", 20, NAVY, True),
               ("Real, anonymous Eedi answers, 23 December 2019 to 16 February 2020. "
                "Reasons are clues for a teacher, not a diagnosis.", 10, QUIET, False))
    cards = [
        ("Correct", "Correct answers", "Out of every answer given by the students shown"),
        ("Confident mistakes", "Confident mistakes", "Pink: sure but wrong. Purple: wrong and unsure."),
        ("Confidence given", "Confidence given", "Answers with a score. Only these can get a reason."),
    ]
    for i, (sheet, title, note) in enumerate(cards):
        x = 224 + i * 390
        first.sheet((x + 6, 90, 116, 116), sheet)
        first.text((x + 128, 112, 236, 76), (title + "\n", 13, NAVY, True), (note, 9, QUIET, False))
    first.text((240, 228, 620, 46), ("Who to see, and why\n", 13, NAVY, True),
               *key(["Possible misconception", "Knowledge gap", "Shaky", "Secure"]))
    first.sheet((236, 274, 636, 356), "Who to see")
    first.text((906, 228, 460, 46), ("Topics to work on\n", 13, NAVY, True),
               ("Number of labelled mistakes", 9, QUIET, False))
    first.sheet((902, 274, 472, 356), "Topics")
    first.text((240, 654, 190, 110), ("When it happened\n", 13, NAVY, True),
               ("Labelled mistakes, by the week starting on each date", 9, QUIET, False))
    first.sheet((430, 652, 940, 130), "Mistakes by week")

    second = Page("Does it work")
    sidebar(second)
    second.text((20, 335, 170, 40), ("STUDENTS A TEACHER HAS TIME FOR", 9, SOFT, True))
    second.choice((22, 380, 166, 150), "Does the list work", "who", "Students flagged", "radiolist")
    second.text((20, 556, 170, 24), ("SIMULATION NOISE", 9, SOFT, True))
    second.choice((22, 586, 166, 92), "Which reasons get mixed up", "sim", "Noise", "radiolist")
    second.text((226, 14, 1140, 62), ("Can a teacher trust the list and the reasons?\n", 20, NAVY, True),
                ("Change the number of students or the noise on the left.", 10, QUIET, False))
    facts = [
        (f"{who['Lowest marks first']:.0f} of 20", "flagged students went on to struggle",
         f"Picking at random finds {who['Picking at random']:.0f}. Real students."),
        (f"{checks['same_main_reason']:.0%}", "had the same main reason a month later",
         f"Chance alone would give {checks['expected_by_chance']:.0%}. Real students."),
        (f"{checks['confident_on_90pct_or_more']:.0%}", "of the misconception group are nearly always confident",
         "So the label may partly be confidence style."),
    ]
    for i, (number, words, note) in enumerate(facts):
        x = 224 + i * 390
        second.text((x + 14, 98, 120, 100), (number, 20, PINK, True))
        second.text((x + 134, 104, 232, 92), (words + "\n", 11, NAVY, True), (note, 9, QUIET, False))
    second.text((240, 228, 540, 46), ("Real students: how many flagged students went on to struggle?\n", 13, NAVY, True),
                ("Average over 1,000 random groups of 150 students", 9, QUIET, False))
    second.sheet((240, 280, 540, 490), "Does the list work")
    second.text((826, 228, 540, 46), ("Simulated students: mistakes given the right reason (%)\n", 13, NAVY, True),
                *key(["Knowledge gap", "Possible misconception", "Rushed"]))
    second.sheet((822, 276, 548, 218), "Right labels by noise")
    second.text((826, 524, 540, 46), ("Simulated students: which reasons get mixed up?\n", 13, NAVY, True),
                ("Each row adds up to 100%. Opens at medium noise; change it on the left.", 9, QUIET, False))
    second.sheet((822, 572, 548, 204), "Which reasons get mixed up")
    return [first, second]


def main():
    all_pages = pages()
    not_weeks = [name for name in all_pages[0].sheets if name != "Mistakes by week"]
    actions = (
        action_xml(1, "Show the chosen students", "Who to see", "Student", ["Who to see"])
        + action_xml(2, "Show the chosen topic", "Topics", "Topic", not_weeks)
    )
    save_workbook(STUDENT_LEVEL / "student_learning_gaps.twbx", all_pages, worksheets(), actions, PANELS)


if __name__ == "__main__":
    main()
