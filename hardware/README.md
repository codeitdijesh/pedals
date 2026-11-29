# Hardware

[Planned] This directory is reserved for KiCad schematics, PCB layouts, and enclosure CAD. Hardware assembly and layout are future milestones. See the [architecture notes](../docs/architecture.md) and [starter BOM](../docs/bom.csv) for current design candidates.

## Schematic blocks

- [Planned] Guitar input jack, protection, high-impedance buffer, bias, and input filtering.
- [Planned] ADC/DAC or integrated codec, audio clocks, and digital audio interface.
- [Planned] Compute module, programming/debug connector, and reset.
- [Planned] DAC output filtering, level matching, output driver, and output jack.
- [Planned] Bypass path, footswitch, status LED, and pots or encoders.
- [Planned] 9 V input protection, analog and digital rail regulation and filtering, decoupling, and chassis grounding.
- [Planned] Enclosure CAD for jack and control positions, mounting holes, and board clearance.

## Design choices

- [Evaluating] TODO: Choose the input buffer and output driver. Specify input impedance, gain, and headroom.
- [Evaluating] TODO: Confirm 9 V supply polarity, current budget, regulator parts, and ground and chassis connections.
- [Evaluating] TODO: Select the bypass topology, footswitch, knobs and their pots or encoders, jacks, and enclosure. Update the BOM.
