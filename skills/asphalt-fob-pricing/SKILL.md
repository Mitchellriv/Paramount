---
name: asphalt-fob-pricing
description: >
  Paramount Asphalt & Sealcoating — Asphalt FOB Pricing Master Updater. Works from any device (phone,
  web, office) through the Google Drive and Google Sheets connectors; no local files. Use whenever Mitch
  drops new vendor pricing sheets into the _pricing_uploads Drive folder, uploads a vendor FOB pricing
  PDF/xlsx in chat, or says anything like "update the pricing master", "new FOB pricing came in",
  "ingest this pricing sheet", "update asphalt pricing", "Ajax sent new prices", "CWR sent pricing",
  "Ranger price list", "update Halley pricing", "OHLA pricing", or "Preferred sent their sheet". Parses
  each vendor file, shows a diff of old vs new prices, and after approval updates the vendor tab in the
  "Paramount Plant Pricing Master (Google Sheet)", keeping the 7% FL tax column as a formula, then logs
  the processed file.
---

# Paramount Asphalt — FOB Pricing Master Updater (Google Drive version)

This skill runs entirely through the **Google Drive** and **Google Sheets** connectors, so it works
the same on Mitch's phone, the web, or the office computer. Never use a `C:\` path, a local Drive
mirror, openpyxl, or LibreOffice for this workflow.

## Key Files (Drive IDs)

| What | Name | ID |
|---|---|---|
| **Master (source of truth)** | Paramount Plant Pricing Master (Google Sheet) | `1AbOd0Ev0U89gfGLdYl9p6DZjkanNdooDnd5F1xAWxlc` |
| Dropoff folder | `_pricing_uploads` | `1US2qnHBESTExeqR05efXFsAdYer6UhCz` |
| Parent folder | GOOGLE DRIVE PARAMOUNT COWORK / ASPHALT PLANTS | `1bVnKw23S6UOa1de0Bg9OH1VEZCxScSwg` |
| Old xlsx (frozen backup — do NOT edit) | Paramount_Plant_Pricing_Master.xlsx | `1KDOjKTBi_L4BPpjOh-qcOqsTnac_aoHf` |

Master link: https://docs.google.com/spreadsheets/d/1AbOd0Ev0U89gfGLdYl9p6DZjkanNdooDnd5F1xAWxlc/edit

If a master ID ever stops resolving, search Drive with
`title contains 'Plant Pricing Master' and mimeType = 'application/vnd.google-apps.spreadsheet'`
and confirm with Mitch before using what you find. There are several stale `.xlsx` copies of the
master in Drive — ignore all of them.

---

## Master Structure

**Tabs:** `Summary`, `AJAX`, `CWR`, `HALLEY`, `PREFERRED`, `RANGER`, `OHLA`, `Processed Log`

**Rows 1–5 on every vendor tab:**
```
Row 1  A1: <VENDOR> — FOB Plant Pricing
Row 2  A2: "Effective Date:"   B2: <date>    C2: "Source File:"   D2: <source description>
Row 3  A3: Notes: FOB plant price, before FL 7% sales tax and trucking...
Row 4  blank
Row 5  headers
Row 6+ data
```
Effective date goes in **B2**, source file in **D2**. (The old version of this skill wrote the source
to B3. That was wrong.)

**Columns (row 5 headers):**

| Col | Header | Contents |
|---|---|---|
| A | Plant | e.g. "Plant 1", "Okeechobee", "Miami Plant" |
| B | Location | e.g. "North Venice", "Palm City, FL" |
| C | Mix Type | Vendor's exact label, e.g. "S-1", "FC-12.5 TLC" |
| D | FOB $/ton | Pre-tax number, e.g. 96.30 |
| E | FOB + 7% Tax | **Formula only: `=D{row}*1.07`** |
| F | Notes | Effective date, DERIVED flag, "Call for quote", etc. |
| G | Mix Design | FDOT design number — **never overwrite** |

**Column G rule:** Mix design numbers are entered by Mitch. Never write to column G during an ingest.
Leave existing values alone.

**Processed Log tab** columns: Processed Date | Vendor Tab | File Name | Drive File ID |
Vendor Effective Date | Rows Updated / Added | Notes

---

## Tools — How to Read and Write

- **Find files:** `search_files` with `parentId = '1US2qnHBESTExeqR05efXFsAdYer6UhCz'`
- **Read a vendor PDF:** `read_file_content` (or `download_file_content` for long PDFs — read_file_content
  stops at 80 pages). If Mitch attached the file in chat, read it directly instead.
- **Read the master:** Google Sheets `get_values`, e.g. `RANGER!A1:G200`
- **Write prices and text:** Google Sheets `update_values` (columns A–D and F only)
- **Write tax formulas:** Google Sheets `update_formulas` for column E
- **Insert rows inside a plant/vendor block:** Google Sheets `insert_dimension` (needs the tab's sheetId,
  which `get_spreadsheet` with field `sheets.properties` returns)
- **Log processed files:** Google Sheets `append_values` on `Processed Log!A1`

Google Sheets calculates formulas live. No recalc step is needed. If column E shows blank after a write,
it means a static value or empty string was written instead of the formula. Fix the formula.

---

## The Workflow

### Step 1 — Find new files
List the `_pricing_uploads` folder. Then read `Processed Log!D:D` and skip any file whose Drive ID is
already logged. Also accept files Mitch attaches directly in chat.

Map each file to a tab by filename prefix or by the vendor named on the sheet:
`AJAX` → AJAX, `CWR` → CWR, `HALLEY` → HALLEY, `OHLA` / Community Asphalt → OHLA,
`PREFERRED` → PREFERRED, `RANGER` → RANGER. If it's unclear, show Mitch the filename and ask.

### Step 2 — Parse each file
For each asphalt line capture: plant, location, mix type (vendor's exact text), FOB $/ton as a number
(strip `$`, commas, notes), and the effective date.

**Asphalt mixes only.** Skip base rock, FDOT spec materials, CDG, primer, tack coat, liquid binder,
flex base. If unsure about a row, flag it and ask.

### Step 3 — Show the diff, then wait
Read the current tab with `get_values`. Match rows on **Plant + Mix Type** (case- and
whitespace-insensitive). Show:

```
CWR — Okeechobee  (effective 2026-05-01)
  SP-9.5 TL-C 30% RAP 58-22:  $103.00 → $106.00  (+$3.00)
  SP-12.5 TL-C 30% RAP 58-22: $97.00  → $100.00  (+$3.00)
  [NEW] SP-19 TL-C:           -       → $94.00
  [NOT IN NEW SHEET] SP-9.5 TL-C 20% RAP 76-22 POLY — keep, flag only
```

**Do not write anything until Mitch approves.** Vendor sheets have typos and surprise dates.

### Step 4 — Write to the master (after approval)
1. **B2** = effective date, **D2** = source description (vendor + date, and filename).
2. **Existing rows:** `update_values` on `D{row}` (and `F{row}` if notes change). Then make sure
   `E{row}` holds `=D{row}*1.07` with `update_formulas`.
3. **New rows:** Keep each plant's rows together, and keep the vendor's rows contiguous. Insert the
   new row directly after that plant's last row with `insert_dimension`, not at the bottom of the tab.
   Only append at the end if it's a brand-new plant. Then write A–D and F, and the E formula, using
   the row's actual number. Inserting rows shifts every row below it, so re-read the tab before
   computing row numbers for the next write.
4. **"Call for quote":** leave D blank and E blank (empty string). Put "Call for quote" in F.
   When a real price arrives later, fill D and add the E formula.
5. Never write a static number into column E. Never write to column G.
6. Read back the changed rows with `get_values` and confirm E shows the taxed value.

### Step 5 — Log the file
For every processed file, `append_values` to `Processed Log!A1`:
`[today, tab, file name, Drive file ID (or "chat upload"), vendor effective date, "N updated / M added", notes]`

The Drive connector usually can't move files it didn't create, so the log replaces the old
`_processed/YYYY-MM-DD/` archive folder. Leave the PDF where it is. Mitch can file it by hand if he
wants.

### Step 6 — Report
Tell Mitch: rows updated and added per vendor, rows that were in the master but missing from the new
sheet (flag them, don't delete), and the master link above.

### Step 7 — Remind him about the other two price lists
Vendor pricing lives in **three places that don't sync with each other**:
1. This master Google Sheet. This skill handles it.
2. **ASPHALT PRICING** Google Sheet that feeds the paving scheduler:
   `1UjprjHLmtA7iGFZ5BvSC0ka7b_is0OXD1vuBCaMDVVI` (capital letter O, not zero). Ask whether to apply the
   same changes there. It can be edited with the Sheets connector, but read its layout first.
3. **PARAMOUNT PRICING (version) .xlsm, PLANT PRICING tab**, on the PARAMOUNT DRIVE TEST shared drive.
   The filename changes often. Connectors can't edit an `.xlsm` file. List exactly which rows Mitch
   needs to change there, or tell him to update it from the office. In that tab, new rows for a vendor
   go inside that vendor's existing block, not at the bottom.

---

## Special Cases

- **Older sheet than the master:** If an uploaded sheet's effective date is earlier than B2 on that
  tab (e.g. AJAX has 2026-04-02), don't overwrite. Flag it and let Mitch choose.
- **PREFERRED mixed dates:** B2 says "See per-row notes" because rows come from different vendor
  sheets. Put each row's effective date in column F ("Vendor sheet effective YYYY-MM-DD"). Only update
  B2 if the new sheet covers every Preferred plant.
- **PREFERRED DERIVED rows:** Rows marked `DERIVED: ... NOT vendor-confirmed` in F get replaced by
  real prices, and the DERIVED note is removed, unless Mitch says to keep the estimate.
- **RANGER:** One PDF covers 4 plants (Fort Pierce, Miami, West Palm Beach, Winter Garden). All go on
  the RANGER tab. Ranger lists the credit-account price; credit card adds 3%. Store the credit-account
  price.
- **CWR:** Separate PDFs for Okeechobee and Palm City. Both go on the CWR tab, grouped by plant.
- **OHLA:** 4 plants: Miami Plant, WPB Plant, Vero Plant, Ft. Myers Plant.

---

## Summary Tab

Formula-driven. Don't write values there. For each vendor:
- Effective Date: `=IF(<TAB>!B2="","",<TAB>!B2)`
- Plants Listed: `=IF(COUNTA(<TAB>!A6:A200)=0,0,SUMPRODUCT(((<TAB>!A6:A200<>"")/COUNTIF(<TAB>!A6:A200,<TAB>!A6:A200&""))))`
- Mix Types: same pattern on column C
- Last Populated: `=COUNTA(<TAB>!D6:D200)&" rows"`

The Summary block has rows for AJAX, CWR, HALLEY, PREFERRED, RANGER and OHLA. If you add a vendor tab,
add a Summary row with the same formulas. If a tab grows past row 200, widen the ranges.

---

## Business Rules (cheat sheet)

- Column D is always pre-tax. Column E is always `=D{row}*1.07`.
- Show the diff and get approval before every write.
- Asphalt mixes only.
- Match on Plant + Mix Type. The vendor's label text wins.
- Never touch column G.
- Keep each vendor's and each plant's rows together.
- Log every processed file in Processed Log.
- The Google Sheet is the only master. Never edit the old `.xlsx`.

## Known Plants (sanity check for parses)

- **AJAX (8):** Plant 1 North Venice, Plant 2 Punta Gorda, Plant 3 Palmetto, Plant 4 Ft. Myers,
  Plant 5 Odessa, Plant 6 Tampa, Plant 7 Largo, Plant 8 Lake Wales
- **CWR (2):** Okeechobee, Palm City
- **HALLEY (1):** Miami (13901 NW 118th Ave)
- **OHLA (4):** Miami Plant, WPB Plant, Vero Plant, Ft. Myers Plant
- **PREFERRED (9):** Tampa, Fort Myers, Pinellas, Laurel, Naples, Winter Haven, Debary, Kissimmee,
  Melbourne
- **RANGER (4):** Fort Pierce, Miami, West Palm Beach, Winter Garden

A plant not on this list isn't an error, but confirm it with Mitch before adding it.
