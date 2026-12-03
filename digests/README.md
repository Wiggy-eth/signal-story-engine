# digests/

Where the scheduled sweep lands. Each file is one run of
`tools/signal_sweep.py`, committed by the workflow in
`.github/workflows/signal-sweep.yml`.

Empty until the first scheduled run. The schedule is Mondays, 13:12 UTC —
08:12 in Toronto through the winter, 09:12 through the summer, because GitHub's
cron does not follow daylight saving.

To produce one now without waiting: Actions → signal sweep → Run workflow.
Tick *dry run* to see the output without committing it.
