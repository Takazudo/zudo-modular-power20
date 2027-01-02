# Modular Power 20 V

20 V conversion design. J5 pin 3 is unconnected.

Alongside the documentation, this repository contains eight files from the historical B20 design.

- `boards/zudo-modular-power20/zudo-modular-power20.kicad_pro` holds KiCad project settings. The project and sheet names and two root sheet UUID references changed during transfer.
- Beside the project file, `fp-lib-table` and `sym-lib-table` use the `zudo-pd` alias and project-relative paths. The footprint path resolves to `footprints/kicad/zudo-power.pretty/`. The symbol path points to the missing `symbols/zudo-pd.kicad_sym`.
- The footprint directory contains three independently drawn footprints for HSOP-8, SOIC-8 and VSSOP-8. Their 3D model references remain in the files, but the models are absent.
- `scripts/pcb/zudo-modular-power20/placement-lock.json` contains 261 historical placement records. These placements have not been validated in this repository.
- `scripts/pcb/zudo-modular-power20/load_cases.py` preserves the original load cases and steady-state loss model for desk calculations. The reporting scripts that used it are absent.

Static checks compared the project settings and verified that the Python file matches the historical source byte for byte. The transfer involved no KiCad run or helper execution. There are no bench measurements here.

The referenced schematic, PCB layout, component generators, symbol library, firmware, models and manufacturing package are absent. These files alone cannot reproduce the board or establish readiness for fabrication, assembly or release.

[Historical source revision](https://github.com/Takazudo/zudo-pd/tree/f700caa21759c2ef99a6296e100664f996eb4b43) · [Repository](https://github.com/Takazudo/zudo-modular-power20)

The documentation origin is `https://zudo-modular-power20.zudolab.dev`.

## B20 placement comparison

With Python 3.10+ on a clean checkout, run `python3 -B migration/check.py` and
`python3 -B -m unittest discover -s migration`. These offline checks use the
eight transferred files' placement lock and a separate derived inventory.
They verify pinned bytes and list every difference by reference.

To repeat the full source comparison, supply a local directory containing
`board-b20-draft.kicad_pcb` and `board-b20-draft.kicad_sch` from
`boards/board-b20-draft/` at the historical revision linked above.
Run `python3 -B migration/check.py /path/to/board-b20-draft` outside CI.
Keep those inputs outside the checkout. The checker verifies both SHA-256
digests before parsing. It never writes the source files.

`migration/placements.json` records only project placement data keyed by
reference, with the footprint UUID, X and Y in mm and rotation in degrees.
All 308 footprints are on F.Cu. The 261 historical lock IDs are present,
but 17 positions differ, including six with different orientations modulo
360°. The other 47 footprints are outside the lock. The checker lists them
under `outside`. The board has 298 references in common with the schematic,
plus H1–H7 and FID1–FID3. The two schematic-only symbols are power flags.

The full comparison checks 905 pads, 3,582 segments, 840 vias, 12 board
zones, 300 symbols, 866 pins and J5 pad net names. The unconnected pad name
alone cannot prove schematic connectivity. Embedded libraries, geometry and
models are excluded from the inventory. This check gives no evidence of
a matched netlist, Board P fit, cooler clearance, ZPG rendering or electrical
performance. The historical lock remains unchanged.

## Historical Board P r3 and B20 interface

Run `python3 -B migration/interface.py /path/to/boards` with the same pinned
B20 pair and `board-p/board-p.kicad_pcb` under that directory. This checks
the historical [PD20 pair](https://github.com/Takazudo/zudo-pd/blob/f700caa21759c2ef99a6296e100664f996eb4b43/doc/src/content/docs/architecture/pd20.md)
by terminal number. Each file must match its pinned SHA-256.

| Terminal | Board P r3 JOUT1 | B20 J5 |
| --- | --- | --- |
| 1 and 2 | VBUS_OUT | VIN |
| 3 | ATT | Unconnected |
| 4 | PDOK | PDOK |
| 5 and 6 | GND | GND |

The checker locates the no-connect marker at J5 pin 3 in the schematic.
CI tests the comparison with synthetic inputs. Neither check establishes
physical mating, a verified netlist or compatibility with a later Board P
revision. The [P20 r3 contract](https://github.com/Takazudo/zudo-pd-board20/blob/fa4b47d027633d8393a31799049fca09248778f2/contracts/interface.json)
pins the two endpoint maps. P1 belongs to B20 and carries NC, PDOK, GND and NC
in pin order. Run `python3 -B migration/peer.py` with network access to repeat
the CI check. It verifies the public contract's SHA-256 before comparing
the product identities, source hashes, connector and pin order.

For local verification, save the linked raw JSON outside the checkout and run
`python3 -B migration/peer.py /path/to/interface.json /path/to/boards`.
Include `board-p/board-p.kicad_sch` alongside the three inputs above.
This checks all four CAD file hashes, the two layouts' terminal labels,
the J5.3 marker and B20 P1 pad labels. The P20 schematic is hash-checked only.
No product rendering, network continuity or hardware operation is certified. The disabled-output back-feed report and outstanding
hardware tests remain unresolved.

## Local documentation checks

Use Node 26.15.1 and pnpm 11.5.2.

```sh
pnpm install --frozen-lockfile --strict-peer-dependencies
pnpm check
pnpm build
pnpm check:links
node --test scripts/deployment.test.mjs
export GITHUB_SHA="$(git rev-parse HEAD)"
echo "$GITHUB_SHA" > doc/dist/revision.txt
pnpm exec cf deploy ./doc/dist --dry-run --no-provision
node scripts/verify-site.mjs
```

These checks cover local documentation only. Circuit validation and publication review remain separate.

## Documentation deployment

Pull requests and main pushes validate the public build without Cloudflare credentials. Main pushes archive the checked site. The production job verifies the archive checksum, compares every prebuilt asset with the archive contents, checks the current main revision and publishes to `zudo-modular-power20-docs`. Only the publish step reads `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` from `zudo-modular-power20-docs-production`. The custom domain must already be bound. CI never provisions DNS.

The initial deployment accepts only the reviewed dashboard template at its original deployment and version IDs with 100% traffic. Later deployments require the latest version to be a single CLI rollout marked with an ancestor revision. Never override a conflict or traffic split. After publication, CI checks the homepage, project page, assets, missing-page response and `/revision.txt` against the checked files. For rollback, coordinate restoration of the previous verified Worker version with the operator and reconcile remote state before resuming.

## Template provenance

The documentation host adapts the [default template](https://github.com/Takazudo/zudo-circuit-doc/tree/1a1fa15921cb7e6af1da392a58ef82775b356af1/packages/create-zudo-circuit-doc/templates/default). Its MIT notice is preserved in [LICENSE.template](LICENSE.template). This notice covers the template materials only.
