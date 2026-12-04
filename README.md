# fathom-daily

The shared Daily Dive feed for the Fathom iPhone app.

- `daily/yyyy-MM-dd.json`: one file per day, the same for every player.
- `endless/batch.json`: the free Endless dives (4 dives, 28 prompts). A copy ships in the app;
  a new `batch` id here gives every player 4 more.
- `AGENT.md`: instructions for the scheduled cloud agent that writes the files.
- `tools/validate.py`: checks a file before it is published (`python3 -I tools/validate.py daily/*.json endless/batch.json`).

The app downloads `https://raw.githubusercontent.com/nimalrathna/fathom-daily/main/daily/<date>.json`
(see `DailyFeed.defaultBase` in the app). Files are never edited after publishing.
