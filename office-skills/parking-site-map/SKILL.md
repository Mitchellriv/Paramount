---
name: parking-site-map
description: Draw a simple parking / striping site map for a permit (county or city asks for a parking layout on a mill & pave or resurface job). Use when Mitch, Nick or the office says "site map", "parking layout", "striping layout for the county", "the county wants a layout", "draw the parking", or a permit reviewer asks for stalls / aisles / ADA on a plan. Counts the existing stalls from Google satellite (google_aerial.py), builds a true-scale underlay, lays out stalls (as existing, or to code), renders an 11x17 PDF + PNG, and emails it only when told.
---

# Parking site map for a permit

Worked example: EST 27015 Hemingway Dr, final = **rev 11 (12/02/2026)**, submitted to Lee County. Files are in `example-27015/` here and in `_job files/27015 Hemingway/`.
- `example-27015/draw90.py` is the current drawing script (90° stalls, two-way aisle, gores at store entrances, stall widths from field gaps). Copy it into the new job's folder with that job's `hires.png`, then change the constants at the top: building faces `BX/BN/BS/BW`, `IX`, `SLAB_LEN`, `GAPS_FT`, `NSTALLS`, and the HC gap. It is not a general tool yet.
- `example-27015/hemingway_layout.png` is the rev 11 sheet (PDF too): 18 standard + 1 HC = 19.
- `draw45_rev6_old.py` is the superseded 45°/one-way/walkway version (revs 1-6). Don't start from it.

### How Hemingway got to rev 10 (lessons)
1. Revs 1-6: 45° stalls, one-way, 7' walkway. Owner rejected it on site and wanted normal 90° stalls, two-way, no hatched walkway.
2. Rev 7-8: 90° stalls, gores at the 5 store-entrance aprons, HC in the NE corner where the owner wanted it.
3. Rev 9: county reviewer (Guzman, Lee) said the HC stall must be near the building, in front of an entrance or touching a pedestrian route, with its 5' aisle part of the route to the entrance (LDC 10-260(g)(1)(a)); two-way aisle ≥ 20'; **show widths on the plan**.
4. Rev 10 (final): laid out from a field call with the crew measuring gap by gap from the north corner: 20' (2 stalls), 10'-8" apron gore, 40' (4), gore, 39' (11' std + 5' aisle + 12' HC + 11' std), gore, 39' (4), gore, 39' (4), gore, south remainder (2). Stalls in each gap are split evenly (all ≥ 9'). Mitch chose this HC spot knowing the aisle doesn't touch an entrance; if the county rejects it, that's the likely reason, and the fix is HC group against an apron (apron, 5' aisle, 12' HC, std, std).
5. Rev 11 (12/02, submitted): Guzman said the layout "looks good" and asked only for a drainage note. Added to the side panel under "DRAINAGE NOTE": "The mill and pave will not alter the existing grades or drainage patterns. Finished grades and drainage will remain the same as existing." **Put this note on every mill & pave layout from the start.** Before using it, check the estimate: pave thickness should match mill depth, or the grade rises (watch store doors / thresholds).

## 1. Find out what the reviewer actually wants
- First check `_permits/Permit Requirements by County.md`, if it exists (made by `prompts/permit-requirements-scan.md`), for what this county has asked for before.
- Search Gmail for the EST #, address, permit # and the office (`office@` = Krysta). The permit customer (owner, HOA president) is often not the county; find the reviewer's own email.
- Read the code sections the reviewer cites on the county's code site. **Codes get renumbered**: Lee LDC 10-260 was amended 6/16/2026, so old "(h)" citations are now "(g)". Read the current text in the built-in browser; Municode blocks web-fetch with a 403.
- Lee County LDC 10-260 (other counties differ, so check):
  - **Stall sizes:** 90° 9x18; 30/45/60° 8.5x18; parallel 8x22; ADA 12x18 plus a 5' aisle.
  - **Aisle minimums, one-way / two-way (old table):** 90° 22/24; 60° 18/24; 45° 12/22; 30° 12/22; parallel 12/20. **But** the Lee reviewer (Guzman, 11/30/2026) cited 20' two-way minimum under (g)(3) for the Hemingway resurface, so read the current text and go by what the reviewer writes.
  - **HC placement:** the stall must be in front of an entrance or abut a pedestrian facility; its 5' aisle must be part of the accessible route to the entrance (10-260(g)(1)(a)).
  - **Entrances:** 15' one-way, 24' two-way, 35' max.
  - **Other rules:** use one parking angle throughout; cars exit forward.
  - **ADA count:** 1 accessible stall per 1–25 stalls (FBC-A 208.2).

## 2. Count the EXISTING stalls on Google satellite first (Krysta, 12/09)
A site map is the real lot with the real stalls on it. An outlined work area with stalls spread evenly across it is NOT a site map (Ironwood 25606, 12/03: the first map was only a red outline; the second drew "6 @ 9'" spaced to fill the lot, not traced from the paint). Before drawing anything:
**Not on Mitch's PC (Krysta, claude.ai, anyone else)? Skip step 1 and go straight to section 2b (screenshots). Never ask anyone for the Google Maps API key, and never tell them to save it on their computer or paste it into PowerShell: the key stays on Mitch's PC only.**
1. (Mitch's PC only) Pull Google satellite, true scale:
   `python .claude/skills/parking-site-map/google_aerial.py "<address>" "<job folder>/aerial" --w 300 --h 300`
   It writes `google.png` (north up, ~0.22 ft/px at zoom 20 in SW FL), `google.json` (ft_per_px) and `google_grid.png` (10' grid). Key comes from the Lead Tracker's `GOOGLE_PLACES_API_KEY`; if it 403s, check that key's billing first (memory `project_maps_key_billing_off_2026_11_23`). Google is much sharper than the Esri export; use Esri (section 2a) only as a second opinion.
2. Crop each parking area, enlarge 3-4x, and put foot tick marks on the edges. Find every painted stripe and write its position in feet (e.g. north lot stripes at 44, 54, 64, 74, 84, 94 ft). Stalls = gaps between stripes; stall width = stripe spacing. Count ADA stalls (blue paint, symbol, hatched aisle), wheel stops, arrows, islands, curb lines and drive openings the same way.
   **Stalls are usually 9' wide (Mitch).** If the stripe spacing reads ~10', suspect the image scale before the paint: at Ironwood the Google building read 55' against 50' on Esri (about 10% big), so the "10'" stalls were really ~9' and the lot holds 6, not 5. Check the scale against one known length before you count.
3. Make a per-row table: row, stripe positions, stall count, stall width, depth. Total it.
4. Check it against what Mitch/the estimate/the crew says. **If they differ, stop and tell Mitch both numbers before drawing** (Ironwood: the aerial showed 5 marked stalls at ~10' in the north lot; Mitch confirmed 6 on 12/09, so faded or hidden stripes can make the aerial undercount. Mitch's count wins). Cars, shade, trees and faded paint hide stripes: say which rows you could not read and ask for a field count or a phone photo. Never fill a row with evenly spaced stalls to make a number fit.
5. Also look at Google Street View / the site-visit photos for rows the aerial can't show.

## 2b. Everyone but Mitch (claude.ai, Krysta): Site Map Aerial page, no API key
`google_aerial.py` only runs on Mitch's PC. Everyone else gets the SAME true-scale Google image from the Lead Tracker page (the key stays on Google's server):
**https://script.google.com/a/macros/paramountsealcoating.com/s/AKfycbxCh0pwA-B3Cc6UryT5S6LCRUhWJQmkLz1UDIQ2UfRLU-5Ue9JW7Nv-vz1lQ7T2NoXHJQ/exec?view=aerial** (signed in with a Paramount Google account).
1. Ask the person to open that page, type the address, tap Get aerial (bigger width/height if the lot is cut off, arrow buttons move it 50 ft), and download BOTH pictures: `<street>_aerial_10ft_grid.png` and `<street>_aerial_plain.png`.
2. The black strip at the bottom of each picture states the scale (1 ft = N px, north up). Grid lines are every 10 ft, yellow every 50 ft, measured from the top-left corner. Use those for stripe positions in feet.
3. Then count stripes exactly as in section 2 steps 2-5 (crop rows, enlarge, stripe-position table, confirm with the person before drawing). Stalls are usually 9' wide; if yours read far off 9', recheck.
4. Only if the page fails: Google Maps satellite screenshots of each row PLUS one Measure distance screenshot for the scale. Never scale a plain screenshot without a measured length.

## 2a. Esri true-scale underlay (second opinion; screenshots are NOT to scale)
1. Geocode in state-plane feet. SW Florida = FL State Plane West, US ft, EPSG **2237**:
   `https://geocode.arcgis.com/arcgis/rest/services/World/GeocodeServer/findAddressCandidates?SingleLine=<address>&outSR=2237&f=json`
2. Export Esri imagery for a box around that point, sized so 4 px = 1 ft:
   `https://services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/export?bbox=<xmin>,<ymin>,<xmax>,<ymax>&bboxSR=2237&imageSR=2237&size=<4*width_ft>,<4*height_ft>&format=png&f=image`
3. Measure building faces, curb or island edges and drive openings in pixels, then divide by 4 to get feet.

## 3. Field-measure before trusting the aerial
The aerial was 5' off at Hemingway (it showed 38'; the field tape showed 43'), and 5' can decide between a layout that passes and one that fails. Get from the field at minimum:
- the building-to-curb/island width;
- the building length;
- the drive openings;
- anything in the aisle (in the photo, a "structure" turned out to be a parked truck).

A notebook sketch photo works. Its EXIF rotation matters, so open it with `ImageOps.exif_transpose`.

## 4. Lay it out
- **"Restripe as existing" jobs (most resurfaces):** draw the stripes where they are now, from the section 2 table: same count, same widths, same angle. Draw each stripe at its measured position, not evenly spaced across the lot. Put the existing count on the sheet ("Existing: 5 stalls. Restriped as existing."). Only change the layout if Mitch says to, and then show both the existing and the new count.
- The work-area outline is light (thin dashed line, low fill) so the stalls are what you see first.
- **Width check:** stall depth + aisle must be no more than the measured width. 90° = 18 + 20' two-way min (Lee 11/30 reviewer) → 38'+; Hemingway had 43' = 18 + 25. 45° stall depth = L·sin45 + W·cos45 (9x18 gives 19.1'), spacing along the curb = W / sin45.
- **Measure gap by gap.** Get the field crew to tape from one building corner: each gap, each door apron. Then set `GAPS_FT`, `SLAB_LEN` and the stall count per gap (`NSTALLS`); the script splits each gap evenly. Check every stall is ≥ 9' wide.
- **Gores:** a hatched "NO PARKING / STORE ENTRANCE" gore in front of every door apron, and at any stall whose mouth sits in an entry drive.
- **ADA stall:** 12' stall + 5' hatched aisle (17' total). Put it where Mitch says, but tell him first if the aisle won't touch an entrance or walkway; reviewers check that. Aisle goes on the passenger (north/right) side for nose-in parking. Sign marker + wheel stop.
- **Mitch's defaults (Hemingway rev 10):**
  - 90° stalls, 18' deep;
  - two-way drive aisle with arrows both ways;
  - no walkway hatch, no door slabs drawn;
  - 6" white stripes;
  - concrete wheel stops;
  - **no entrance/exit signs**.
- **Dimension every width** on the plan (reviewers ask): "n @ w'" per gap, the HC 12' + 5' aisle, the 11' stalls beside it, one apron gore, and the 18' / aisle / total widths along the bottom.

## 5. Keep the sheet simple (Mitch's rule)
**On the sheet:**
- title and address;
- a stall-count box (standard / handicap / total, per lot/row), counted from the stripes as in section 2, and one line on traffic flow;
- the DRAINAGE NOTE (mill & pave won't change existing grades or drainage), which Lee asked for;
- the plan with stall / aisle / gore dimensions;
- the legend;
- a title block (Paramount, CGC 1539362, owner, date, scale).

**Leave off:** general notes, code citations and "draft" stamps. Mitch removed all of these. The one exception is "25' drive aisle (20' min.)" in the side text, added because the reviewer asked for the aisle width.

## 6. Send
- Show Mitch the PNG first, next to the enlarged aerial crop of each row with the stripe positions marked, so he can check the count; revise until he says it's right.
- Email only when he says to. The usual route (Hemingway final):
  - send the final to the owner first, CC office@ and gil@, as a reply in the owner thread: "final version as discussed on site... if it's good to go, please confirm and we'll send it to the office to submit to the county";
  - after the owner confirms, Krysta (office@) submits it to the reviewer;
  - if the county rejects again, the fallback is an engineer for full drawings.
- Attach the PDF using a sha256 file reference with `send_message` or `create_draft`. With a file attachment, use `replyToMessageId` + plain `to`/`cc`; `replyThreadId` is refused.
- Copy the files to `_job files/<EST> <name>/` and run `bash tools/backup.sh`.
