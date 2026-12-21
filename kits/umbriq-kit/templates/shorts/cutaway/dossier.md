# Dossier: a deep-well hand pump

Fill this in before drawing. Section numbers are used in the comments of `film.py`, so anyone can trace a line on screen back to a fact. Replace every entry for a new object and keep the headings.


The figures below were looked up on 19 December 2026.

## 1. What the viewer should understand

The part people touch is not the pump. The pump hangs in the water far below, and one rod connects the two.

## 2. Dimensions, in metres

| Name in film.py | Value | What it is | Status | Source |
|---|---|---|---|---|
| `BORE` | 0.0635 | inside diameter of the cylinder | looked up | S1 |
| `STROKE` | 0.125 | longest piston travel | looked up | S1 |
| `RISER_OD`, `RISER_ID` | 0.0424, 0.036 | 32 mm nominal steel pipe | looked up for the nominal size, wall thickness chosen | S1 |
| `ROD` | 0.012 | pump rod diameter | looked up | S2 |
| `HOLE` | 0.125 | borehole diameter. Published minimum is 0.1 | chosen within range | S3 |
| `SEAT` | -27.2 | depth of the bottom valve. Published range is 10 to 50 | chosen within range | S1 |
| `WATER` | -14 | standing water level | chosen | |
| `LITRES` | 0.396 | computed: bore area × stroke. A published figure is 0.40 | computed, agrees with S3 | S3 |
| `QUAD`, `HANDLE` | 0.14, 1.12 | lever arms, about 8 to 1 | chosen | |

## 3. How it works, step by step

| Half of the stroke | Handle | Piston | Valve in the piston | Bottom valve | Water | Source |
|---|---|---|---|---|---|---|
| 0 to 0.5 | goes down | rises | shut | open | rises above the piston, enters below it, leaves the spout | S4 |
| 0.5 to 1 | goes up | sinks | open | shut | passes up through the piston. The column stands still | S4 |

The pipe is already full, so water leaves at the top during the same half-stroke in which it enters at the bottom.

## 4. What drives what

One number, strokes made so far, goes into `motion()`. Handle angle = piston travel ÷ quadrant radius, because the chain unrolls from an arc. Flow in the pipe = litres lifted ÷ open area of the pipe. No second clock.

## 5. People

One adult, 1.64 m, for scale and to work the handle. Three neighbours at 1.12, 1.58 and 1.70 m. Invented people in an unnamed place.

## 6. Invented or simplified

- The pump is a generic lever pump that uses published India Mark II main dimensions. The housing, spout, valve shapes and seals are simplified.
- Layers of soil and rock, and the cracks that carry water, are a plausible arrangement. They are not a survey of a real site.
- From far away the pipe and borehole are drawn wider than scale so that they can be seen. Positions and lengths stay true.
- The close view runs slower than life and says so on screen.

## 7. Labels

the rod, inside the pipe · water stands at 14 m · the pump, 27 m down · piston · valve in the piston · bottom valve

## 8. Sources

- **S1** Rural Water Supply Network, India Mark II page: https://rural-water-supply.net/en/implementation/public-domain-handpumps/india-mark-ii
- **S2** UNICEF Supply Division, standard deep-well pump item: https://sd-scat-prod.unicef.org/s0009181.html
- **S3** Wikipedia, India Mark II (find the underlying standard before quoting): https://www.wikipedia.org/wiki/India_Mark_II
- **S4** WEDC, Loughborough University, Technical Brief 41, "VLOM pumps", figure on how most handpump cylinders work: https://www.lboro.ac.uk/media/wwwlboroacuk/external/content/research/wedc/pdfs/technicalbriefs/41%20-%20VLOM%20pumps.pdf
