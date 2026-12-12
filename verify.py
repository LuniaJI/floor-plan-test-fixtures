"""Check the reference geometry or compare your tool's measurements to it. Python 3.9+."""
import argparse
from decimal import Decimal
import json
from math import isqrt
from pathlib import Path
import sys


def measure(points):
    """Return exact integer measurements for these simple, integral-edge fixtures."""
    if len(points) < 3 or any(len(p) != 2 or any(type(n) is not int for n in p) for p in points):
        raise ValueError("each ring needs at least three integer [x, y] vertices")
    if len({tuple(p) for p in points}) != len(points):
        raise ValueError("repeated vertices; omit the final copy of the first point")
    signed_twice = perimeter = 0
    for (x, y), (u, v) in zip(points, points[1:] + points[:1]):
        signed_twice += x * v - y * u
        squared = (u - x) ** 2 + (v - y) ** 2
        side = isqrt(squared)
        if side ** 2 != squared:
            raise ValueError("the fixture must have whole-millimetre edges")
        perimeter += side
    if signed_twice == 0 or signed_twice % 2:
        raise ValueError("the fixture must have a positive, whole-mm² area")
    return {"area_mm2": abs(signed_twice) // 2, "perimeter_mm": perimeter,
            "winding": "clockwise" if signed_twice > 0 else "counterclockwise"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", nargs="?", type=Path,
                        help="JSON mapping every case ID to an area in m²")
    parser.add_argument("--tolerance", type=Decimal, default=Decimal(0),
                        help="absolute area tolerance in m² (default: exact)")
    args = parser.parse_args()
    if not args.tolerance.is_finite() or args.tolerance < 0:
        parser.error("tolerance must be a finite nonnegative number")
    base = Path(__file__).resolve().parent
    cases = json.loads((base / "fixtures.json").read_text(encoding="utf-8"))["cases"]
    ids = {c["id"] for c in cases}
    if not cases or len(ids) != len(cases):
        raise ValueError("expected nonempty cases with unique IDs")
    actual = None
    if args.measurements:
        actual = json.loads(args.measurements.read_text(encoding="utf-8"),
                            parse_float=Decimal, parse_int=Decimal)
        if not isinstance(actual, dict) or set(actual) != ids:
            raise ValueError("measurements must contain exactly the IDs in fixtures.json")
    failed = 0
    for case in cases:
        key, expected = case["id"], case["expected"]
        observed = measure(case["vertices_mm"])
        if expected != observed:
            raise ValueError(f"{key} failed the reference check: {observed} != {expected}")
        area = Decimal(expected["area_mm2"]) / 1_000_000
        perimeter = Decimal(expected["perimeter_mm"]) / 1000
        msg = f"{key:16} {area:>9} m²   {perimeter:>5} m   {expected['winding']}"
        ok = True
        if actual is not None:
            n = actual[key]
            if not isinstance(n, Decimal) or not n.is_finite() or n < 0:
                raise ValueError(f"{key}: enter a finite nonnegative number in m²")
            delta = n - area
            ok = abs(delta) <= args.tolerance
            msg += f"   measured {n}, error {delta:+} m²"
        print("PASS" if ok else "FAIL", msg)
        failed += not ok
    print(f"{len(cases) - failed}/{len(cases)} passed")
    return int(failed != 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, KeyError) as err:
        sys.exit(f"Input error: {err}")
