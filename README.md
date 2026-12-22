# Arts 12 Prep: BSEB Class 12 Arts practice

Question banks and practice papers for Bihar Board (BSEB) Class 12 Arts, in Hindi and English.

- **Subjects:** History, Geography, Political Science, Sociology
- **Each subject:** 300 MCQs and 100 short and long answer questions, by chapter, with answers
- **Papers:** full-length subject papers in the board's pattern, plus 12 mixed practice papers
- **Site:** `index.html` is the whole site in one file
- **Android app:** `apk/Arts12Prep-0.2.apk`

Questions marked "BSEB 20xx" follow topics seen in real past papers. The rest are likely questions.

## Build

```
python3 build/site.py      # data/ -> index.html (written to site/index.html, copy to the repo root)
python3 build/apk.py       # site -> Android assets
cd android && gradle assembleRelease
```

The signing key is not in this repository.
