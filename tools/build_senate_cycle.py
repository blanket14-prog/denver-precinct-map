"""State Senate election cycle -> data/senate_cycle.json, and the 2026 races
into data/results.json.

Colorado senators serve four-year terms in two classes. The class elected in
2022 was on the November 2026 ballot and is next up in 2030; the class
elected in 2024 is next up in 2028. Four 2024-class seats (17, 21, 29, 31)
had been filled by vacancy appointment and also went on the 2026 ballot for
the rest of the term, so they are up again in 2028.

Inputs: the 2026 results below (AP-called, unofficial until the state
certifies on Nov 30, 2026; counts as of Nov 13, 2026 from Rocky Mountain
Voice's results page), and the 2024 presidential vote by precinct (OpenElections),
whose ten-digit precinct codes carry the Senate district in digits 2-3.

Run:  python3 tools/build_senate_cycle.py [2024 general precinct csv]

Without the csv, the 2024 presidential margins already in senate_cycle.json
are kept.
"""
import csv, collections, json, os, sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SPECIAL = {17, 21, 29, 31}

# district: [(name, party, votes), ...] winner first.  None votes = unopposed.
R2026 = {
    1:  [("Byron Pelton", "R", 48251), ("Jamie Jeffery", "D", 22752)],
    3:  [("Aaron Gutierrez", "D", 36975), ("Dana Charles", "R", 30990)],
    4:  [("Teddy Collins", "R", 52272), ("Justin Kurth", "D", 40913)],
    7:  [("Janice Rich", "R", 54384)],
    8:  [("Dylan Roberts", "D", 45213), ("Corey Marshall", "R", 30349)],
    9:  [("Terri Carver", "R", 51234), ("William Delano Moses III", "D", 38654)],
    11: [("Tony Exum", "D", 29075), ("Levon Stilson", "R", 17119), ("Janet Turner", "L", 1796)],
    15: [("Janice Marchman", "D", 51682), ("Rob Woodward", "R", 38765)],
    17: [("Katie Wallace", "D", 65535), ("Pat Miller", "R", 21996)],
    20: [("Sheila Lieder", "D", 54579), ("Rich Mancuso", "R", 36535)],
    21: [("Adrienne Benavidez", "D", 37645), ("Frederick Alfred Jr.", "R", 21373)],
    22: [("Monica Duran", "D", 52181), ("Steve Harkess", "R", 20003)],
    24: [("Kyle Mullica", "D", 40607), ("Kevin Allen", "R", 24804)],
    25: [("William Lindstedt", "D", 51679), ("Paul Kohlhoff", "R", 24925), ("Mark Bromley", "U", 2009)],
    27: [("Tom Sullivan", "D", 46210), ("Danielle Lammon", "R", 28637), ("Michele Poague", "L", 1513)],
    29: [("Iman Jodeh", "D", 37659), ("Robert McKenna", "R", 15035)],
    30: [("Kevin Leung", "D", 50367), ("John Carson", "R", 45662)],
    31: [("Matt Ball", "D", 69511)],
    32: [("Emily Sirota", "D", 49927), ("Sydnnia Wulff", "R", 12385)],
    34: [("Chela Garcia Irlando", "D", 57955), ("Jennifer Qualteri", "R", 8937), ("Jacob Luria", "L", 1382)],
    35: [("Rod Pelton", "R", 56974), ("Travis Nelson", "U", 2499), ("Richard Graf", "L", 1940)],
}

# 2024 president by Senate district
if len(sys.argv) > 1:
    pv = collections.defaultdict(collections.Counter)
    seen = set()
    for x in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")):
        if x["office"] != "President" or len(x["precinct"]) != 10:
            continue
        k = (x["county"], x["precinct"], x["candidate"])
        if k in seen:
            continue
        seen.add(k)
        sd = int(x["precinct"][1:3]); v = int(x["votes"] or 0)
        pv[sd][x["party"]] += v; pv[sd]["tot"] += v
    pres = {str(d): round(100.0 * (c["DEM"] - c["REP"]) / c["tot"], 1) for d, c in pv.items()}
else:
    pres = json.load(open(os.path.join(OUT, "senate_cycle.json")))["pres2024"]
assert len(pres) == 35

rp = os.path.join(OUT, "results.json")
res = json.load(open(rp))
mem = json.load(open(os.path.join(OUT, "legislators.json")))

for d, rows in R2026.items():
    w = rows[0]
    if len(rows) == 1:
        res["senate"][str(d)] = {"year": 2026, "winner": w[0], "party": w[1], "votes": w[2],
                                 "runner": "", "runner_party": "", "runner_votes": 0,
                                 "total": w[2], "margin": 100.0, "uncontested": True}
    else:
        tot = sum(r[2] for r in rows); ru = rows[1]
        res["senate"][str(d)] = {"year": 2026, "winner": w[0], "party": w[1], "votes": w[2],
                                 "runner": ru[0], "runner_party": ru[1], "runner_votes": ru[2],
                                 "total": tot, "margin": round(100.0 * (w[2] - ru[2]) / tot, 2),
                                 "uncontested": False}
    if d in SPECIAL:
        res["senate"][str(d)]["special"] = True
res["note"] = ("Last general election for each seat: November 2024 for every House and congressional "
               "seat; November 2026 or 2024 for the Senate (2026 Senate results are AP-called and "
               "unofficial until certified Nov 30, 2026). Margin is winner minus runner-up as a share "
               "of all votes cast in the race.")
json.dump(res, open(rp, "w"), separators=(",", ":"), ensure_ascii=False)

cycle = {"as_of": "2026-11-30", "up": {}, "jan2027": {}, "pres2024": pres,
         "note": "Senators elected Nov 2026 take office in January 2027. 2026 results unofficial "
                 "until certified Nov 30, 2026."}
for d in range(1, 36):
    k = str(d)
    regular_2026 = d in R2026 and d not in SPECIAL
    cycle["up"][k] = 2030 if regular_2026 else 2028
    if d in R2026:
        w = R2026[d][0]
        cycle["jan2027"][k] = [w[0], w[1]]
    else:
        cycle["jan2027"][k] = mem["senate"][k][:2]
json.dump(cycle, open(os.path.join(OUT, "senate_cycle.json"), "w"), separators=(",", ":"), ensure_ascii=False)
c = collections.Counter((v[1], cycle["up"][k]) for k, v in cycle["jan2027"].items())
print("Jan 2027:", collections.Counter(v[1] for v in cycle["jan2027"].values()), dict(c))
