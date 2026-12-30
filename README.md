# Training log distance audit

A small, offline Python check for two training CSVs. No dependencies, credentials or file uploads. Try the fictional Garmin and Strava exports here first.

```sh
python audit.py Garmin.csv Strava.csv
```

Both files have eight activities. The totals are 192.60 and 169.58 km. The difference is **23.02 km**. Removing the 6 km duplicate candidate from the shorter file would increase that difference to 29.02 km. Check which side is missing a ride before changing your log.

For your own exports, make sure date coverage and sports agree. Use UTF-8 comma-delimited files with a Distance column and decimal points. The default unit is kilometers. For miles use `--a-unit mi` or `--b-unit mi`. For two Distance columns with Activity Date and Activity ID, the second is read as meters. Mixed-unit files require separate runs. Rows are summed as supplied. No activity matching or account changes.

I also make [MileDelta](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta?utm_source=github). Its free interactive example shows what happens when you exclude a possible duplicate. The optional $4.99 offline version matches activities, handles local time offsets and exports review files. This script works on its own. Please keep real workout files out of public issues.
