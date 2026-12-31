import csv
from decimal import Decimal
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from audit import audit, read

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
        for name in ('Mixed.csv', 'Meters.csv'):
            self.assertEqual(read(ROOT/name), (3, Decimal('4.109344')))

    def test_no_mutation_and_multiline_titles(self):
        path = self.put('Distance,Title,Unit\n1,"Hills,\nPart 2",Miles\n100,Pool,yd\n')
        original = path.read_bytes()
        self.assertEqual(read(path), (2, Decimal('1.700784')))
        self.assertEqual(path.read_bytes(), original)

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
        result = subprocess.run([sys.executable, str(ROOT/'audit.py'), str(ROOT/'Mixed.csv'),
                                 str(path)], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')
        self.assertIn(b'line 3', result.stderr)
        self.assertNotIn(b'Private ride', result.stderr)


if __name__ == '__main__':
    unittest.main()
