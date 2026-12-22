# How the subject paper files are written (notes for writers)

One file per paper: `data/papers/<subject>_pN.txt`, subject = history, geography, polsci or sociology.
Write it as `<subject>_pN.draft` and rename to `.txt` only when it is complete and checked: the site build reads every `.txt`.
Copy the layout (first line, chapter lines, records, tags) from the newest finished paper of the same subject.

- First line `@PAPER|N`. Then `#C|<chapter number>` before the questions of each chapter; the chapter list runs once for MCQs and once for the subjective part.
- MCQ: `M|tag|question en|question hi|opt en~opt hi;opt;opt;opt|A`. The right option is always written first; the build shuffles.
- Subjective: `S|S or L|tag|question en|question hi|answer en|answer hi` (S short, L long).
- No `;` or `|` inside any text. A past-paper tag such as P24 only when the question was really seen in that year's paper.

Counts per paper:
- History, Political Science, Sociology: 100 MCQ, 30 short, 8 long.
- Geography: 70 MCQ, 20 short, 6 long, with the map question as in geography_p1.

Content: BSEB Class 12 Arts, Hindi and English, every chapter covered, questions most likely to come in the exam.
All questions are new: not in the 300 + 100 bank and not in another paper.
`research/exam_match.md` lists real questions the banks missed. Its answers marked [?] are not confirmed.
Check with `python3 build/dupchk.py data/papers/<subject>_pN.draft 0.75 0.45` from /mnt/project-files/mcq. It skips other papers' drafts, so also look at the drafts of the same subject.
