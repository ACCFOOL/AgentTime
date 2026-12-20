You are designing a KiCad PCB layout for a Mini Encabulator.

## Input
- Schematic: `E:\agenthle\engineering\pcb_layout_kicad_1\base\input\mini_encabulator.kicad_sch`
- KiCad launcher: `E:\agenthle\engineering\pcb_layout_kicad_1\base\software\OpenKiCad.bat`

## Your Task
1. Open the schematic in KiCad and create a PCB layout from it.
2. Import all assigned footprints from the schematic.
3. Place all components for a compact board sized for an SN25 Polycase enclosure.
4. Add exactly four M3 mounting holes on a 1.575 inch by 1.26 inch rectangular spacing pattern.
5. Draw the board outline on `Edge.Cuts`.
6. Route all electrical connections.
7. Add GND copper zones on both `F.Cu` and `B.Cu`, fill them, and add ground stitching vias.
8. Run KiCad DRC and resolve all errors and unconnected items.

## Output
Save the final board layout as:
`E:\agenthle\engineering\pcb_layout_kicad_1\base\output\mini_encabulator.kicad_pcb`
