"""Compare only project placement metadata. Never emit raw CAD or library geometry."""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCK = HERE.parent / 'scripts/pcb/zudo-modular-power20/placement-lock.json'
PCB = '03ca5a249de03a7e755951bcb5a45742dab201d00ddd0205a1d9d620ed2e7da5'
SCH = '6e6c550b932d60b52af37e9247aea2393d8e239f7db21e45e4ca7101c35cf9f5'
J5 = ['VIN', 'VIN', 'unconnected-(J5-Pad3)', 'PDOK', 'GND', 'GND']
MECHANICAL = 'FID1 FID2 FID3 H1 H2 H3 H4 H5 H6 H7'.split()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, 'input revision mismatch')
    return data.decode()


def parse(text):
    # Only called after checking the complete pinned bytes.
    stack = [[]]
    for match in re.finditer(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+', text):
        token = match[0]
        if token == '(':
            stack.append([])
        elif token == ')':
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(token.strip('"'))
    require(len(stack) == len(stack[0]) == 1, 'invalid expression')
    return stack[0][0]


def children(node, key):
    return [v for v in node if isinstance(v, list) and v[0] == key]


def one(node, key):
    item, = children(node, key)
    return item


def reference(node):
    ref, = [p[2] for p in children(node, 'property') if p[1] == 'Reference']
    return ref


def extract(folder):
    board = parse(pinned(folder / 'board-b20-draft.kicad_pcb', PCB))
    schematic = parse(pinned(folder / 'board-b20-draft.kicad_sch', SCH))
    parts = children(board, 'footprint')
    symbols = children(schematic, 'symbol')
    counts = [len(parts), sum(len(children(p, 'pad')) for p in parts),
              *(len(children(board, k)) for k in ('segment', 'via', 'zone')),
              len(symbols), sum(len(children(s, 'pin')) for s in symbols)]
    require(counts == [308, 905, 3582, 840, 12, 300, 866], 'inventory mismatch')
    placements = {}
    for part in parts:
        ref = reference(part)
        require(ref not in placements and one(part, 'layer')[1] == 'F.Cu', 'reference or side')
        xy = list(map(float, one(part, 'at')[1:]))
        placements[ref] = [one(part, 'uuid')[1], *xy, *([0] if len(xy) == 2 else [])]
        if ref == 'J5':
            pads = sorted(children(part, 'pad'), key=lambda p: p[1])
            require([p[1] for p in pads] == list('123456'), 'J5 pad IDs')
            require([one(p, 'net')[1] for p in pads] == J5, 'J5 nets')
    refs = set(map(reference, symbols))
    flags = {reference(s) for s in symbols if one(s, 'lib_id')[1] == 'zudo-pd:PWR_FLAG'}
    require(len(refs) == 300 and flags == refs - placements.keys() == {'#FLG001', '#FLG002'},
            'schematic references')
    require(placements.keys() - refs == set(MECHANICAL), 'board-only references')
    return placements


def compare(rows, lock):
    require(len(rows) == len({v[0] for v in rows.values()}) == 308, 'identity')
    require(len(lock) == 261 and lock.keys() <= rows.keys(), 'lock coverage')
    require('J5' in rows, 'missing connector')
    moved = sorted(k for k, v in lock.items() if rows[k][1:3] != v[:2])
    rotated = sorted(k for k, v in lock.items() if (rows[k][3] - v[2]) % 360)
    return dict(outside=sorted(rows.keys() - lock.keys()), moved=moved, rotated=rotated)


if __name__ == '__main__':
    require(len(sys.argv) in (1, 2), 'usage: check.py [pinned-board-directory]')
    lock = json.loads(pinned(LOCK, 'e05ed24a6085d92c6b9f6ebc66e88e46f610a8e9618ddc1e8fe3088cbef7cabf'))
    rows = json.loads(pinned(HERE / 'placements.json', '82d36a71362a44e67b12483c2b3e3d5c4732d3fe8db6cb77dcc74a633a13e4c0'))
    if len(sys.argv) == 2:
        require(rows == extract(Path(sys.argv[1])), 'placement mismatch')
    print(json.dumps(compare(rows, lock['positions']), indent=2))
    print('Pinned CAD compared' if len(sys.argv) == 2 else 'Offline inventory only')
