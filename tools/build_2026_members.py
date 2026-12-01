"""The 2026 general election -> who holds each seat from January 2027.

Updates data/legislators.json (members of the Colorado House, Senate and the
U.S. House delegation) and data/results.json (the House and congressional
races; the Senate races come from tools/build_senate_cycle.py).

Source: Rocky Mountain Voice, "Colorado 2026 election results: every race on
the ballot", unofficial Secretary of State counts as of 4:50 p.m. Nov 13, 2026,
with AP race calls. Totals include every candidate on the ballot. The state
certifies on Nov 30, 2026 (Dec 4 if a recount is ordered); re-run with the
certified abstract when it is published. No race was inside the 0.5%
mandatory-recount margin.

Rules for the member roster:
- A seat whose winner is the person already in it keeps that person's display
  name, portrait and since-date untouched.
- A seat changing hands gets the winner and no since-date. The portrait is dropped, except
  for a state representative moving to the Senate, whose House portrait is
  reused.
- SD26 is vacant: Jeff Bridges resigned Nov 30, 2026 to become treasurer.

Run:  python3 tools/build_2026_members.py
"""
import json, os, re, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEG = os.path.join(ROOT, "data", "legislators.json")
RES = os.path.join(ROOT, "data", "results.json")
CYC = os.path.join(ROOT, "data", "senate_cycle.json")

GA_START = "January 11, 2027"       # 76th General Assembly convenes
CONGRESS_START = "January 3, 2027"  # 120th Congress

# district: [(name, party, votes), ...] winner first.  One entry = unopposed.
HOUSE = {
    1: [("Javier Mabrey", "D", 21955), ("Joseph Montoya", "R", 7881)],
    2: [("Scott Baldermann", "D", 35718), ("Carey Marin", "R", 10265)],
    3: [("Gena Ozols", "D", 24135), ("Rebecca Winegar", "R", 9843)],
    4: [("Cecelia Espenoza", "D", 30763), ("Ellwood Ervin", "R", 4786), ("Bill Hare", "Forward", 718)],
    5: [("Justine Sandoval", "D", 31851), ("Johnnie W. Johnson", "R", 4073)],
    6: [("Iris Halpern", "D", 35304), ("Kathleen Angel", "R", 4558)],
    7: [("Jennifer Bacon", "D", 22807), ("Jeff Wilson", "L", 3439)],
    8: [("Lindsay Gilchrist", "D", 38726), ("Carolyn Barnes", "R", 3759), ("Jesse Lashawn Parris", "Unity", 616)],
    9: [("Monica VanBuskirk", "D", 27182), ("Tom Cowhick", "R", 6872)],
    10: [("Junie Joseph", "D", 28937)],
    11: [("Karen McCormick", "D", 31911)],
    12: [("Kyle Brown", "D", 39548), ("Ryan Rhatigan", "R", 9089)],
    13: [("Consuelo Redhorse", "D", 27974), ("Miguel Martinez", "R", 19391)],
    14: [("Ava Flanell", "R", 27326), ("Sarah Emery", "D", 23923)],
    15: [("Jeff Livingston", "D", 19024), ("Pricella Tiegen", "R", 18474), ("Doug Jones", "L", 1394)],
    16: [("Steph Vigil", "D", 19963), ("Jill Haffley", "R", 14580), ("John C Hjersman", "L", 855)],
    17: [("Regina English", "D", 13885), ("Laura Martin", "R", 6872), ("John Michael Angle", "L", 639)],
    18: [("Amy Paschal", "D", 24595), ("Adriana Cuva", "R", 16515)],
    19: [("Jillaire McMillan", "D", 30093), ("Dan Woog", "R", 21564)],
    20: [("Jarvis Caldwell", "R", 35217)],
    21: [("Michelle Tweed", "D", 12113), ("Brenda Miller", "R", 11577)],
    22: [("Ken DeGraaf", "R", 20046), ("Michael Pierson", "D", 19174)],
    23: [("Alexis Hoffkling", "D", 30157), ("Ross Metler", "L", 11780)],
    24: [("Lisa Feret", "D", 30321), ("Kristopher Johnson", "R", 17133)],
    25: [("Tammy Story", "D", 30074), ("Mark Herzfeld", "R", 22853)],
    26: [("Meghan Lukens", "D", 23883), ("James Kellogg", "R", 16688)],
    27: [("Danielle Varda", "D", 30045), ("Eric Bodenstab", "R", 17013)],
    28: [("David Rein", "D", 28904)],
    29: [("Lori Goldstein", "D", 28355), ("Kristine Ireland", "R", 15514)],
    30: [("Rebekah Stewart", "D", 25604), ("William Tyler Switzer", "R", 10630)],
    31: [("Gabriel Cervantes", "D", 18558), ("Ray Roll", "R", 8906)],
    32: [("Chris VanDijk", "D", 20187), ("Michelle D. Lee", "R", 10055)],
    33: [("Kenny Nguyen", "D", 32052), ("Nate Jorgensen", "R", 16650)],
    34: [("Jenny Willford", "D", 22876), ("Craig Sullivan", "R", 14268)],
    35: [("Lorena García", "D", 21565)],
    36: [("Michael Carter", "D", 20965), ("Paul E. Nelson", "R", 7209), ("Andrew Gibson", "L", 683)],
    37: [("Chad Clifford", "D", 25410), ("Jill Thompson", "R", 15903)],
    38: [("Gretchen Rydin", "D", 28335), ("Norm Olsen", "L", 6177), ("Allison Madrigal", "U", 5456), ("Tim Martin", "Center", 4832)],
    39: [("Brandi Bradley", "R", 29738), ("Christian Schilder", "D", 25454)],
    40: [("Naquetta Ricks", "D", 23499), ("Clinton Porter", "R", 11261)],
    41: [("Jamie Jackson", "D", 22272)],
    42: [("Sarah Amelia Woodson", "D", 14770)],
    43: [("Bob Marshall", "D", 26955), ("Nate Marsh", "R", 20525)],
    44: [("Anthony Hartsook", "R", 23163), ("Richard Bowness", "D", 20835), ("John H Sutton", "L", 1037)],
    45: [("Max Brooks", "R", 27815), ("Michael Clarkson", "D", 21295), ("Caryn Ann Harlos", "L", 1030)],
    46: [("Tisha Mauro", "D", 21434), ("Jonathan Post", "R", 16396)],
    47: [("Ty Winter", "R", 22936), ("Vic Meyers", "D", 13629)],
    48: [("Carlos Barron", "R", 19672), ("Dez Packard", "D", 16154), ("Eric E. Joss", "L", 1036)],
    49: [("Lesley Smith", "D", 35102), ("Michael Sheperek", "R", 16285)],
    50: [("Tommy Butler", "D", 12949), ("Ryan Gonzalez", "R", 8510)],
    51: [("Jacki Marsh", "D", 24425), ("Amy Parks", "R", 23081)],
    52: [("Yara Zokaie", "D", 31282), ("Steve Yurash", "Center", 13003)],
    53: [("Andrew Boesenecker", "D", 31490), ("Daniel Frick", "R", 7310)],
    54: [("Jason Bias", "R", 28386), ("Mallory Martin", "D", 14476)],
    55: [("Rick Taggart", "R", 24474), ("Brittni Packard", "D", 17050)],
    56: [("Chris Richardson", "R", 34154), ("Amy L. Lunde", "L", 10597)],
    57: [("Elizabeth Velasco", "D", 23365), ("Russ Andrews", "R", 14481)],
    58: [("Larry Don Suckla", "R", 27204)],
    59: [("Katie Stewart", "D", 27432), ("Naomi Riess", "R", 18959)],
    60: [("Matt Alexander", "R", 28571), ("Kathryn Kester Green", "D", 14782)],
    61: [("Eliza Hamrick", "D", 25545), ("Scott Shamblin", "R", 16825), ("Kevin Gulbranson", "L", 826)],
    62: [("Matthew Martinez", "D", 18997), ("Steven Rodriguez", "R", 12542), ("Donald Vermillion", "L", 829)],
    63: [("Dusty Johnson", "R", 27906)],
    64: [("Scott Slaugh", "R", 26168), ("Maureen (Mo) Dower", "D", 21383)],
    65: [("Lori Garcia Sander", "R", 36207)],
}

CONGRESS = {
    1: [("Melat Kiros", "D", 239082), ("Christy Peterson", "R", 43070), ("Shimon Blau", "U", 16650),
        ("Chad Humphrey", "L", 5172), ("Critter Milton", "Unity", 1136)],
    2: [("Joe Neguse", "D", 278499), ("Kelley Anne Dennison", "R", 87354), ("Gaylon Kent", "L", 7075)],
    3: [("Jeff Hurd", "R", 165497), ("Dwayne L. Romero", "D", 159512), ("Cory Robertson", "L", 5645),
        ("Clifton Brown", "U", 5400)],
    4: [("Eileen Laubacher", "D", 187745), ("Lauren Boebert", "R", 184220), ("Douglas Mangeris", "L", 12742)],
    5: [("Jessica Killin", "D", 157799), ("Jeff Crank", "R", 141984), ("Mark Elworth", "L", 6088),
        ("Christopher Mitchell", "ACN", 5397)],
    6: [("Jason Crow", "D", 195047), ("Jason Clark", "R", 92314), ("Patty McMahon", "L", 4687),
        ("Samir Witta", "U", 2761), ("Meredith Ryan", "Unity", 1916)],
    7: [("Brittany Pettersen", "D", 230008), ("Tim Bennett", "R", 136948), ("Joe Krzeczkowski", "U", 4539),
        ("Dan Sallis", "L", 4216), ("Susan Hall", "Unity", 1802), ("Lawrence Kyle Clark", "ACN", 1323)],
    8: [("Manny Rutinel", "D", 160954), ("Gabe Evans", "R", 117709), ("Dave Wood", "L", 11268)],
}

SENATE_NOTES = {}
# Seats with nobody in them. The party is the one whose vacancy committee fills
# the seat; the roster shows no party until someone is appointed.
VACANT = {"26": ("D", "Jeff Bridges resigned November 30, 2026 to become state treasurer; "
                      "a Democratic vacancy committee will fill the seat.")}


def fold(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).split()


def same_person(a, b):
    """Same surname and first initial, accents and middle names ignored."""
    fa, fb = fold(a), fold(b)
    return bool(fa and fb) and fa[-1] == fb[-1] and fa[0][0] == fb[0][0]


def result(rows, year=2026):
    w = rows[0]
    if len(rows) == 1:
        return {"year": year, "winner": w[0], "party": w[1], "votes": w[2], "runner": None,
                "runner_party": None, "runner_votes": 0, "total": w[2], "margin": 100.0,
                "uncontested": True}
    tot = sum(r[2] for r in rows); ru = rows[1]
    return {"year": year, "winner": w[0], "party": w[1], "votes": w[2], "runner": ru[0],
            "runner_party": ru[1], "runner_votes": ru[2], "total": tot,
            "margin": round(100.0 * (w[2] - ru[2]) / tot, 2), "uncontested": False}


leg = json.load(open(LEG, encoding="utf-8"))
res = json.load(open(RES, encoding="utf-8"))
cyc = json.load(open(CYC, encoding="utf-8"))
old_house_photos = dict(leg["photos"]["house"])
old_house = {k: v[0] for k, v in leg["house"].items()}
changes = []


def seat(chamber, d, name, party, start, note=None):
    k = str(d)
    cur = leg[chamber].get(k)
    if cur and same_person(cur[0], name):
        row = [cur[0], party]                     # returning: keep name, photo, since
    else:
        row = [name, party]
        leg["since"][chamber].pop(k, None)
        leg["photos"][chamber].pop(k, None)
        if chamber == "senate":                   # a representative moving up
            for hd, hname in old_house.items():
                if same_person(hname, name) and old_house_photos.get(hd):
                    leg["photos"]["senate"][k] = old_house_photos[hd]
        changes.append((chamber, d, cur[0] if cur else None, name))
    if note:
        row.append(note)
    leg[chamber][k] = row


for d, rows in HOUSE.items():
    seat("house", d, rows[0][0], rows[0][1], GA_START)
    res["house"][str(d)] = result(rows)
for d, rows in CONGRESS.items():
    seat("congress", d, rows[0][0], rows[0][1], CONGRESS_START)
    res["congress"][str(d)] = result(rows)
for k, (name, party) in cyc["jan2027"].items():
    seat("senate", int(k), name, party, GA_START, SENATE_NOTES.get(k))

for k, (party, note) in VACANT.items():
    leg["senate"][k] = ["Vacant", "", note]
    leg["since"]["senate"].pop(k, None)
    leg["photos"]["senate"].pop(k, None)
    cyc["jan2027"][k] = ["Vacant", party]
json.dump(cyc, open(CYC, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

leg["source"] = ("Colorado General Assembly legislator directory, leg.colorado.gov, updated with "
                 "the winners of the November 2026 general election")
leg["retrieved"] = "2026-11-30"
leg["note"] = "Members from January 2027: the winners of the November 2026 election."
res["note"] = ("Last general election for each seat: November 2026 for every House and congressional "
               "seat; November 2026 or 2024 for the Senate. Margin is winner minus runner-up as a share of all votes "
               "cast in the race.")

json.dump(leg, open(LEG, "w", encoding="utf-8"), ensure_ascii=False, indent=None, separators=(",", ":"))
json.dump(res, open(RES, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

for ch in ("house", "senate", "congress"):
    tally = {}
    for v in leg[ch].values():
        tally[v[1]] = tally.get(v[1], 0) + 1
    print(ch, len(leg[ch]), tally)
print(len(changes), "seats change hands:")
for c in changes:
    print("  %-8s %2d  %s -> %s" % c)
