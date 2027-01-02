import unittest

from peer import PCB, P20, P20_SCH, SOURCE, compare, decode


class Peer(unittest.TestCase):
    def setUp(self):
        self.peer = dict(product='zudo-modular-power20', source_directory='boards/board-b20-draft',
                         JOUT1_mates='J5', pcb_sha256=PCB, pins_from_1={
                             'J5': ['VIN', 'VIN', 'NC', 'PDOK', 'GND', 'GND'],
                             'P1': ['NC', 'PDOK', 'GND', 'NC']})
        self.contract = dict(version=1, product='zudo-pd-board20', revision='r3', source=SOURCE,
                             pcb_sha256=P20, schematic_sha256=P20_SCH, peer=self.peer,
                             pins_from_1={'JOUT1': ['VBUS_OUT', 'VBUS_OUT', 'ATT', 'PDOK', 'GND', 'GND']})
        compare(self.contract)

    def test_changed_bytes(self):
        with self.assertRaisesRegex(ValueError, 'digest'):
            decode(b'{}')

    def test_board_revision(self):
        self.peer['pcb_sha256'] = P20
        with self.assertRaisesRegex(ValueError, 'CAD revision'):
            compare(self.contract)

    def test_probe_owner(self):
        self.contract['pins_from_1']['P1'] = self.peer['pins_from_1']['P1']
        with self.assertRaisesRegex(ValueError, 'B20 probe'):
            compare(self.contract)

    def test_att_not_connected(self):
        self.peer['pins_from_1']['J5'][2] = 'ATT'
        with self.assertRaisesRegex(ValueError, 'J5 contact'):
            compare(self.contract)

    def test_att_present_on_source(self):
        self.contract['pins_from_1']['JOUT1'][2] = 'NC'
        with self.assertRaisesRegex(ValueError, 'JOUT1 contact'):
            compare(self.contract)
