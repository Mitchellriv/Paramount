---
name: phasing-map
description: Make a customer phasing map for a mill & pave (or sealcoat / paving) job — "phasing map", "phasing plan", "which streets on which day", "map for the HOA showing phase 1/2/3", "show the customer the order we're doing the roads". Builds the Burnt Store Marina style sheet (thin colored outlines on a fresh Google satellite image, title box, street-name pins, BEGIN HERE, north arrow, scale) from the calendar scope screenshots, with outlines on the real asphalt edges, straight runs, square dead ends, aprons with the side streets, and square yards per phase. Mitch approved the Cypress Keep EST 28759 result on 12/10/2026 as "absolutely perfect".
---

# Phasing map (approved method, Cypress Keep EST 28759, 12/10/2026)

The approved sheet is `example-28759/FINAL_EST28759_Cypress_Keep_Phasing.png`. Every script used for it is in `example-28759/`. They have that job's coordinates hard-wired, so copy them to the new job's scratch folder and change the constants. Don't run them in place.

**Never email, draft or send the map to anyone. Mitch sends it himself (12/10).** Show it to Mitch with SendUserFile and save it in `_job files/<EST> <name>/`. Nothing else.

## Mitch's rules for the sheet (each one came from a correction)
1. **Never paint over Mitch's Google Earth screenshot.** Pull a fresh true-scale Google satellite image (`google_aerial.py`), like the permit site maps. His screenshots are only the scope reference.
2. **Style = Burnt Store Marina `PHASING.png`** (`example-28759/reference_BurntStore_PHASING.png`):
   - thin colored OUTLINES only, no fill; a white line under a 5 px colored line;
   - white title box top-left, on an unworked part of the image;
   - yellow pushpins with real street names (white text, black outline) and a "BEGIN HERE" pin where work starts;
   - north arrow and a 200 ft scale bar bottom right;
   - footer: `EST # | address | Paramount Asphalt & Sealcoating`.
3. **Title:** "Milling and Paving: <Site> Phasing Plan".
4. **Label phases PHASE 1 / 2 / 3, never DAY 1 / 2 / 3.** Mill and pave fall on different days, so each phase line shows `Mill <day date> / Pave <day date>`. Add a red note line, e.g. "Striping + car stops Fri 2/5. Cars out by 7:00 AM on mill and pave days."
5. **Colors used:** Phase 1 blue (30,90,255), Phase 2 orange (255,150,0), Phase 3 red (235,25,25).
6. **Outlines sit on the real asphalt edge, where asphalt meets grass or concrete.** Never on trees, concrete aprons, curbs or the public road.
7. **Clean straight lines** with few vertices, like Mitch's own Google Earth ruler polygons. Runs are straight along the curbs and corners are short chamfers. No wobbly blobs, no rounded smoothing.
8. **Dead-end streets get SQUARE ends** at the street's own width. Exception: where a phase meets a road, gate or circle it doesn't own, the end follows that edge as traced.
9. **Aprons (the curb-return flares) go with the SIDE STREET's phase, not the main road.** The main road's phase is only its own width, straight through every intersection.
10. **A separate lot with its own entrance** (e.g. a clubhouse lot) gets its own outline. It ends at the public road edge at its entrances, and buildings, islands and landscaping are left out.
11. **Report square yards per phase in chat, not on the sheet.** Compare them with the estimate. Cypress Keep's lot was not on EST 28759, which only came out of this measurement.
12. **Order comes from Mitch / the customer, not you.** Get dates from the calendar (nick@: milling Grape event, paving event), and say so if what Mitch says and the calendar differ.

## Coordinate systems (the #1 source of mistakes)
- `aerial/google.png` is full resolution. Its `google.json` gives `ft_per_px` (about 0.219 at zoom 20 in SW FL).
- Work grid (`S=2`) = full/4 × 2 = full/2. ft per work px = `ft_per_px*2` (0.438).
- The final sheet is a crop of the work grid. Cypress Keep needed a bigger second aerial (`aerial2/`), so it also has a pad offset. In the example, final px = lab px + (26, 392), lab = final − (26, 392). **Work out this offset once for the new job, write it at the top of every script, and test it.** Draw one mask over the bare crop and confirm it lands on the road before doing anything else. The first shade map at Cypress Keep had the sign backwards.
- `bare.py` writes `bare_final.png`: the exact final-sheet crop with no overlay. Use it for grids, registration and checks.

## Steps
1. **Gather the scope.**
   - Calendar attachments: Mitch's Google Earth screenshots with the scope drawn in red/yellow.
   - Any customer marked-up map.
   - Calendar dates for mill / pave / stripe.
   - Estimate totals (SY, tons) for the cross-check.
2. **Aerial:** `python .claude/skills/parking-site-map/google_aerial.py "<address>" "<job>/aerial" --w <ft> --h <ft>`. Make it big enough that the title box covers unworked land. Mitch's PC only: the key stays there.
3. **Street names and centerlines:** `python .claude/skills/phasing-map/fetch_osm.py "<job>/aerial" osm.json`. This is OpenStreetMap Overpass, no key. Esri reverse geocode gives building addresses, not road names, so don't use it for roads.
   - OSM centerlines ran true through the Cypress Keep intersections.
   - OSM may break a street at a subdivision line (Raleigh Ln / Thatcher Ct at the Enclave). Bridge those gaps by hand (`snap.py` bottom).
4. **Scope masks from Mitch's screenshots** (`map3.py`):
   - Fit an affine from 3–6 landmark pairs, then warp his red/yellow outline masks onto the work grid.
   - Close the outline with a ~27 px ellipse to fill the road between its two edges.
   - Flood-fill closed outlines.
   - Hand-trace any lot.
   - Split the phases by nearest hand-drawn centerline per phase.
   - Then `clean.py` / `sep_lot3.py` remove slivers, false links through trees, and the lot's connection to the streets.
5. **Snap to the real pavement:**
   - `edges.py`: GrabCut seeded with sure-foreground OSM centerlines (18 px) ∩ eroded scope; probable foreground = scope; background outside a 41 px dilation.
   - `snap.py`: holds each street's two edges parallel to its centerline at its measured width (85th percentile of road-pixel distance). It prints each street's width in ft. Check them: about 16–22 ft for these streets.
6. **Lots:** best is Mitch's own Google Earth polygon (step 8). Otherwise `lot3.py`:
   - an LAB color classifier, where asphalt = b<126, a≥123, L<170 (blurred 2 px), clipped to a hand boundary;
   - close 27, fill holes under 6000 px (cars), open 15, keep the biggest piece, approxPolyDP 9.
7. **Problem spots under trees or at gates:** hand-trace against a gridded zoom of `bare_final.png` (`fix2.py`). Stop the outline at the concrete with a straight line.
8. **Mitch's traced polygons beat anything automatic.** When he sends a Google Earth Ruler > Polygon screenshot ("this is how it should look"):
   - Read the vertices off the red dots in path order. The blue dot is the last point. Its closing edge often isn't drawn: close it anyway.
   - Run `python -I .claude/skills/phasing-map/register_trace.py <shot> bare_final.png '<[[x,y],...]>' poly.npy --mask <ruler dialog box>`.
   - Expect hundreds of RANSAC inliers. The area must match his Ruler "Area" within about 1–2% (2,626 vs 2,601 SY; 852 vs 850).
   - Then either draw his polygon directly with `cv2.polylines`, with no mask smoothing (`render_ge.py` `LP`), or OR it into the phase mask (`square.py` gate, `aprons.py` MAIN).
9. **Square the dead ends** with `square.py`:
   - Zhang-Suen skeleton (numpy, no scipy/skimage on this PC), pruned 25 iterations to drop fork spurs. The walker steps through staircase pixels and stops only at real branches.
   - Each end is cut and rebuilt as a rectangle at the street's local half-width.
   - It only touches ends at least 25 px from another phase, so junctions are left alone.
   - Run it on the side-street phases only, not the road that ends at a gate or public road.
   - Ends the skeleton misses get the PCA fallback (Downing Ln SE in the transcript: principal axis of nearby pixels, square to the tip).
10. **Aprons to side streets** with `aprons.py`:
    - The main road strip = Mitch's polygon where he drew one, plus pixels within (median half-width + 3 px) of the main road's OSM centerline.
    - Red pixels outside the strip and within 70 px of a side-street phase go to the nearest side-street phase.
    - A loop that is the same phase as the main road stays as it is.
    - Verify with a diff view that every moved pixel went to a side street and none was dropped.
11. **Render** with `render_ge.py`:
    - per phase: close 21, open 13, approxPolyDP 7 px (11 px for the long main road), `polylines` white 8 px under color 5 px, anti-aliased;
    - then lot polygons, pins, crop, title box, legend, note, north arrow, scale and footer.
    - Pin positions are hand-placed in work coordinates: put them on the street, not on a roof.
12. **Check before showing:**
    - Zoom crops of every intersection, every dead end, each gate / entrance, each lot, and anywhere under trees.
    - Look at the bare crop and the rendered crop side by side.
    - Then the full sheet at 40%.
13. **Square yards per phase:** count pixels in each phase × (ft per work px)² / 9. Split out the separate lot and any second association (yellow Enclave mask) so they can be checked against their own estimates. Mention gaps to Mitch: Cypress Keep streets measured about 9,050 against 8,611 on the estimate, and the lot (2,601) wasn't on it at all.
14. **Save:**
    - Copy the final PNG to `_job files/<EST> <name>/EST<#>_<Site>_Phasing.png` and the scripts plus key .npy files to `map_src/`.
    - Run `bash tools/backup.sh "<what>"`.
    - Show Mitch with SendUserFile. Do not send it to the customer or anyone else.

## Cypress Keep revision history (what each round taught)
1. v1 painted over his screenshot → "looks horrible" → fresh aerial (rule 1).
2. Order wrong → blue P1, orange P2 side streets, red P3 main road continuous end to end.
3. DAY labels → PHASE labels; new title; asked for SY per phase.
4. Downing junction blob; the lot joined to the streets → separated (the lot has its own entrance, Phase 2).
5. "Line up with the edge of the asphalt, straight corners" → GrabCut plus parallel edges.
6. "Clean up the lot, tie into the roads; red must match the asphalt" → outlines ended at the road edge and stopped running onto concrete or trees.
7. Mitch's lot polygon "this is how it should look" → register and draw his polygon as-is.
8. "Apply this concept to the other phases" → straight-line polygons everywhere (approxPolyDP, no blur).
9. "Extend to the grey circle, make the ends squared like this" → gate polygon plus square dead ends.
10. "Aprons will be done with the side streets, not the main road" → aprons.py. Mitch: "absolutely perfect."
