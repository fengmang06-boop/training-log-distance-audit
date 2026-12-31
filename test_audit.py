import csv
from decimal import Decimal
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from audit import audit, read, differences, describe, _scan
from collections import Counter

ROOT = Path(__file__).resolve().parent


class AuditTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name, 'log.csv')

    def put(self, data):
        self.file.write_text(data, encoding='utf-8-sig')
        return self.file

    def test_worked_examples(self):
        self.assertEqual(read(ROOT/'Garmin.csv'), (8, Decimal('192.60')))
        self.assertEqual(read(ROOT/'Strava.csv'), (8, Decimal('169.58')))

    def test_unit_headings_and_conflicts(self):
        for token,expected in [('m', '0.001'), ('MILES', '1.609344'),
                               ('yd', '0.0009144'), ('公里', '1')]:
            for label in ['Distance [{}]', 'distance_{}', '距離 ( {} )', '里程  {}']:
                self.assertEqual(read(self.put(label.format(token)+'\n1'))[1],Decimal(expected))
        self.assertEqual(read(self.put('Distance,Distance  Unit\n1,mi'))[1],Decimal('1.609344'))
        for heading in ['Distance [km]', 'Distance_m', 'Distance (miles)', 'Distance [m)',
                        'Distance (unknown)', 'Distance [ ]', '距离(千米)', 'Distance Adjusted']:
            with self.subTest(heading=heading), self.assertRaises(ValueError):
                audit(self.put('Distance,'+heading+'\n1000,1'))
        with self.assertRaises(ValueError):
            audit(self.put('Distance [miles],Unit\n1,km'))
        with self.assertRaises(ValueError):
            audit(self.put('Distance [m]\n1000'),'mi')

    def test_ambiguous_heading_stops_both_reports(self):
        for position in [0,1]:
            files=[str(ROOT/'Garmin.csv')]*2
            files[position]=str(self.put('Distance,Distance [km],Title\n1000,1,Private run'))
            r=subprocess.run([sys.executable,str(Path(__file__).with_name('audit.py')),*files,
                              '--breakdown'],capture_output=True)
            self.assertEqual((r.returncode,r.stdout),(2,b''))
            self.assertIn(b'Keep one Distance',r.stderr)
            self.assertNotIn(b'Private run',r.stderr)
        for name in ('Mixed.csv', 'Meters.csv'):
            self.assertEqual(read(ROOT/name), (3, Decimal('4.109344')))

    def test_no_mutation_and_multiline_titles(self):
        path = self.put('Distance,Title,Unit\n1,"Hills,\nPart 2",Miles\n100,Pool,yd\n')
        original = path.read_bytes()
        self.assertEqual(read(path), (2, Decimal('1.700784')))
        self.assertEqual(path.read_bytes(), original)

    def test_equal_totals_hide_different_lengths(self):
        a = _scan(self.put('Distance,Unit\n3,km\n7000,m\n5,km\n5000,m'), None, True)
        b = _scan(self.put('Distance (m)\n4000\n6000\n5000\n5000'), None, True)
        self.assertEqual((a[1], b[1]), (20, 20))
        self.assertEqual(differences(a[3], b[3]), ({3000: 1, 7000: 1}, {4000: 1, 6000: 1}))

    def test_repeated_lengths_zero_and_cross_unit_cancellation(self):
        a = _scan(self.put('Distance,Unit\n0,m\n1,mi\n1760,yd'), None, True)[3]
        b = _scan(self.put('Distance (m)\n1609.344'), None, True)[3]
        self.assertEqual(differences(a, b), ({0: 1, Decimal('1609.344'): 1}, {}))
        self.assertIn('  1 x 0 m', list(describe(a, b)))
        self.assertIn('Different activities', ' '.join(describe(a, a)))
        self.assertEqual(a[Decimal('1609.344')], 2)

    def test_preserves_small_differences_after_large_totals(self):
        path = self.put('Distance,Unit\n999999999999.999999999,mi\n0.000000001,yd')
        self.assertEqual(read(path)[1], Decimal('1609343999999.9999999983915704'))
        self.assertIsNone(_scan(path, None, False)[3])

    def test_breakdown_bounds_and_privacy(self):
        path = self.put('Distance,Title\n' + ''.join(f'{n},Private run\n' for n in range(10, 20)))
        args = [sys.executable, str(Path(__file__).resolve().with_name('audit.py')),
                str(path), str(ROOT/'Meters.csv'), '--breakdown']
        result = subprocess.run(args, capture_output=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn(b'2 more distinct distances', result.stdout)
        self.assertNotIn(b'Private', result.stdout + result.stderr)
        self.put('Distance,Title\n1,Private\ninvalid,Secret')
        result = subprocess.run(args, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')
        self.assertNotIn(b'Secret', result.stderr)

    def test_differences_against_independent_row_cancellation(self):
        rng = random.Random(31)
        for _ in range(1200):
            a, b = ([rng.randrange(15) for _ in range(rng.randrange(30))] for side in 'AB')
            left, right = Counter(a), Counter(b)
            for item in a.copy():
                if item in b:
                    a.remove(item)
                    b.remove(item)
            self.assertEqual(differences(left, right), (Counter(a), Counter(b)))

    def test_units_and_flags(self):
        self.assertEqual(read(self.put('Distance\n1\n'), 'mi')[1], Decimal('1.609344'))
        self.assertEqual(read(self.put('距离,距离单位\n200,米\n2,公里'))[1], Decimal('2.2'))
        with self.assertRaises(ValueError):
            audit(ROOT/'Mixed.csv', 'km')
        with self.assertRaises(ValueError):
            audit(ROOT/'Meters.csv', 'km')

    def test_stop_on_uncertain_rows(self):
        for data in ('', 'Distance\n', 'Distance,Distance\n1,1', 'Distance\n"4,125"',
                     'Distance,Unit\n1,\n', 'Distance,Unit\n500,furlongs',
                     'Distance (m),Unit\n1,mi', 'Distance,Unit,Units\n1,m,m',
                     'Distance\n-1', 'Distance\nNaN', 'Distance\n1e5000',
                     'Distance\n"5', 'Distance\n1,0', 'Distance\n1_000',
                     'Activity Date,Activity ID,Distance,Distance\n2027-01-01,33,1,'):
            with self.subTest(data=data), self.assertRaises((ValueError, csv.Error)):
                audit(self.put(data))

    def test_seeded_integer_tenths_of_a_millimeter(self):
        randomizer = random.Random(11)
        factors = {'km': 10000000, 'm': 10000, 'mi': 16093440, 'yd': 9144}
        lines = ['Distance,Distance_Unit']
        tenths = 0
        for _ in range(1000):
            n, unit = randomizer.randrange(10000), randomizer.choice(list(factors))
            lines.append(f'{n},{unit}')
            tenths += n * factors[unit]
        self.assertEqual(read(self.put('\n'.join(lines))), (1000, Decimal(tenths)/10000000))

    def test_error_hides_titles_and_partial_totals(self):
        path = self.put('Distance,Unit,Title\n1,m,Home\n2,?,Private ride')
        result = subprocess.run([sys.executable, str(Path(__file__).resolve().with_name('audit.py')), str(ROOT/'Mixed.csv'),
                                 str(path)], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')
        self.assertIn(b'line 3', result.stderr)
        self.assertNotIn(b'Private ride', result.stderr)


if __name__ == '__main__':
    unittest.main()
