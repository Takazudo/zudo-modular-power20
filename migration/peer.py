"""Consume the exact public P20 contract. Only the optional local mode reads CAD."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen

from check import PCB, SCH, children, one, parse, pinned, require
from interface import EXPECTED, P20, by_ref, nc_marker, terminals, verify

COMMIT = 'fa4b47d027633d8393a31799049fca09248778f2'
URL = f'https://raw.githubusercontent.com/Takazudo/zudo-pd-board20/{COMMIT}/contracts/interface.json'
DIGEST = 'e9687653042a3e2d41a57a7b38e29baf2a5b0a7524da8bcd55b977b1b26cd02d'
SOURCE = 'Takazudo/zudo-pd@f700caa21759c2ef99a6296e100664f996eb4b43'
P20_SCH = 'a69c9d0741cb0313932ca5c1f5daf7c0a20a1e380dcdb054b7ad4597dcbed4e5'
PROBE = ['NC', 'PDOK', 'GND', 'NC']


def decode(raw):
    require(hashlib.sha256(raw).hexdigest() == DIGEST, 'P20 contract digest')
    return json.loads(raw)


def compare(contract):
    require((contract['version'], contract['product'], contract['revision'], contract['source'])
            == (1, 'zudo-pd-board20', 'r3', SOURCE), 'P20 revision')
    peer = contract['peer']
    require((contract['pcb_sha256'], contract['schematic_sha256'], peer['pcb_sha256'])
            == (P20, P20_SCH, PCB), 'CAD revision')
    require((peer['product'], peer['source_directory'], peer['JOUT1_mates'])
            == ('zudo-modular-power20', 'boards/board-b20-draft', 'J5'), 'peer identity')
    pins = contract['pins_from_1']
    require('P1' not in pins and peer['pins_from_1']['P1'] == PROBE, 'B20 probe row')
    pairs = [EXPECTED[str(i)] for i in range(1, 7)]
    require(pins['JOUT1'] == [p for p, _ in pairs], 'JOUT1 contact')
    require(peer['pins_from_1']['J5'] == ['NC' if i == 3 else b
                                         for i, (_, b) in enumerate(pairs, 1)], 'J5 contact')


def local(boards):
    b = boards / 'board-b20-draft'
    p = boards / 'board-p'
    pinned(p / 'board-p.kicad_sch', P20_SCH)
    board = parse(pinned(b / 'board-b20-draft.kicad_pcb', PCB))
    verify(terminals(parse(pinned(p / 'board-p.kicad_pcb', P20)), 'JOUT1'),
           terminals(board, 'J5'), nc_marker(parse(pinned(b / 'board-b20-draft.kicad_sch', SCH))))
    pads = children(by_ref(board, 'footprint', 'P1'), 'pad')
    labels = {pad[1]: one(pad, 'net')[1] for pad in pads}
    require(len(pads) == 4 and labels == {
        '1': 'unconnected-(P1-SCL-Pad1)', '2': PROBE[1],
        '3': PROBE[2], '4': 'unconnected-(P1-NC-Pad4)'}, 'P1 pad labels')


if __name__ == '__main__':
    require(len(sys.argv) in (1, 3), 'usage: peer.py [contract-file boards-directory]')
    if len(sys.argv) == 1:
        with urlopen(URL, timeout=30) as response:
            compare(decode(response.read(65537)))
        print('P20 contract matched (CAD not read)')
    else:
        compare(decode(Path(sys.argv[1]).read_bytes()))
        local(Path(sys.argv[2]))
        print('P20 contract and pinned historical endpoints matched')
