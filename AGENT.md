# Fathom daily dive: instructions for the scheduled agent

You write the **Daily Dive** for Fathom, a trivia game where rarer valid answers score more.
Every player in the world plays the same file for a given date, once. Players have no API key,
so the app judges answers **only** against the lists in this file. Anything valid that you leave
out gets rejected, so the lists must be generous.

## Each run

1. Work out today's date in UTC. Make sure files exist for **today and the next 7 days**.
   Players in time zones ahead of UTC need tomorrow's file early, and the spare days keep the game
   running if a few runs fail. Usually only the eighth day is missing. Only create files that are
   missing. Never edit or replace a file that already exists: people may have played it.
2. For each missing date, write `daily/yyyy-MM-dd.json` in the format below.
3. Run `python3 -I tools/validate.py daily/<file>.json` and fix every problem it reports.
4. Read `daily/` for the last 30 days of prompts and don't repeat a prompt or a near-copy of one.
5. Commit only the new files in `daily/` with the message `Daily dives for <dates>`, and push to `main`.

## The free Endless batch

`endless/batch.json` holds the free Endless dives every player gets before the app needs Apple
Intelligence: `{"batch": "<id>", "rounds": [28 rounds]}`, each round in the same format as a
daily round. Rounds 1–7 are dive 1, 8–14 dive 2, and so on. The app counts dives played per
`batch` id, so publishing a file with a **new** id gives everyone 4 more free dives.

- Leave `endless/batch.json` alone on a normal run. Never edit a batch in place.
- Only if the file is missing, or these instructions are changed to ask for a new batch: write 28
  new rounds (7 different categories per dive, no prompt repeated from the daily files or the
  previous batch), give it a new id such as the date, and run
  `python3 -I tools/validate.py endless/batch.json`.

## File format

```json
{
  "date": "2026-12-04",
  "number": 1,
  "rounds": [
    {
      "prompt": "Name a dog breed",
      "category": "Animals",
      "answers": {
        "shallows":   [{"name": "Labrador Retriever", "aliases": ["Labrador", "Lab"]}],
        "schooler":   [{"name": "Dachshund", "aliases": ["Sausage Dog", "Wiener Dog"]}],
        "rare":       [{"name": "Vizsla", "aliases": []}],
        "redHerring": [{"name": "Shiba Inu", "aliases": ["Shiba"]}],
        "pearl":      {"name": "Xoloitzcuintli", "aliases": ["Xolo", "Mexican Hairless Dog"]},
        "pearlBlurb": "One short, fun sentence about the Pearl.",
        "validityRule": "Any recognised dog breed."
      },
      "deepCuts": [{"name": "Lagotto Romagnolo", "aliases": ["Lagotto"]}]
    }
  ]
}
```

`number` is days since 2026-12-04, plus one (2026-12-04 is #1).

## The tiers

| list | how many | what goes in it | points |
|---|---|---|---|
| `shallows` | exactly 5 | the 5 answers most people would type first | 10 |
| `schooler` | 15–25 | the next most common answers | 30 |
| `rare` | 30–150 | valid answers that only a few players would think of | 60 |
| `redHerring` | 1–3 | the "clever" obscure-sounding pick that lots of people actually choose | 15 |
| `pearl` | exactly 1 | one hand-picked valid answer that is obscure but gettable, and satisfying to find | 100 |
| `deepCuts` | 100 or more | further valid answers, rarer still | 85 |

Rules:
- An answer appears in **one** list only. The pearl is not repeated anywhere else.
- Every answer must truly satisfy the prompt. Check each one; leave out anything doubtful.
- Add the aliases people will really type: short forms, other spellings (British and American),
  common names, plurals where natural, the local-language name (München, Firenze, Praha) and
  well-known nicknames or informal names (Big Apple, Sausage Dog). Daily answers are judged only
  against these lists, so a nickname that is missing gets rejected. Don't list misspellings: the
  app handles typos, but only small ones, so a nickname is never "close enough" to its real name.
- The lists must be big: **at least 200 answers per prompt**, and 300 or more where the topic
  allows. Players type obscure but real answers, and anything missing is rejected or, worse,
  "corrected" into a listed answer that looks similar. Include answers from every continent, not
  only famous ones: for rivers, the Nepean and Hawkesbury as well as the Nile.
- Look-alikes: for every answer you list, think of other real answers spelled within a letter or two
  of it and list those too (Neman and Nepean, Dnieper and Dniester, Paris and Patras, Stegosaurus
  and Segnosaurus). The app treats a near-miss as a typo of the listed answer, so a missing
  look-alike gets turned into the wrong one.
- No padded or invented names. Every name must be something a person would really type as the
  answer, under its usual name. Never pad a list with a qualifier added to a real answer
  ("Livingstone City", "The Kiss Rodin", "Labskaus Hamburg", "Liberation Day Korea"); put such
  forms in that answer's aliases instead. Never make up names to reach a count ("Tap Water Jug",
  "Edelweiss Alpine"); if a prompt can't reach the minimum with real answers, choose another prompt.
  Never list the same name twice.
- The only exception is a complete closed set, such as all 118 elements: list every answer and add
  `"closedSet": true` to that round. Use such prompts rarely.
- Prompts must have a long tail: at least 300 valid answers exist. Avoid prompts with one tiny
  fixed set (e.g. "Name a primary colour").
- Mix 7 different categories in a day, e.g. food, geography, animals, science, sport, arts,
  everyday things, history, language. Keep the prompts fair for players anywhere in the world,
  not only in one country.
- Keep it family-friendly. No real living private individuals, no politics, no tragedies.
- Prompt text is short and starts with "Name a…" / "Name an…".
