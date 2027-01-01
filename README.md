# Training log distance audit

**Missing a mile on January 1?** Try [the year cutoff check](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta/calculator?utm_source=github&utm_campaign=newyear#cutoff) with a run starting December 31 at 23:45 UTC. In Shanghai it starts January 1 at 07:45. For a one-mile run, switching the annual cutoff shifts 1.609344 km between years. [Reproduce it with the sample CSVs](#year-boundary) before editing any activities.

## Try it without Python

[Open the free calculator](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta/calculator?utm_source=github) or download [MileDelta-Free.html](MileDelta-Free.html) using **Download raw file** and open it locally in a modern browser. Enter two totals in miles, kilometers, meters or yards. Compare 26.2 mi with 42.195 km to spot a 30.187 m rounding gap. You can also check which day, month or year gets a UTC activity. Use the Python script below for CSVs.

I maintain the calculator and the optional paid MileDelta desktop tool. Neither a payment nor an account is required for these examples. Your numbers stay on your device. The hosted page counts visits and button actions. The downloaded HTML runs offline.

## Why did a one-mile run show up as one kilometer?

An extra space in `Distance  Unit` used to make the script ignore the unit column. A second heading such as `Distance [km]` could also be overlooked. If you used either layout with the old script or the MileDelta 1.1 desktop file, recheck your totals using the updated script or desktop build 1.1.1. The ZIP filename stays the same. Check the version inside the extracted HTML.

Download [OneMile.csv](OneMile.csv) and [OneMileMeters.csv](OneMileMeters.csv). Both files describe the same fictional run. The first uses a two-space unit heading. The second uses brackets.

```sh
python audit.py OneMile.csv OneMileMeters.csv --breakdown
```

One mile equals 1,609.344 meters. Both totals display as **1.609 km**, with no excess distances. If your CSV has `Distance,Distance [km]` and the row reads `1000,1`, the two numbers might use different units. The script now stops before showing either total. Verify the original export and keep just the intended column in a copy. For example, use `Distance [m]` for the 1000-meter value. Only the original two-column Strava format described below has special handling.

Headings such as `Distance_m`, `Distance [m]` and `Distance (meters)` all specify meters. Unknown headings beginning with Distance, 距离, 距離 or 里程 stop the import. Rename unrelated fields in a copy. Unit conflicts also stop the script. The desktop tool lists conflicting rows as excluded. Check these rows before comparing totals.

## Both logs say 20 km. What changed?

Each of these fictional logs lists four runs. The totals agree even though two distances differ and the last two starts need review. Follow the dates by eye or download [FourRuns.csv](FourRuns.csv) and [OtherFour.csv](OtherFour.csv) to check the numbers locally.

| Start in the same time zone | FourRuns | OtherFour | What to check |
|---|---:|---:|---|
| Dec 1, 07:00 | 3 km | 4 km | A is shorter by 1 km |
| Dec 3, 07:00 | 7 km | 6 km | A is longer by 1 km |
| Dec 5, 07:00 | 5 km | 5 km | Two nearby starts in B make pairing ambiguous |
| Dec 5, 07:00:20 | — | 5 km | Check the recording source before deciding whether this is a copy |
| Dec 7, 07:00 | 5 km | — | Check date coverage and sync status |
| Total | 20 km | 20 km | The distance gap is zero |

```sh
python audit.py FourRuns.csv OtherFour.csv --breakdown
```

The free script converts each distance to meters, then cancels equal lengths one occurrence at a time. It leaves **7,000 and 3,000 m in A** and **6,000 and 4,000 m in B**. The four 5 km entries cancel in the distance check. Look at their dates to see why a zero balance can hide a problem.

Use `--breakdown` for a local check of exact values. It lists up to eight of the longest remaining lengths on each side with their counts. It keeps a count per distinct distance in memory. With no flag the script streams totals only. Rounding, split activities and pauses can all affect the result. Even identical counts for every distance cannot verify dates or identify duplicate workouts. Keep the original exports.

For a separate row-by-row check, we opened the same files in the [optional $4.99 offline tool](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta?utm_source=github). With both clocks aligned and a two-minute window, it pairs the first two runs, leaves three Dec 5 rows unresolved and shows Dec 7 in A only. The two possible copies in B are already included in the unresolved group. No activity is removed. You can do the same check manually using the table above.

![Desktop result for the fictional files. Both logs have 20 km, with two pairs and two possible copies.](FourRuns-result.png)

The pair differences of +1 km and −1 km cancel. The unresolved group has one 5 km entry in A and two in B, for a net −5 km. The Dec 7 run adds +5 km to A, bringing the difference back to zero.

## Year boundary

[Check a UTC start](https://offline-tools.comet-mink-8698.chatgpt.site/miledelta/calculator?utm_source=github#cutoff) or use the offline HTML above. Start with the fictional exports [Mixed.csv](Mixed.csv) and [Meters.csv](Meters.csv). Both contain the same three runs.

| Start in UTC | Start in Shanghai | Distance | Counts in 2027 by UTC | Counts in 2027 locally |
|---|---|---|---|---|
| Dec 31, 2026 23:45 | Jan 1, 2027 07:45 | 1 mi | No | Yes |
| Jan 1, 2027 01:00 | Jan 1, 2027 09:00 | 500 m | Yes | Yes |
| Jan 1, 2027 01:04 | Jan 1, 2027 09:04 | 2 km | Yes | Yes |

1. Compare 2.5 km with 4.109344 km. The difference is exactly 1.609344 km, or one mile.
2. Enter `2026-12-31T23:45Z`, choose Asia/Shanghai and keep the one-mile distance. The local start moves into 2027. That accounts for the gap in these files. A matching distance alone cannot identify a missing activity in your own logs.
3. Convert the UTC column before filtering. Count the first row in the same year on both sides. Each log now has three runs and 4.109344 km. Never convert the local timestamps in Meters.csv a second time.

Use the activity start time for this check. Where a service splits a workout or assigns it to its end date, review that rule first. The calculator handles one UTC timestamp at a time with your browser's time zone data. It cannot infer the original zone of an unlabeled time. The Python script sums rows without converting dates. The optional desktop tool compares individual activities in two exports.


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
