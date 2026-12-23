# CNC and 3D Projects

CNC and 3D printing projects, one folder each.

| Project | Description |
|---|---|
| [AltMill_Spoilboard](AltMill_Spoilboard/) | Two-layer T-track spoilboard for the Sienci AltMill MK2 4x4: parametric Python generator, CAD, DXF, G-code and build guides |

## Warning: measure your own machine first

These files were made for one specific machine. The dimensions, travel limits, work offsets and G-code match its measured reach, controller settings, material thickness and hardware. **Do not run the G-code or cut from the DXF files as they are.** Measure your own machine and materials, update the parameters in the scripts, regenerate the files, and check every toolpath (simulate it, then run it in the air) before cutting. Wrong values can crash the machine, ruin material or injure someone. Use at your own risk.

## License

- **Scripts** (`*.py`): [MIT](LICENSE-MIT)
- **Everything else** (CAD, STL, DXF, SVG, G-code, images, guides and other documentation): [CC BY 4.0](LICENSE-CC-BY-4.0). Credit "igorek24" with a link to this repository, and say if you made changes.

Copyright (c) 2026 igorek24
