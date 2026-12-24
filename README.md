<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=F8A5C2&height=160&section=header&text=Student%20Learning%20Gap%20Analysis&fontSize=40&fontColor=ffffff&fontAlignY=36&desc=Who%20needs%20help%20this%20week%2C%20and%20why&descSize=16&descAlignY=58" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/DuckDB-SQL-FFF000?style=for-the-badge&logo=duckdb&logoColor=black" />
  <img src="https://img.shields.io/badge/pandas-3.0-150458?style=for-the-badge&logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/scikit--learn-1.10-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Tableau-Public-E97627?style=for-the-badge&logo=tableau&logoColor=white" />
</p>

<p align="center">
  A teacher has time to see 20 students this week. This project picks which 20, suggests a likely reason for each student's mistakes, and tests both steps on real maths quiz answers and on simulated students.
</p>

<p align="center">
  <a href="https://public.tableau.com/app/profile/divansshi.mukunthan/viz/StudentLearningGapAnalysissimulateddata/Weeklylist"><img src="https://img.shields.io/badge/▶_Live_demo-Tableau_Public-F8A5C2?style=for-the-badge" /></a>
</p>

---

## 🎬 Demo

<p align="center">
  <a href="https://public.tableau.com/app/profile/divansshi.mukunthan/viz/StudentLearningGapAnalysissimulateddata/Weeklylist"><img src="docs/demo/simulated-dashboard.png" alt="Dashboard listing 20 simulated students, with a likely reason and an action for each, the questions they got wrong and how fast they answered" width="880" /></a>
</p>

<p align="center">
  <sub>Every student in the live demo is made up. Click a student's bar to see only their answers, or open "Does it work" to see how often the reasons were right.</sub>
</p>

---

## ✨ What it does

Two students can have nearly the same mark and need different help. One is confident but has misunderstood a topic. The other knows they don't know it.

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🙋 Who</h3>
      <ul>
        <li>Compares four ways of choosing 20 students</li>
        <li>Checks who really struggled over the next 28 days</li>
        <li>Averages over 1,000 random groups of 150 students</li>
      </ul>
    </td>
    <td width="33%" valign="top">
      <h3>🔎 Why</h3>
      <ul>
        <li>Labels each mistake using how sure the student was and how fast they answered</li>
        <li>Shows how many mistakes the reason is based on</li>
        <li>Says "not enough to say" below three labelled mistakes</li>
      </ul>
    </td>
    <td width="33%" valign="top">
      <h3>📋 What to do</h3>
      <ul>
        <li>Suggests one action for each student</li>
        <li>Shows the topics their mistakes come from</li>
        <li>Puts it all in an interactive Tableau dashboard</li>
      </ul>
    </td>
  </tr>
</table>

---

## 📊 What I found

### Who to see

Lowest marks first is hard to beat. These are averages for 20 flagged students, and "struggled" means under 50% correct in the next 28 days.

| Way of choosing 20 students | Went on to struggle |
|---|---|
| Picking at random | 5.2 |
| Points rule | 14.0 |
| **Lowest marks first** | **15.1** |
| Logistic regression | 15.4 |

My points rule lost to lowest marks. The regression won by about a quarter of a student in each list, which isn't enough to justify a model teachers can't check. The dashboard uses lowest marks.

### Why they made mistakes

Wrong and confident suggests a misconception. Wrong and unsure suggests a knowledge gap. For 1,119 real students with enough data, the main reason was the same in the next 28 days for 80% of them, against 52% expected by chance.

That doesn't prove the reasons are right. Of the students labelled "possible misconception", 53% were confident on at least 90% of all their answers, so the label is partly picking up students who are always confident.

### Testing the reasons on simulated students

Real data doesn't say why a student got something wrong, so I simulated students whose reasons are known. **These numbers are about made-up students.**

| Noise in the simulation | Mistakes given the right reason | Always guessing the commonest reason |
|---|---|---|
| Low | 80% | 38% |
| Medium | 63% | 38% |
| High | 49% | 38% |

Rushing was the hardest to spot. Even with low noise the rules found 56% of rushed mistakes. A student who rushes most questions has a fast "usual pace", so their rushed answers don't stand out.

---

## ⚙️ How it works

```mermaid
flowchart LR
    A[(15.9 million<br/>Eedi answers)] --> B[One row per student<br/>from the last 56 days]
    B --> C{Four ways of<br/>choosing 20}
    C --> D[Check who struggled<br/>in the next 28 days]
    A --> E[Label each mistake]
    E --> F[Main reason<br/>and action]
    S[300 simulated<br/>students] --> G[Check labels against<br/>the true reasons]
    D --> H([Tableau dashboard])
    F --> H
    G --> H
```

The rules are checked in this order, and the first match wins:

| | Pattern | Label | Action |
|:-:|---|---|---|
| ⏱️ | Wrong, and under half the student's usual time | **Rushed** | Practise pacing and checking |
| 💭 | Wrong and confident (75 or more out of 100) | **Possible misconception** | Reteach the idea |
| 🧩 | Wrong and not confident | **Knowledge gap** | Go over the basics |
| 🌱 | Right and not confident | **Shaky** | Short practice set |
| ✅ | Right and confident | **Secure** | None |

- **A pretend "today".** The analysis stands on 17 February 2020. Anything after that date is only used to check the list.
- **Rules before results.** I wrote the cut-offs and the simulation settings down before looking at any results. They are in [docs/01-decisions-made-first.md](docs/01-decisions-made-first.md), with a log of later changes.
- **The product side** is in [docs/02-product-memo.md](docs/02-product-memo.md): what I'd build and how I'd test it with teachers.

---

## 🗃️ Data

The real data is from the [NeurIPS 2020 Education Challenge](https://eedi.com/projects/neurips-education-challenge) by Eedi ([guide](https://arxiv.org/abs/2007.12061)): 15.9 million answers from 118,971 students. It is licensed CC BY-NC-ND 4.0, so this repo doesn't include the data, any rows about individual students or the dashboard built from them. The code rebuilds them from the original download.

The simulation is 300 made-up students answering 12 questions each, run 200 times at each noise level.

### ⚠️ Limits

- Only 9.5% of Eedi answers have a confidence score, and students who give one may differ from those who don't.
- Eedi has no timing, so "rushed" has only been tested on simulated students.
- The groups of 150 are random students from across Eedi. A real teacher's students share classes and topics.
- Students who stopped using Eedi before the 28 days were up may be missing from the check.
- If a student answered a question twice, Eedi kept only the later answer.
- A reason is a clue for the teacher and could be wrong.

---

## 🚀 Run it locally

You need Python 3.13 or later and about 3 GB of free space.

```bash
git clone https://github.com/Divansshi/Student-Learning-Gap-Analysis.git
cd Student-Learning-Gap-Analysis
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Simulated students only** (no download needed). The finished dashboard is already in the repo as `tableau/simulated_dashboard.twbx`, and these commands rebuild it:

```bash
python src/check_labels_on_simulation.py
python src/simulated_dashboard.py
python tableau/build_simulated_workbook.py
```

Open it in Tableau and choose Window > Presentation Mode, so the page buttons work.

**Everything:**

1. Download the dataset from the [Eedi page](https://eedi.com/projects/neurips-education-challenge). Put `train_task_1_2.csv`, `answer_metadata_task_1_2.csv`, `question_metadata_task_1_2.csv` and `subject_metadata.csv` in `data/raw/`.
2. Run `sh run_all.sh`. It takes about two minutes.
3. Open `data/student_level/student_learning_gaps.twbx` in Tableau and choose Window > Presentation Mode.

---

## 🧪 Tests

```bash
python -m pytest -q
```

11 tests check the label rules, including the exact cut-offs, ties and missing confidence scores.

---

## 🧰 Tech stack

| Layer | Tools |
|---|---|
| **Data** | DuckDB SQL |
| **Analysis** | Python, pandas, NumPy, scikit-learn |
| **Dashboard** | Tableau, built from code with the Tableau Hyper API |
| **Testing** | pytest |

<details>
<summary><b>📁 Project structure</b></summary>

<br/>

```
sql/                                loads Eedi and builds one row per student
src/
  who.py                            compares the ways of choosing 20 students
  labels.py                         the reason rules
  why.py                            labels real students and makes the dashboard data
  simulate.py                       makes the simulated students
  check_labels_on_simulation.py     tests the rules on them
  simulated_dashboard.py            data for the simulated dashboard
tableau/
  build_workbook.py                 dashboard for the real students (kept private)
  build_simulated_workbook.py       dashboard for the simulated students
  simulated_dashboard.twbx          that dashboard, ready to open
  workbook.py                       parts both dashboards share
  background.py                     draws the sidebar and cards
tests/                              checks on the reason rules
docs/                               decisions, product memo and demo screenshot
outputs/                            summary results
```

</details>

---

## 🔭 What's next

- [ ] Compare each answer with the student's own usual confidence, so confident students aren't over-labelled
- [ ] Compare speed with the whole class as well as the student's own pace
- [ ] Run a small pilot that asks students why they got each question wrong
- [ ] Test with teachers whether seeing the reasons improves results

---

<p align="center">
  Built by <b>Divansshi Mukunthan</b><br/>
  <a href="https://www.linkedin.com/in/divansshiii">LinkedIn</a> · <a href="https://github.com/Divansshi">GitHub</a>
</p>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=F8A5C2&height=100&section=footer" />
</p>
