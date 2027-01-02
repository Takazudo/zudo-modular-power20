import unittest

from check import HERE, LOCK, compare, json, pinned


class Inventory(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((HERE / 'placements.json').read_text())
        self.lock = json.loads(LOCK.read_text())['positions']

    def test_comparison(self):
        delta = compare(self.rows, self.lock)
        self.assertEqual(len(delta['outside']), 47)
        self.assertEqual(delta['moved'], 'C19 C23 C30 C32 CSO3 Q50 Q51 Q52 Q55 Q61 R33 R4 R54 R76 R8 RX12 RX5'.split())
        self.assertEqual(delta['rotated'], 'C19 CSO3 Q51 Q55 RX12 RX5'.split())

    def test_duplicate_uuid(self):
        self.rows['J5'][0] = self.rows['J6'][0]
        with self.assertRaisesRegex(ValueError, 'identity'):
            compare(self.rows, self.lock)

    def test_missing_locked_reference(self):
        self.rows['UNKNOWN'] = self.rows.pop('C1')
        with self.assertRaisesRegex(ValueError, 'lock coverage'):
            compare(self.rows, self.lock)

    def test_wrong_revision(self):
        with self.assertRaisesRegex(ValueError, 'revision'):
            pinned(LOCK, '0' * 64)
