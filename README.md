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

The reserved documentation origin is `https://zudo-modular-power20.zudolab.dev`. This tree has no deployment workflow.

## Local documentation checks

Use Node 26.15.1 and pnpm 11.5.2.

```sh
pnpm install --frozen-lockfile --strict-peer-dependencies
pnpm check
pnpm build
pnpm check:links
```

These checks cover local documentation only. Circuit validation and publication review remain separate.

## Template provenance

The documentation host adapts the [default template](https://github.com/Takazudo/zudo-circuit-doc/tree/1a1fa15921cb7e6af1da392a58ef82775b356af1/packages/create-zudo-circuit-doc/templates/default). Its MIT notice is preserved in [LICENSE.template](LICENSE.template). This notice covers the template materials only.
