# Shakynto Studio

Makes one short anime style story in Bangla every day and sends it to the Shakynto channel on YouTube.

The job in `.github/workflows/daily.yml` writes a story, edits it, checks that it is fit to publish, draws the pictures, records the voice, makes the video and uploads it as private with a publishing time of 19:00 in Dhaka. Until that time it can be stopped in YouTube Studio. Every video is marked as made with AI.

- Two shorts a day: change `TIMES = [19]` in `studio.py` to `TIMES = [13, 20]`.
- An extra long video: Actions, Daily short, Run workflow, and give the minutes.
- Pause everything: Actions, Daily short, the menu with three dots, Disable workflow.

Keys are in one repository secret, `SHAKYNTO_SETTINGS`. They are never in the files.
