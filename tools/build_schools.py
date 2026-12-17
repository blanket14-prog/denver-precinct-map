"""DPS school locations -> data/schools.json.

Source: the "District Size Options" page built for the DPS Board expansion
bill (claude.ai artifact cef4bc8a-cac4-49b2-8eed-4564ea148591). Its SCHOOLS
list holds the 203 listings of the DPS School Choice directory (pulled
November 2026), each placed by its street address. The page stores every
school as a point in its own map drawing, not as latitude and longitude, so
this converts the points back.

The drawing is a plain linear scale of Denver: its outline spans x 0 to 340
and y 20.1 to 279.9, which is exactly the bounding box of the 301 precincts,
with the same width-to-height ratio. Each point is mapped through that box.
Drawing coordinates are rounded to 0.1, so a school can sit up to about 13 m
from its geocoded spot, which is invisible at the zoom levels a dot is read.

Checks before writing: every school must land inside Denver, and inside the
School Board district and City Council district the source page assigned it
(both maps dissolved from data/precincts.geojson). The build stops if more
than 2 of the 406 checks fail, or any miss is farther than 25 m from the
line, which would mean the conversion is wrong rather than a rounding hair.

Grade levels are not in the directory. "hs" follows the source page's rule:
the name says High School, plus Northeast Early College, Career Education
Center Early College and Kunsmiller 9-12.

Run:  python3 tools/build_schools.py <saved District Size Options index.html>
Needs shapely (build time only, not in requirements.txt).
"""
import json, os, re, sys
from shapely.geometry import shape, Point, Polygon
from shapely.ops import unary_union
from shapely import set_precision

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

page = open(sys.argv[1], encoding="utf-8").read()
SCHOOLS = json.loads(re.search(r"const SCHOOLS = (\[\[.*?\]\]);", page, re.S).group(1))
i = page.index("const DATA = ") + len("const DATA = ")
MAPS, _ = json.JSONDecoder().raw_decode(page[i:])


def svg_shape(d):
    rings = []
    for part in re.split(r"(?=M)", d):
        nums = re.findall(r"-?\d+\.?\d*", part)
        pts = [(float(nums[k]), float(nums[k + 1])) for k in range(0, len(nums) - 1, 2)]
        if len(pts) >= 3:
            rings.append(Polygon(pts).buffer(0))
    return unary_union(rings)


# Denver in the source drawing, and on the ground.
drawn = unary_union([svg_shape(d) for d in MAPS["dps5"]["paths"].values()])
sx0, sy0, sx1, sy1 = drawn.bounds
prec = json.load(open(os.path.join(DATA, "precincts.geojson")))["features"]
geoms = [(f["properties"], set_precision(shape(f["geometry"]), 1e-6)) for f in prec]
city = unary_union([g for _, g in geoms])
X0, Y0, X1, Y1 = city.bounds


def to_lnglat(x, y):
    return (X0 + (x - sx0) / (sx1 - sx0) * (X1 - X0),
            Y1 - (y - sy0) / (sy1 - sy0) * (Y1 - Y0))


districts = {}
for prop in ("school_board", "council"):
    groups = {}
    for p, g in geoms:
        groups.setdefault(str(p[prop]), []).append(g)
    districts[prop] = {k: unary_union(v) for k, v in groups.items()}

out, misses = [], []
for name, x, y, hs, board, council, *_ in SCHOOLS:
    lng, lat = to_lnglat(x, y)
    pt = Point(lng, lat)
    if not city.contains(pt):
        sys.exit("outside Denver: %s" % name)
    for prop, want in (("school_board", board), ("council", council)):
        poly = districts[prop][str(want)]
        if not poly.contains(pt):
            misses.append((name, prop, want, round(poly.distance(pt) * 100000)))
    out.append({"name": name, "lat": round(lat, 6), "lng": round(lng, 6),
                "hs": bool(hs), "board": board, "council": council})

for m in misses:
    print("near a line (m):", m)
if len(misses) > 2 or any(m[3] > 25 for m in misses):
    sys.exit("too many district mismatches; the conversion is off")

out.sort(key=lambda s: s["name"].lower())
doc = {"source": "DPS School Choice directory, pulled November 2026, placed by address "
                 "(via the District Size Options page for the DPS Board expansion bill)",
       "note": "Grade levels are not in the directory; hs marks schools named as high schools. "
               "board is the School Board district (April 2024 map), council the City Council district.",
       "schools": out}
json.dump(doc, open(os.path.join(DATA, "schools.json"), "w"), ensure_ascii=False,
          separators=(",", ":"))
print(len(out), "schools,", sum(s["hs"] for s in out), "high schools,",
      len(misses), "of", 2 * len(out), "district checks within rounding of a line")
