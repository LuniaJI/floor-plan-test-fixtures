# HouseSpaceAI Floor Plan Test Fixtures

**[Open HouseSpaceAI](https://www.housespaceai.app/)** · [Print the A4 worksheet](floor-plan-checks.pdf) · [Download the fixture data](fixtures.json)

A planner reports **21.60 m²**. Trace the same room’s actual boundary and you get **20.82 m²**. The missing corner is a quick way to tell whether a tool traced the room or measured the box around it.

This free reference pack from HouseSpaceAI gives developers, designers, and students six synthetic floor plans with exact answers. Test a drawing tool or geometry function against a corner recess, a mirrored outline, negative coordinates, a wall notch, and a sloping edge. The worksheet, JSON, and Python verifier work offline without an account.

![Six floor plan test fixtures with dimensions and a print scale](drawings/worksheet.svg)

## Run a comparison

1. Print [the A4 worksheet](floor-plan-checks.pdf) at **actual size**. Page 1 has questions; page 2 has answers. The 5 m scale bar should be 40 mm on paper. You can also enter coordinates directly from [fixtures.json](fixtures.json).
2. Trace each floor's inside boundary once. For a raster import, calibrate to a labeled dimension and check a perpendicular one. Trace the centre of the printed stroke, which represents the inside boundary; don't add wall thickness. For a calculator that accepts only right angles, skip the sloping wall and record the limitation instead of inventing a result.
3. Run the reference check with Python 3.9+ (standard library only). To check an app's six area readings, copy [readings.example.json](readings.example.json), replace each number with your result in square metres, then run the second command with your file name.

```sh
python3 verify.py
python3 verify.py readings.example.json --tolerance 0.005
```

On Windows, use `py -3` instead of `python3`. Both commands above should report `6/6 passed`. The example imitates a two-decimal display, not a test of any named app. Omit the tolerance and case 04 should fail: **8.59** differs from **8.59375**. Use a tolerance suited to the precision of the input and output. The script returns a nonzero exit status on failures.

## Answer key

| Case | Area calculation, m | Area (m²) | Perimeter (m) | What could go wrong? |
|---|---|---:|---:|---|
| 01 | 8 × 6 | 48 | 28 | A scale error gets squared in the area. |
| 02 | 5.40 × 4.00 − 1.20 × 0.65 | 20.82 | 18.8 | A bounding box counts the missing corner. |
| 03 | Reflect 02 about x = 2.70 m | 20.82 | 18.8 | Winding reverses; physical area stays positive. |
| 04 | 3.125 × 2.750 | 8.59375 | 11.75 | Clipping negative coordinates or rounding too early. |
| 05 | 6.60 × 4.50 − 2.20 × 1.60 | 26.18 | 25.4 | The two sides of the notch add 3.20 m of perimeter. |
| 06 | 6 × 4 − (1.20 × 1.60)/2 | 23.04 | 19.2 | A diagonal is 2 m, not 1.20 + 1.60 m. |

For a quick check, change the value for case 02 to 21.60. The output should flag an extra 0.78 m². If your tool consistently overstates area by 21%, check whether the linear scale is 10% too large: 1.10 × 1.10 = 1.21.

## Data contract

- One **simple polygon** per case. Coordinates are integer millimetres, in perimeter order. The last edge returns to the first point; that point is not repeated. No holes or self-intersections.
- In plan-view coordinates, x increases to the right and y increases **down**. A positive signed shoelace sum means clockwise with these axes. Case 04 intentionally spans both sides of zero. The worksheet translates each shape to fit its panel without changing scale.
- The expected values are exact: divide `area_mm2` by 1,000,000 and `perimeter_mm` by 1,000. The verifier uses the shoelace formula and sums Euclidean edge lengths. All supplied edges have whole-millimetre lengths; the verifier is meant for this fixture set, not general polygon validation.
- Every area is the interior inside the stated boundary. There are no walls, door deductions or stacked floors. This is a geometry exercise, not a building-code, legal-area or construction assessment.

## Learn the method

HouseSpaceAI’s [six measured corners and door-offset exercise](https://www.housespaceai.app/blog/turn-sketch-into-floor-plan) uses the coordinates in case 02. For a different layout, see the [floor-area calculation guide](https://www.housespaceai.app/blog/calculate-floor-area-from-plan). The fixtures and answers work offline without either page.
