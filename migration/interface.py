"""Check the historical connector endpoints without inferring a netlist."""
import sys
from decimal import Decimal
from pathlib import Path

from check import PCB, SCH, children, one, parse, pinned, reference, require

P20 = '3cc1affe9901063b3f6a02d5628bd18698304ada89d8e5bfffde3ff600e5782f'
EXPECTED = {
    '1': ('VBUS_OUT', 'VIN'),
    '2': ('VBUS_OUT', 'VIN'),
    '3': ('ATT', 'unconnected-(J5-Pad3)'),
    '4': ('PDOK', 'PDOK'),
    '5': ('GND', 'GND'),
    '6': ('GND', 'GND'),
}


def by_ref(root, kind, ref):
    item, = [x for x in children(root, kind) if reference(x) == ref]
    return item


def terminals(board, ref):
    pads = children(by_ref(board, 'footprint', ref), 'pad')
    require(len(pads) == 6, 'pad multiplicity')
    return {p[1]: one(p, 'net')[1] for p in pads}


def nc_marker(schematic):
    symbol = by_ref(schematic, 'symbol', 'J5')
    x, y, angle = one(symbol, 'at')[1:]
    require(angle == '0' and not children(symbol, 'mirror') and
            one(symbol, 'unit')[1] == '1', 'unsupported J5 transform')
    name = one(symbol, 'lib_id')[1]
    lib, = [s for s in children(one(schematic, 'lib_symbols'), 'symbol') if s[1] == name]
    pin, = [p for unit in children(lib, 'symbol') for p in children(unit, 'pin')
            if one(p, 'number')[1] == '3']
    dx, dy = one(pin, 'at')[1:3]
    # Library Y increases upwards, sheet Y downwards.
    at = (Decimal(x) + Decimal(dx), Decimal(y) - Decimal(dy))
    return sum(tuple(map(Decimal, one(n, 'at')[1:])) == at
               for n in children(schematic, 'no_connect')) == 1


def verify(source, target, marked):
    require(source.keys() == target.keys() == EXPECTED.keys(), 'terminal IDs')
    require({k: (source[k], target[k]) for k in source} == EXPECTED, 'terminal change')
    require(marked, 'missing or duplicate J5.3 NC marker')


if __name__ == '__main__':
    require(len(sys.argv) == 2, 'usage: interface.py pinned-boards-directory')
    boards = Path(sys.argv[1])
    b = boards / 'board-b20-draft'
    verify(terminals(parse(pinned(boards / 'board-p/board-p.kicad_pcb', P20)), 'JOUT1'),
           terminals(parse(pinned(b / 'board-b20-draft.kicad_pcb', PCB)), 'J5'),
           nc_marker(parse(pinned(b / 'board-b20-draft.kicad_sch', SCH))))
    print('Historical JOUT1 and J5 pad labels and J5.3 NC marker matched')
