"""Compare exported distance totals locally. No external dependencies."""
import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path
import re

METERS = {key: Decimal(n) for key, n in
          [('km', '1000'), ('mi', '1609.344'), ('m', '1'), ('yd', '0.9144')]}
ALIASES = {
    code: unit for unit, names in {
        'km': 'km kilometer kilometers kilometre kilometres 公里 千米',
        'mi': 'mi mile miles 英里',
        'm': 'm meter meters metre metres 米',
        'yd': 'yd yds yard yards 码 碼',
    }.items() for code in names.split()
}
UNIT_HEADERS = {'unit', 'units', 'distance unit', 'distance units', 'distanceunit',
                'distanceunits', '单位', '單位', '距离单位', '距離單位', '里程单位', '里程單位'}
DISTANCE = re.compile(r'(?:distance|距离|距離|里程)(?:\s*\((km|mi|m|yd|公里|米|英里)\))?')


def audit(filename, unit=None):
    """Return row counts by unit, total kilometers and mode. Fail on partial data."""
    with Path(filename).open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.reader(stream, strict=True)
        header = [h.strip().lower().replace('_', ' ') for h in next(rows, [])]
        fields = [(i, DISTANCE.fullmatch(h)) for i, h in enumerate(header)]
        fields = [(i, m.group(1)) for i, m in fields if m]
        units = [i for i, h in enumerate(header) if h in UNIT_HEADERS]
        dual = (len(fields) == 2 and 'activity date' in header and 'activity id' in header
                and all(header[i] == 'distance' for i, _ in fields))
        if len(fields) != 1 and not dual:
            raise ValueError('Keep one Distance column or the Strava Distance pair')
        if len(units) > 1 or (dual and units):
            raise ValueError('Keep one Distance column with one matching Unit column')
        index, label = fields[-1]
        fixed = 'm' if dual else ALIASES.get(label)
        if unit and (units or (fixed and fixed != unit)):
            raise ValueError('Remove the unit flag for labeled data')
        default = fixed or unit or 'km'
        mode = ('per row' if units else 'second Distance in m' if dual else
                'header' if fixed else 'flag' if unit else 'assumed km')
        counts = Counter()
        meters = Decimal(0)
        for row in rows:
            if not row:
                continue
            line = rows.line_num
            if len(row) != len(header):
                raise ValueError(f'Column count differs on line {line}')
            code = default
            if units:
                code = ALIASES.get(row[units[0]].strip().lower())
                if not code:
                    raise ValueError(f'Use km, mi, m or yd on line {line}')
                if fixed and code != fixed:
                    raise ValueError(f'Unit conflicts with the header on line {line}')
            raw = row[index].strip()
            if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,9})?', raw):
                raise ValueError(f'Check distance on line {line}. Use a decimal point and no separators')
            meters += Decimal(raw) * METERS[code]
            counts[code] += 1
        if not counts:
            raise ValueError('No activities found')
        return counts, meters / 1000, mode


def read(filename, unit=None):
    counts, total, _ = audit(filename, unit)
    return sum(counts.values()), total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for side in ['a', 'b']:
        parser.add_argument(side)
        parser.add_argument('--' + side + '-unit', choices=METERS,
                            help='Unit for one unlabeled Distance column (default km)')
    args = parser.parse_args()
    results = []
    for side, path, unit in [('A', args.a, args.a_unit), ('B', args.b, args.b_unit)]:
        try:
            results.append(audit(path, unit))
        except UnicodeError:
            parser.error(f'{side} needs UTF-8 text')
        except OSError:
            parser.error(f'{side} could not be opened. Check the file path and permissions')
        except (ValueError, csv.Error) as exc:
            parser.error(f'{side} — {exc}')
    for side, (counts, total, mode) in zip('AB', results):
        details = ', '.join(f'{n} x {u}' for u, n in sorted(counts.items()))
        print(f'{side}: {sum(counts.values())} rows, {total:.3f} km ({mode}, {details})')
    gap = results[0][1] - results[1][1]
    print(f'A - B: {gap:+.3f} km')
    if gap and abs(gap) < Decimal('0.0005'):
        print('The difference is below display precision. Check the original distances.')


if __name__ == '__main__':
    main()
