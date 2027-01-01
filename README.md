# MP SET and UGC NET JRF: English and Paper 1

A free study site for two exams with one preparation: **MP SET 2027** (tentatively 7 March 2027) and **UGC NET JRF**, in English literature.

Every page can be read in Hindi, English or both, in a light or a dark theme.

Open `index.html` in a browser, or use the live site on GitHub Pages. Nothing to install; scores and ticks stay in the browser.

| Page | What it holds |
|---|---|
| `exams.html` | Pattern, eligibility, age limit, cut-offs, and how JRF differs from NET |
| `syllabus.html` | Full syllabus of Paper 1 and English, with ticks |
| `timeline.html` | Dates, each marked confirmed, tentative or not announced |
| `learn/` | 174 lessons: every topic from the start, the method for each kind of question, worked real questions, practice |
| `plan.html` | Day-by-day plan to MP SET, then week by week to NET |
| `notes/` | Notes for every unit, and quick tables |
| `pyq/` | Real papers from 2011 to 2026, year by year, as timed tests with explanations |
| `doubts.html` | Past questions whose keyed answer looks doubtful, and why |
| `practice.html`, `mock.html`, `revision.html`, `flashcards.html`, `search.html`, `trends.html` | Practice by unit, mock papers, spaced revision, cards, search, what the papers ask |

## Editing

Everything is generated from `data/`. Formats are in [`docs/FORMAT.md`](docs/FORMAT.md).

```
pip install markdown
python3 tools/check.py        # checks the question files
python3 tools/check_learn.py  # checks the lessons
python3 tools/check_hi.py     # checks the Hindi against the English
python3 tools/build.py        # rebuilds every page
```

## Rules for the content

- A question marked as a past question is a real one, reworded, with its exam, date and shift. Our own practice questions are kept apart and labelled.
- Notes and explanations are written for this site. Works still in copyright are summarised, not quoted at length.
- Nothing personal about any reader is stored in the repository.
