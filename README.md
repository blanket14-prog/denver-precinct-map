# Denver Precinct Map

Interactive map of Denver County's 301 election precincts. Muted Esri gray canvas
basemap, precincts drawn as highlighted polygons, click a precinct for a bottom
bar with its number, neighborhood, registered voters, and district assignments.
Overlay layers for City Council, DPS, RTD, State Senate, State House and
neighborhoods, plus two choropleths: school board results per contest, and
ballot return rates per election.

## Data

**Boundaries** — Denver Open Data, `ELEC_ELECTIONPRECINCTS_A` shapefile.
Reprojected from NAD83(HARN) StatePlane Colorado Central (ftUS) to WGS84 and
simplified to ~1.5 m.

**School board district** — joined from Denver Open Data's DPS Board shapefile
by largest-area overlap, because the precinct shapefile's own `DPS_DIST` column
is empty on all 301 records. The two at-large directors (`board_dist` 0) are
citywide and excluded from the join.

That shapefile is a cycle out of date: the DPS board adopted a new map in April
2024, and the export matches the 2023 District 1 and 5 ballots exactly, 134
precincts of 134. The converter corrects it from the election results, which
pin the new map down without a new shapefile:

- a precinct on the 2025 District 2, 3 or 4 ballot is in that district;
- a precinct on the 2023 District 1 or 5 ballot that no 2025 contest claimed is
  provisionally still in that district;
- the seven left over are precincts that left District 3 or 4, and contiguity
  places each one;
- anything left with no neighbour in its own district was placed wrong, and
  since it never appeared on a 2, 3 or 4 ballot, the other of 1 and 5 is the
  only answer. Precinct 212 in Speer resolves this way: all four of its old
  District 5 neighbours moved to District 2.

Contiguity here means sharing any boundary at all, including a single corner,
which is what the real maps use (precinct 801 in Cole reaches the rest of its
2023 district only through a corner, as does the Indian Creek trio 915-917).
Every district in the result is a single connected piece, and registered voters
per district spread 26% rather than the 47% of the 2023 map, which is the
direction a redistricting should move.

Twenty-one precincts moved, each carrying a `school_board_2023` property
recording where it was. The result is D1 68 precincts, D2 55, D3 64, D4 50,
D5 64.

This is exact rather than an estimate, and the argument closes. Both at-large
contests appear in all 301 precincts, so every Denver precinct is inside DPS
and belongs to one of the five seats. The 2025 ballots pin 169 of them
outright. The other 132 had no D2, D3 or D4 contest, so each is in District 1
or District 5. Those 132 form exactly two connected pieces, of 68 and 64, and a
district has to be contiguous: two districts, two pieces, one piece each. There
is no other way to divide them, and the 68-piece is District 1 because it holds
all 67 precincts that voted in the 2023 District 1 contest while the 64-piece
holds none of them.

So there is no room for an unseen trade between Districts 1 and 5 either. In
the 2025 map those two districts do not touch anywhere, and a precinct moved
between them would have to be adjacent to the district receiving it.

The one assumption is contiguity, and it is checked rather than asserted: all
five districts in the shapefile's own 2023 map are single connected pieces
under the same rule. A current director-district export would still be worth
having as independent confirmation, and dropping one into `Maps/DPS Board/`
makes the whole correction a no-op.

**Registered voters** — Colorado Secretary of State monthly voter registration
statistics workbook, "Voter Counts by Precinct" sheet, matched on the 10-digit
precinct code (301 of 301 matched). Download the current month from
https://www.sos.state.co.us/pubs/elections/VoterRegNumbers/VoterRegNumbers.html
and drop it anywhere under the maps directory; the converter finds any
`*Statistics*.xlsx`. A `data/registered_voters.csv` with a precinct column and
a count column works as a fallback.

**School board election results** — Denver's precinct-level results for the
odd-year school board races, exported from the city's Tableau viz at
https://public.tableau.com/app/profile/ssharp8813. Denver never publishes an
exact vote count per precinct: it reports which candidate led and which 25%
band their share fell in, so the map can only shade four steps deep. Put one
`.numbers` export per contest in an `Election Results` directory, named
`<contest>-<year>.numbers` (`D1-2023.numbers`, `At-Large-2025.numbers`).

**Ballot returns** — Denver Elections' "Map - Ballot Returns by Precinct"
export from the same dashboard, giving ballots cast, ballots issued and the
return rate per precinct. Unlike the results maps this is a real count, not a
band. Name each export `returns_<year>.tsv` (they arrive UTF-16 and
tab-separated whatever the extension says) and put them in one directory.

A slider under the legend's colour ramp raises a floor on the return rate,
hiding every precinct below it so the strongest turnout stands out on its own.
The greyed part of the ramp shows how much of the range is cut, and the
threshold travels in share links.

Only elections run on the current precinct map can be used. Denver redrew
precincts for 2022, so the 2019 and 2021 exports carry 356 precincts against
today's 301; 283 of those numbers still exist but do not cover the same ground,
and the builder refuses an export that does not join cleanly rather than
mapping the wrong precincts.

Regenerate with:

    python3 tools/convert_shapefile.py /path/to/Maps data/precincts.geojson
    pip install numbers-parser
    python3 tools/build_elections.py "/path/to/Election Results"
    python3 tools/build_returns.py "/path/to/Returns"

Output is `data/precincts.geojson` (301 features, ~306 KB), `data/districts.geojson`
(~287 KB), `data/elections.json` (~12 KB) and `data/returns.json` (~10 KB). `numbers-parser` is a build-time
dependency only and stays out of `requirements.txt`.

**Demographics** — American Community Survey 5-year estimates by census tract,
from data.census.gov, plus the TIGER/Line tract shapefile for Colorado
(`tl_<year>_08_tract.shp`). Put both in one directory and run:

    python3 tools/build_demographics.py /path/to/Demographics

Output is `data/tracts.geojson` (178 Denver tracts) and
`data/demographics.json`.

These are drawn on their own geography rather than apportioned onto precincts,
and that is deliberate. The Census publishes nothing by voting precinct. Blocks
nest inside Denver's precincts and could be summed exactly, but ACS estimates
are not published at block level, so a precinct figure would be an
apportionment presented as a measurement. Every value keeps the margin of error
the Bureau published with it, the map shades between the 5th and 95th
percentile, and any tract whose margin exceeds 30% of its estimate is drawn
with a dashed edge. In the 2020-2024 median household income table that is 42
of 174 tracts, one of them $121,379 give or take $82,893.

The margin of a share is not the numerator's margin divided by the
denominator. The numerator is part of the denominator, so the two move
together, and the ACS handbook subtracts that shared variance. Skipping the
correction overstates every share: renter-occupied came out at a median margin
of 10.8 percentage points before it, against 8.4 after.

Reliability is judged two ways for the same reason. A median in dollars is
measured against its own size, flagged over 30%. A share is measured in
percentage points, flagged over 10, because a 3-point margin on a 4% poverty
rate is a good estimate even though it is 75% of it.

Summed across the 178 tracts the tables give Denver 718,877 people, 335,428
households, 21.6% of households with children, 51.2% renter-occupied, 23.9%
speaking a language other than English at home, and 11.2% below poverty.
Households and occupied housing units come from different tables and both total
335,428, which is a useful check that the join is right.

Two quirks of the ACS export are worth knowing. The Bureau top-codes a median
it will not publish exactly: Washington Park and Hilltop both come through as
"250,000+", which is the two richest tracts in Denver rather than missing data,
so the builder reads them at the cap and the map says "or more". And a genuine
blank, written "-", means too few households to survey; those tracts are left
unfilled rather than coloured. In Denver that is the airport and one other
unpopulated tract.

The precinct detail bar names the tract a precinct's centre falls in. It is
labelled as the tract, not as the precinct, because the two geographies cross.

## Controlling what is public

`data/config.json` decides which panel sections, contests, return years,
demographic measures, boundary layers and precinct detail fields the public
sees. Everything true is the full map.

The switches are not cosmetic. The server filters each payload to match, so a
contest that is switched off never leaves the server and cannot be read out of
`/data/elections.json`. Hiding a row in the panel alone would have shipped the
data anyway.

`/admin` is a switchboard for building that file. It saves nothing: set the
switches, copy the config, commit it, deploy. It can be public without risk,
since it cannot change what the server serves and the server does not serve
what the committed config hides.

The config lives in the repo because Render's free tier has no persistent disk
and spins down when idle, so a file written at runtime would not survive, and
the two gunicorn workers would not agree on it. A missing or malformed config
means show everything, so a bad edit degrades to the full map rather than a
blank one. The config hash is folded into the data URLs, so switching something
off busts the browser cache instead of leaving the old payload in place for a
day.

## Analytics

Set `GA_MEASUREMENT_ID` in the Render dashboard to a GA4 id (`G-XXXXXXXXXX`) to
switch Google Analytics on. Unset, nothing loads at all, so local runs and forks
stay untracked. A value that is not a well-formed id is ignored rather than
written into the page.

Two things are deliberate. Share codes carry the whole map state, so reporting
them as page paths would scatter one page across thousands of URLs; every
shared view is reported as `/s` with a `shared_link` flag instead. And the
search event records only whether someone searched by address or by precinct,
never the text they typed, so nobody's home address ends up in a third party's
analytics. `/admin` is not tracked.

Events: `page_view`, `layer_view` (which shading was chosen),
`boundary_toggle`, `search`, `share_open`, `image_open`, `image_download`
(format and size only).

## Statewide legislative districts

`/state` is a second map: all 65 Colorado House districts and all 35 Senate
districts, no precincts, with a toggle between the two chambers. The Denver map
links to it from the panel header and it links back. `/house` was the original
path for one afternoon, before the Senate arrived, and still 301-redirects here
so any link already sent keeps working.

It is a separate page rather than another layer because nothing the Denver map
does has a statewide equivalent. Precinct search, ballot returns, demographics
and the district filters are all built around 301 precincts in one county.

`data/state_house.geojson` and `data/state_senate.geojson` are built from the
Census TIGER/Line 2024 chamber files by `tools/build_state.py`, simplified to
5 m with topology preserved and trimmed to six decimal places. The build asserts
the district numbers are exactly 1-65 and 1-35, so a silently short file cannot
ship.

5 m is deliberate. An earlier build used 120 m, which looks fine statewide and
is wrong the moment you zoom in: HD2's southern boundary follows the alley
stair-steps south of Alameda, and at 120 m those 622 vertices collapsed to 17 —
a clean diagonal through the middle of blocks, off by 79 m at worst. At 5 m the
same boundary keeps 47 vertices and is within 4.9 m, which is below the width of
the line that draws it. The cost is size: 1.1 MB and 750 KB rather than 200 KB.
`/data/*` is therefore gzipped on the way out when the browser offers to take it
(`_maybe_gzip`), which brings them to 329 KB and 223 KB — and Denver's own
precinct file from 306 KB to 56 KB as a side benefit. Each chamber is fetched
only when first asked for, then kept in memory, so opening the page downloads
one of the two.

The detail bar names the sitting member for the district, from
`data/legislators.json` (the Colorado General Assembly directory, retrieved
2026-10-01). That file is a hand-maintained snapshot, not a feed: it reflects
members serving now, including one Senate seat filled by vacancy appointment,
and it will need re-checking after the 2026 general election. The build
validates it has all 65 and all 35 with no gaps. If the fetch fails the map
still works and the member line reads as a dash — a name is a nicety, the
boundaries are the point.

District numbers are placed by collision, largest district first, rather than
appearing all at once past a fixed zoom. Statewide, the thirty-odd Front Range
seats are a few pixels across and their numbers would sit on top of each other;
this way the rural seats are labelled at the opening view and the metro ones
resolve as you zoom in.

Where each number sits inside its district is the pole of inaccessibility: the
interior point furthest from any edge. A centroid can fall outside a crescent
or an L entirely, and `representative_point()`, which was used through v39,
only promises a point somewhere inside -- it takes whatever a horizontal scan
line hits, which for Senate 33 was 0.22 miles from the boundary, close enough
to read as belonging to the neighbouring district. Every district's number is
now at least 0.88 miles clear of its own edge, and multipart districts are
labelled in their largest part. The build prints the tightest three so a future
boundary change that pushes a number back against an edge is visible.

### Picking a district, and shading by party

The panel's number box became a dropdown in v41 and an expandable roster in
v42. It lists every district with the member's portrait and name, so you can
find Steph Vigil without knowing she is running in 16, and it doubles as the
reference for who holds what. There is a filter box because sixty-five faces
is a lot to scan, matching on name, number or party letter. It stays in sync
with the map: clicking a district marks it in the list and names it on the
collapsed button, and reopening the list scrolls to the member you picked. The
selected member's portrait also appears in the detail bar at twice the list's
size, since that bar is about one district rather than all of them.

The portraits are hotlinked from leg.colorado.gov rather than copied here.
They are permanent Rails blob URLs that redirect to a freshly signed S3 URL on
each request, so they stay current on their own; mirroring a hundred official
portraits onto a free-tier service would mean re-hosting someone else's images
and watching them go stale the day a member is sworn in. They load lazily, so
the page costs nothing until the list is opened, and a seat whose holder has
not been photographed yet -- nine of them, all recent vacancy appointments --
shows their initials instead. If the state's server is unreachable the list
falls back to initials rather than showing broken images.

The detail bar also gives the date the member took the seat, labelled "in
this seat" rather than "serving since" because that is what the data actually
says. Open States opens a new record when a district number changes, so Julie
McCluskie reads as January 2023 in House 13 although she has been in the
chamber since 2019; she was House 61 before redistricting. Taking that figure
for length of service would understate the tenure of everyone redistricted in
2021, so the label names the seat, not the career. House 32 has no date, for
the same reason it has no portrait.

`tools/build_legislators.py` adds those URLs from the Open States people
dataset and, more usefully, cross-checks it against the roster: every one of
the 100 seats agrees on surname and party, which is how the one real error was
caught (Lorena Garcia should be Lorena García). House 32 is not in Open
States at all. That is a gap in their data, not a vacancy: Manny Rutinel won
the seat unopposed in 2024. (An earlier version of this README guessed it had
been filled by appointment; the election results in v46 showed otherwise.)

"By party" recolours the districts from the same member file, blue for the
Democratic seats and red for the Republican, with the chamber's split in the
legend (43-22 in the House, 23-12 in the Senate as of this writing). The fills
are deliberately muted. A full-strength red and blue at statewide zoom fights
the district numbers printed on top of them, and the point is to read the
pattern, not to shout. A selected district keeps its own colour and gets a
heavier outline instead, because turning a Republican seat blue on click would
be worse than useless. If the member file fails to load, party mode shades
everything grey rather than guessing.

### On a phone

At phone width the desktop layout left the map a strip between a panel across
the top third and a detail bar across the bottom quarter, with the selected
district half under one of them. Since v45:

- The panel collapses to its title as soon as you pick a district or start
  dragging the map, and reopens from the chevron or by tapping the title.
- The detail bar becomes a compact card, portrait on the left and three short
  lines on the right, about 110px instead of 190.
- Zooming to a district measures what is actually covering the map -- the
  panel down the left on a desktop, across the top on a phone, the card along
  the bottom on both -- and frames the district in the space that is left.
  This fixed the desktop too, where the panel used to sit over the western
  edge of whatever you had picked.
- Touch screens get no hover styling or tooltips. A tap fires mouseover, so the
  tooltip appeared on tap and stayed stuck until the next one.
- The roster's filter box is 16px on a phone, because iOS zooms the whole page
  into any smaller input, and it no longer grabs focus when the list opens,
  which raised the keyboard over half the list before anyone had chosen to type.
- The map credit is shortened to one line so the card does not cover it.

A phone held sideways is wider than 700px and keeps the desktop layout, which
suits a short wide screen better than a panel across the top. The panel
scrolls within the window there instead of running off the bottom.

### Shading by margin of victory

"By margin" colours each seat by how comfortably it was last won: the
winner's party picks the hue and the size of the win picks how dark, in five
steps -- under 5 points, 5-10, 10-20, 20-40, and 40 or more. A seat with no
opponent on the ballot takes the darkest step. House 16, won by 3 votes out
of 41,279, is the palest pink on the map.

Steps rather than a continuous ramp because nobody can tell a 23-point blue
from a 27-point one, but everyone can tell a seat decided by a handful of
votes from one that was never in play. The fills are drawn nearly opaque in
this mode, since at the usual transparency the basemap greys each step toward
the next.

Margin is (winner - runner-up) / all votes cast in the race, so a
Libertarian's votes widen the denominator instead of being ignored. Under one
point the detail card gives the lead in votes ("won by 3 votes"), because
"0.01 points" hides how close it was.

The data is `data/results.json`, built by `tools/build_results.py` from the
Secretary of State's certified precinct returns as published by OpenElections.
Every House seat was last on the ballot in November 2024. Senate terms are
staggered, so 18 seats were last contested in 2024 and 17 in 2022; the legend
says which. Colorado fills vacancies by appointment, so in twelve seats the
person who won the last election is no longer the person holding it. The card
says so ("Shannon Bird won it; Lori Goldstein was later appointed") rather
than lending the appointee someone else's margin. In every one of those twelve
the appointee is from the winner's party, so the colour is still right.



The map moves in half zoom levels. A whole level doubles the scale, which over
a county this size overshoots whatever you were looking at, so the +/- buttons,
the keyboard, a double-click and the wheel all step by half. Leaflet needs
`zoomSnap` set to match `zoomDelta`: `zoomSnap` is the grid the map is allowed
to land on, and leaving it at 1 rounds every half step straight back.

Share links carry the half, written as `z13.5`. Whole numbers still write as
`z13`, so every link sent before this opens exactly as it did. At a half level
Leaflet keeps serving tiles from the nearer whole level and scales them, which
is a slight softening of the basemap; the precincts, outlines and numbers are
drawn from geometry and stay sharp at any zoom.

### Looking up an address

The statewide map has its own address box. Type an address or a place name
anywhere in Colorado and it drops a pin, selects the House or Senate district
it falls in, and the detail card names the district in the other chamber with
a link across ("Also in Senate District 31 · Matt Ball (D)"). Switching
chambers keeps the pin and selects its district there.

The lookup goes through `/api/geocode?scope=co`, the same endpoint the Denver
map uses with a statewide scope added; the Denver map's behaviour is
unchanged. Statewide, the Census geocoder is tried first, because it matches
against the TIGER address ranges the district boundaries come from and is far
better than OpenStreetMap at rural street addresses. Nominatim is the
fallback, for place names like "Grand Junction" that the Census matcher
rejects. A Census match in another state is ignored.

The district is found in the browser, by testing the point against the same
polygons the map draws, so the answer can never disagree with the picture.
The test honours holes: House 54 surrounds House 55 and has a hole where 55
sits, so a Grand Junction address lands in 55, not 54.

A geocoded point is an estimate, often placed near the street centreline, and
district lines often run down the middle of a street. When the point is within
60 m of any district line the card says so and suggests confirming with the
county clerk, rather than answering with false confidence. Only the kind of
result (found, or outside Colorado) goes to analytics, never the address.

### Small fixes in v47

- District numbers are centred on their label points. A Leaflet divIcon with
  no iconSize puts its top-left corner on the point, so every number sat about
  6 px right of and 12 px below where it was placed: invisible in a big
  district, enough to push House 55's number onto its own edge.
- In "By party" and "By margin" the district borders are white, the usual
  choropleth convention. The thin blue border vanished over dark blue fills
  and read as a third colour between two reds.
- The selected district is outlined twice, a wide white line under a narrow
  near-black one, in its own pane above every fill. Any one colour disappears
  against some fill on this map; the pair always has an edge that contrasts.

### Congress

Colorado's eight U.S. House districts are the third chamber on the same page:
a "Congress · 8" button beside House and Senate, and `/congress` opens the page
on it directly. The Denver map links to it from its header. Keeping it one page
means the address lookup, roster, party and margin shading and detail card all
work for Congress without being written twice, and an address lookup now
answers all three at once: the card for one chamber links to the other two.

- Boundaries: Census TIGER/Line 2024 `tl_2024_08_cd119`, the 119th Congress
  districts, built by `tools/build_state.py` at the same 5 m tolerance as the
  legislature. The shapefile is kept in the Maps folder under `Congress/`.
- Members, party and "in this seat since": the unitedstates/congress-legislators
  dataset, via `tools/build_congress.py`. The date is the start of the member's
  unbroken run in that district number, so Lauren Boebert reads January 2025:
  she held the 3rd district before moving to the 4th.
- Portraits: the official House photographs, which are federal works in the
  public domain, so unlike the state legislature's they are kept in
  `static/congress/` rather than hotlinked. Eight files, about 56 KB together.
- Results: the 2024 U.S. House returns from the same OpenElections file as the
  legislature, added to `data/results.json` by `tools/build_results.py`. The
  8th is the closest: Gabe Evans by 2,449 votes.

### The layer tool

The stacked-squares button under the zoom controls switches the basemap
(Muted gray, Street map, Satellite) and three overlays:

- **Roads on top**: Esri's transportation reference layer, drawn in its own
  pane above the district fills, so streets and their names show through any
  shading. This is the one for working out which side of a street a line runs.
- **Town names on top**: place labels, the same way.
- **Outlines only**: drops the fills to a faint tint and draws every boundary
  in a firm dark line, so a street basemap reads clearly underneath.

The map now zooms to 17 rather than 14, close enough to see individual blocks.
Every layer is from Esri, the host the map already used.

## Labels on the map

A precinct shows its number as soon as its own shape has room for it, not when
the map crosses one zoom level. Green Valley Ranch and Montbello are large
enough to label at zoom 12; the few-block precincts downtown wait until 14.
Everything switching on together meant the whole county stayed blank until the
smallest precinct fit, which is two zooms later than most of the map needed.

Room is measured against the precinct's bounding box, which overstates it for
an L-shaped precinct. That is the forgiving direction: the numbers carry a
white halo, so one that is slightly crowded still reads.

The hover chip that names a precinct is suppressed only once essentially every
precinct is carrying its own number, so it keeps working through the zooms
where only the big ones are labelled.

## Share links

`/s/<code>` carries the whole view. The code is `~`-separated: a base36 bitmask
of the boundary layers first, then optional segments for the district filter
(`f`), contest (`e`), demographic measure (`d`), return year (`b`) and its
threshold (`t`), basemap (`m`), view-only (`v1`), selected precinct (`p`), and
last the view itself (`z<zoom>@<lat>,<lng>`).

Every control in the panel that changes what you see is in there, which is the
point: a link that quietly drops one setting is worse than no link. Two bits
are inverted on purpose -- bit 128 means "precincts hidden" and bits 256 and
512 mean the precinct and district numbers are *off* -- so that links written
before those things were shareable still open the way they always did, with
all three on.

A view-only link (`v1`) removes the controls panel outright rather than
collapsing it, so there is no caret to find and nothing to reopen. It is what
the Squarespace embed uses.

## Downloading the view as a picture

The **Image** button writes the current view to a PNG or JPG at one, two or
three times the size it is on screen, and the sheet shows the exact pixel
dimensions before you commit. The picture is the map area only: no controls
panel, no modal, no zoom buttons.

It is composited by hand rather than with a DOM-to-canvas library. On screen
the map is only ever three things -- tile images, the canvases Leaflet paints
the precincts and outlines into, and a handful of text labels -- so the
exporter walks the panes in z-index order and handles those three cases. That
keeps the app free of another dependency and, more usefully, lets the labels,
the scale bar, the "Showing" key and the credit line be *redrawn* at the
output size rather than upscaled, so they stay sharp at 3x. The basemap and
the precinct shapes are upscaled from what is on screen, which is the usual
trade for this kind of export.

Tiles are the one wrinkle. Tiles already on screen were fetched without CORS,
so drawing them straight into a canvas would taint it and `toBlob` would
throw. Putting `crossOrigin` on the live tile layers would fix that and break
the basemap outright the day Esri or OSM stopped sending the header, so the
live layers are left alone and each visible tile is re-requested at export
time as a CORS twin. A twin that fails is skipped, and the sheet says how many
were missing rather than handing over a map with silently blank ground.

The credit line is drawn into the corner of every picture, because the
attribution has to travel with the image once it leaves the page.

A view-only share link has no panel, so it gets a small download button under
the zoom control instead. `data/config.json` can switch it off with
`"actions": {"download": false}`.

## Run locally

    pip install -r requirements.txt
    python app.py
    # http://localhost:5000

## Deploy on Render

New Web Service pointed at this repo:

- Runtime: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 60`
- Health check path: `/healthz`

`render.yaml` is included as a Blueprint if you prefer that route.

## Known artifacts

Precinct polygons are simplified to ~1.5 m each, independently, which pulls
shared edges very slightly apart and leaves about 31,000 m2 of overlap slivers
across the whole county, roughly 0.008% of its area and 1 to 1.6 m wide. The
source shapefile has exactly zero overlap; this is display simplification only,
and every district overlay is dissolved from the exact geometry rather than
from these. Shapely's `coverage_simplify` would remove the slivers entirely,
but at the same file size it costs 40 m of positional error, and at the same
accuracy it doubles the file. The slivers are the better trade.

## Notes

Leaflet 1.9.4 is vendored in `static/leaflet/` rather than loaded from a CDN,
so the app has no third-party script dependency at runtime. Basemap tiles are
still fetched from Esri (World Light Gray Canvas) and OpenStreetMap.

## Counties (v51)

`/counties` opens the statewide page on Colorado's 64 counties (also a fourth
button, "Counties · 64", next to House, Senate and Congress, and a "Counties"
link in the Denver map header). Each county shows its seat, 2020 population,
the 2024 presidential result, and the House, Senate and congressional
districts its residents live in, each a link that jumps to that district.
House, Senate and congressional cards now list the counties they span, with
each county's share of the district's residents.

By party and By margin shade counties by the 2024 presidential vote
(Harris 23 counties, Trump 41). The address lookup reports the county too.

Boundaries come from the 2020 Census blocks dissolved by county, so county
lines match the TIGER legislative lines exactly; the overlap shares come from
assigning each 2020 block to its county and districts. Built by
`tools/build_counties.py`; the source files and the two helper scripts
(dissolve.py, overlap.py) are in the Maps folder under Counties/ and Scripts/.

## RTD board (v52)

`/rtd` opens the statewide page on the 15 RTD Board of Directors districts
(A to O); there is also an "RTD board · 15" button and an "RTD" link in the
Denver map header. Each district shows its director, when the seat is next on
the ballot, the November 2026 candidates where it is, its 2020 population and
the counties it covers. County cards now list their RTD districts too, and the
address lookup reports the RTD district. There is no party or margin shading,
since the board is nonpartisan.

Boundaries are RTD's own (RTD_GIS_Boundaries/FeatureServer/1, the 2022 plan),
saved in the Maps folder under RTD/. Director names come from the Board of
Directors page rather than that service, which still lists Vince Buzek in J.
Built by `tools/build_rtd.py`; populations from Maps/Scripts/rtd_overlap.py.

Also fixed: on a phone, the collapsed panel kept showing the chamber buttons.

## Senate cycle: seats up in 2028 and 2030 (v53)

On the Senate view, a "Next election" row filters to the seats up in 2028 or
2030. Seats not up that year fade; the rest are shaded by the party that holds
them from January 2027 (or by margin, with By margin on). A panel lists the
Republican seats up that year ranked by the 2024 presidential vote inside the
district (flip targets, most Harris-leaning first) and the Democratic seats
closest first (seats to defend); each row zooms to the district. Every Senate
card now shows when the seat is next on the ballot and the 2024 presidential
margin in the district.

Classes: the 17 seats elected in 2026 are up in 2030; the 18 elected in 2024
are up in 2028, including the four (17, 21, 29, 31) filled by special election
in 2026 for the rest of a 2024 term. Senate results for the 21 seats on the
2026 ballot are AP-called and unofficial until certified on Nov 30, 2026.
Built by `tools/build_senate_cycle.py` into `data/senate_cycle.json` and
`data/results.json`. The presidential margins come from the 2024 precinct file,
whose ten-digit codes carry the Senate district in digits 2-3.

Also: Denver's city and county limits are now drawn in blue on every
statewide view (data/denver_outline.geojson).

v54: the flip-target list labels the right-hand number "Pres." (the district's 2024
presidential margin) so it is not read as the senator's own race margin, and the
Senate card says "district voted Harris +0.7 for president in 2024".

## Members from January 2027 (v55)

The statewide pages now show who holds each seat after the November 2026
election: all 65 House seats, 35 Senate seats and the eight congressional
seats (House 49 D / 16 R, Senate 24 D / 11 R, Congress 7 D / 1 R). Anyone new
to a seat carries a "Takes office January 11, 2027" note (Congress: January 3)
in place of an in-seat-since date and has no portrait yet; representatives
moving to the Senate keep their House portrait. Jeff Bridges stays in SD26 with
a note that he becomes treasurer and a vacancy committee fills the seat.

House and congressional "last election" lines and By margin shading now use the
2026 races. Built by `tools/build_2026_members.py` (House and Congress) and
`tools/build_senate_cycle.py` (Senate; runs without the precinct csv by reusing
the stored 2024 presidential margins). Counts are unofficial SOS figures as of
Nov 13, 2026, AP-called; re-run both with the certified abstract.

v56: 2026 winners are treated as the members of record, with no "elect" notes or
"unofficial" labels. SD26 is vacant: Jeff Bridges resigned Nov 30, 2026 to
become treasurer, and a Democratic vacancy committee will fill it (the Senate
cycle panel still counts it as a Democratic seat).

## Schools (v57)

A "Schools (DPS)" checkbox under Boundaries puts a dot on every listing in the
DPS School Choice directory (203 schools, pulled November 2026, placed by
address); high schools are larger and darker. Hover or tap a dot for the name,
School Board district (April 2024 map) and City Council district. Off by
default; share links carry it as layer bit 1024, so older links open without
dots. /admin can switch it off, and then schools.json is served empty.

Built by `tools/build_schools.py` from the District Size Options page made for
the DPS Board expansion bill. That page stores schools as points in its own
map drawing, which is a linear scale of Denver's bounding box, so the builder
maps them back to latitude and longitude and checks every school against both
its School Board and City Council district (405 of 406 inside; the one miss is
3 m over a line, from rounding). Grade levels are not in the directory.

Also in v57: the statewide card checks for a vacant seat first, and the leftover
"takes office in January 2027" note is gone.

v58: the Ballot Returns section is switched off in data/config.json, so the panel
hides it and returns.json is served empty. Turn it back on from /admin.

v59: school names show beside the dots from zoom 15, whenever Schools (DPS) is on.
They are labels like the neighborhood names, so the Image download includes them.

v59 also: hover a City Council or School Board district number to see who holds
the seat (data/officials.json, as of Dec 17, 2026; edit it after an appointment
or election). Clicking a number still selects the precinct under it. School
districts are now taken from where each dot sits on the map's own boundaries
(Lake Middle School: Council 3, not 1 as the source page had it).

v60: school dots never overlap. Dots that would touch at the current zoom are
stacked in a short column centred on their real spot (shared campuses such as
Manual HS/MS stay stacked at every zoom). A "Show: All schools / High schools
only" menu sits under the Schools row; share links carry it (layer bit 2048).

v61: School Board Elections section hidden (config sections.elections false).

v62: panel regrouped. Search and a two-menu district picker (type + number) sit together at the top; a "Show on map" heading separates the layer sections. The five old district menus remain hidden behind the picker so share links and Reset work unchanged.
