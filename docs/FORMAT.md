# File formats

Everything on the site is generated from plain-text files in `data/` by `python3 tools/build.py`.
Run `python3 tools/check.py data/pyq/<file>.txt` after writing a question file: it must print `OK`.

## Question files: `data/pyq/<id>.txt` (real papers) and `data/practice/<id>.txt` (our own questions)

Header lines start with `#` and come first:

```
# id: net-2025-12-p2
# title: UGC NET English, December 2025
# exam: UGC NET                 (UGC NET or MP SET)
# cycle: December 2025
# paper: 2                      (1 = General Paper, 2 = English)
# held: 5 January 2026, first shift
# key: NTA final answer key, as given on the source page
# source: https://...           (where the paper was read)
# complete: yes                 (or: no, 57 of 100; or: no, questions 1-5 left out because ...)
```

Then the questions, in the order of the paper:

```
N: 12
U: 8
T: Aristotle, Poetics
Q: In the *Poetics*, which element does Aristotle call the soul of tragedy?
a) Character
b) Plot
c) Thought
d) Spectacle
ANS: b
EXP: Aristotle ranks plot (mythos) first and calls it the soul of tragedy; character comes second.
```

- `N:` the question's number in the original paper. For a subject paper use 1-100, not 51-150.
- `U:` unit number of the syllabus, 1-10. See the lists below.
- `T:` a short topic, 2-6 words: the author and work, or the concept.
- `Q:` may run over several lines. Put lists and statements on their own lines. Use `*title*` for titles of works.
  Two-column "match the list" questions and data tables are written as rows with `|`:
  `| A. Habitus | I. Pierre Bourdieu |` (the first row of a data table is its header; start that row with `|!`).
- Options are always four lines, `a)` to `d)`. The paper's options 1-4 or A-D become a-d in the same order.
- `ANS:` one letter. `ANS: b/c` if the final key accepts two. `ANS: x` if the question was dropped (then EXP says so).
- `EXP:` one to three sentences in our own words: why the answer is right, and what the tempting wrong options are.
  If you think the key is doubtful, keep the key's answer and end with a sentence that starts `Check:`.
- `P:` a passage or a set of data shared by the questions that follow. It lasts until the next `P:`; `P: end` clears it.
- Lines starting with `//` are comments.

### Units of Paper 1
1 Teaching Aptitude, 2 Research Aptitude, 3 Comprehension, 4 Communication, 5 Mathematical Reasoning and Aptitude,
6 Logical Reasoning, 7 Data Interpretation, 8 Information and Communication Technology,
9 People, Development and Environment, 10 Higher Education System

### Units of Paper 2 (English)
1 Drama, 2 Poetry, 3 Fiction and short story, 4 Non-fictional prose, 5 Language: concepts, theories, pedagogy; English in use,
6 English in India: history, evolution, futures, 7 Cultural Studies, 8 Literary Criticism (up to World War II),
9 Literary Theory post World War II, 10 Research Methods and Materials in English

## Notes: `data/notes/<id>.md`

Front matter (`title`, `paper`, `unit`, `desc`), then Markdown with `## ` sections. Extra blocks:

    ```mindmap        first line is the centre; indent children by 2 spaces per level
    ```flow           steps separated by " > "
    ```box Title      a callout

An optional `data/notes/<id>.hi.md` with the same number of `## ` sections holds the Hindi version.

## Flashcards: `data/cards/<deck>.txt`

First line `# title: ...`, then one card per line: `front | back`.
