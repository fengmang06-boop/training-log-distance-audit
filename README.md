# Training log distance audit

## Try it without Python

[Open the free calculator](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta/calculator?utm_source=github) or download [MileDelta-Free.html](MileDelta-Free.html) using **Download raw file** and open it locally in a modern browser. Enter two totals in miles, kilometers, meters or yards. Compare 26.2 mi with 42.195 km to spot a 30.187 m rounding gap. The calculator compares totals only. Use the Python script below for CSVs.

I maintain the calculator and the optional paid MileDelta desktop tool. Neither a payment nor an account is required for these examples. Your numbers stay on your device. The hosted page counts visits and button actions. The downloaded HTML runs offline.

## Run the script

Check how far apart two CSV totals are before you edit a training log. The script reads both files locally with Python 3.9 or newer. It needs no accounts, uploads or extra packages. Start with the fictional exports in this folder.

```sh
python audit.py Garmin.csv Strava.csv
```

Both files have eight activities. The totals are 192.60 and 169.58 km, a difference of **23.02 km**. Removing a possible 6 km duplicate from the shorter log would increase the gap to 29.02 km. Check the other activities before deleting a ride.

## When 503 is really 4.109 km

```sh
python audit.py Mixed.csv Meters.csv
```

The example combines a mile, 500 meters and 2 kilometers. Reading every number as kilometers gives 503. Reading the Unit column gives 1,609.344 + 500 + 2,000 = 4,109.344 meters. Both logs show **4.109 km** after rounding and a zero gap. The first start time is Dec 31 at 23:45 UTC, or Jan 1 at 07:45 in UTC+8. A calendar-year filter applied before conversion would leave out a mile on one side.

## Check your own files

- Work on copies. Use a UTF-8 comma-delimited CSV with a Distance column, nonnegative values and decimal points. Remove thousands separators. Check that both exports cover the same sports and dates in the same time zone.
- For one unlabeled Distance column, the script assumes kilometers. To compare miles against meters, run `python audit.py left.csv right.csv --a-unit mi --b-unit m`.
- For mixed distances, add a Unit or Distance Unit column with km, mi, m or yd on every row. For a fixed unit, use a heading such as Distance (m). Remove command-line unit flags for labeled files. The script stops on missing, unknown or contradictory unit entries. For a mix without labels, identify the original units before comparing.
- With Activity Date, Activity ID and two Distance columns, the script uses the second distance in meters. It stops on missing values. Keep a single labeled distance column for any other layout.
- Only the distance fields and their units are evaluated. Times in the example are for manual inspection. This script sums every row including duplicates, never changes files and cannot establish whether the same activities appear in both logs.

I also make [MileDelta](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta?utm_source=github). The free interactive example lets you try an exclusion. The optional $4.99 offline version pairs activities, adjusts UTC times and exports review files. The Python script works independently. Please keep real workout files out of public issues.
