import unittest

from interface import verify


class Interface(unittest.TestCase):
    def setUp(self):
        self.p = dict(zip('123456', ['VBUS_OUT', 'VBUS_OUT', 'ATT', 'PDOK', 'GND', 'GND']))
        self.b = dict(zip('123456', ['VIN', 'VIN', 'unconnected-(J5-Pad3)', 'PDOK', 'GND', 'GND']))

    def test_historical_labels(self):
        verify(self.p, self.b, True)

    def test_att_connected(self):
        self.b['3'] = 'ATT'
        with self.assertRaisesRegex(ValueError, 'terminal change'):
            verify(self.p, self.b, True)

    def test_missing_marker(self):
        with self.assertRaisesRegex(ValueError, 'NC marker'):
            verify(self.p, self.b, False)

    def test_missing_pdok(self):
        del self.p['4']
        with self.assertRaisesRegex(ValueError, 'terminal IDs'):
            verify(self.p, self.b, True)
