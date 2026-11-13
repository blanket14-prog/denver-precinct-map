"""State Senate election cycle -> data/senate_cycle.json, and the 2026 races
into data/results.json.

Colorado senators serve four-year terms in two classes. The class elected in
2022 was on the November 2026 ballot and is next up in 2030; the class
elected in 2024 is next up in 2028. Four 2024-class seats (17, 21, 29, 31)
had been filled by vacancy appointment and also went on the 2026 ballot for
the rest of the term, so they are up again in 2028.

Inputs: the 2026 results below (AP-called, unofficial until the state
certifies on Nov 30, 2026; from Rocky Mountain Voice's results page and
Ballotpedia), and the 2024 presidential vote by precinct (OpenElections),
whose ten-digit precinct codes carry the Senate district in digits 2-3.

Run:  python3 tools/build_senate_cycle.py <2024 general precinct csv>
"""
import csv, collections, json, os, sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
SPECIAL = {17, 21, 29, 31}

# district: [(name, party, votes), ...] winner first.  None votes = unopposed.
R2026 = {
    1:  [("Byron Pelton", "R", 47817), ("Jamie Jeffery", "D", 22421)],
    3:  [("Aaron Gutierrez", "D", 36624), ("Dana Charles", "R", 30759)],
    4:  [("Teddy Collins", "R", 51600), ("Justin Kurth", "D", 40326)],
    7:  [("Janice Rich", "R", 54080)],
    8:  [("Dylan Roberts", "D", 44604), ("Corey Marshall", "R", 29863)],
    9:  [("Terri Carver", "R", 50943), ("William Delano Moses III", "D", 38069)],
    11: [("Tony Exum", "D", 28669), ("Levon Stilson", "R", 16971), ("Janet Turner", "L", 1773)],
    15: [("Janice Marchman", "D", 51087), ("Rob Woodward", "R", 38573)],
    17: [("Katie Wallace", "D", 64217), ("Pat Miller", "R", 21638)],
    20: [("Sheila Lieder", "D", 54291), ("Rich Mancuso", "R", 36358)],
    21: [("Adrienne Benavidez", "D", 37245), ("Frederick Alfred Jr.", "R", 21234)],
    22: [("Monica Duran", "D", 51845), ("Steve Harkess", "R", 19880)],
    24: [("Kyle Mullica", "D", 40090), ("Kevin Allen", "R", 24600)],
    25: [("William Lindstedt", "D", 51167), ("Paul Kohlhoff", "R", 24677), ("Mark Bromley", "U", 1982)],
    27: [("Tom Sullivan", "D", 46127), ("Danielle Lammon", "R", 28585), ("Michele Poague", "L", 1513)],
    29: [("Iman Jodeh", "D", 37602), ("Robert McKenna", "R", 15020)],
    30: [("Kevin Leung", "D", 49990), ("John Carson", "R", 45373)],
    31: [("Matt Ball", "D", 69259)],
    32: [("Emily Sirota", "D", 49730), ("Sydnnia Wulff", "R", 12345)],
    34: [("Chela Garcia Irlando", "D", 57736), ("Jennifer Qualteri", "R", 8901), ("Jacob Luria", "L", 1376)],
    35: [("Rod Pelton", "R", 56475), ("Travis Nelson", "U", 2466), ("Richard Graf", "L", 1915)],
}

# 2024 president by Senate district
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

cycle = {"as_of": "2026-11-13", "up": {}, "jan2027": {}, "pres2024": pres,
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
