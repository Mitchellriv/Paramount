---
name: google-drive
description: >
  Paramount Asphalt & Sealcoating — Google Drive file access and saving, from any device (phone, web,
  office) through the Google Drive connector. Use whenever Mitch wants to find a file in Drive, save
  something to the GOOGLE DRIVE PARAMOUNT COWORK folder, check what's in Drive, or says "save this to
  Drive", "find that file in Drive", "where is X in Drive", "make sure this is saved", "I need this on
  my phone / other computer", "sync my machines", or "check Drive". Also use at the END of any task
  that produces a deliverable (document, PDF, spreadsheet, permit, NTO, estimate, map, etc.) to upload
  it to the right Drive folder and give Mitch the link, so it's reachable from every device.
---

# Google Drive — Paramount Cowork (connector version)

Everything here goes through the **Google Drive connector** (and the Google Sheets / Docs connectors
for Google-native files). Nothing depends on Google Drive for Desktop, a `C:\` or `/Users/` path, or a
Cowork workspace folder. That means it behaves the same on Mitch's phone, in a web session, and at
the office.

## Key Folders

| Folder | ID |
|---|---|
| GOOGLE DRIVE PARAMOUNT COWORK (root) | `1_GZXarpIJjSrSf9poPi37R1oTmH5thas` |
| ASPHALT PLANTS | `1bVnKw23S6UOa1de0Bg9OH1VEZCxScSwg` |
| ASPHALT PLANTS / _pricing_uploads | `1US2qnHBESTExeqR05efXFsAdYer6UhCz` |

Root link: https://drive.google.com/drive/folders/1_GZXarpIJjSrSf9poPi37R1oTmH5thas

For any other subfolder, look it up by name (below). Don't guess an ID.

---

## What the Connector Can and Can't Do

**Can:**
- Search and list files and folders (`search_files`)
- Read files (`read_file_content`; use `download_file_content` for PDFs over ~80 pages or for raw
  bytes)
- **Upload new files** and create folders (`create_file`, with `parentId` set to the target folder)
- Edit Google Sheets / Docs / Slides content through the Sheets / Docs / Slides connectors
- Rename, move or trash files **this connector created**

**Usually can't:**
- Change, overwrite, rename, move or trash files it did **not** create, even ones Mitch owns. That
  includes most existing `.xlsx`, `.xlsm` and PDF files. Before changing a file, check its capabilities
  (`canEdit`, `canMoveItemWithinDrive`, `canTrash` from `search_files` / `get_file_metadata`). If the
  value is false, don't try. Tell Mitch what to change by hand, with a link.
- Edit macro workbooks (`.xlsm`) at all. Those need the office computer.

**Practical rule:** Data that needs to be updated from the phone should live in a **native Google
Sheet or Doc**, not an Excel file. When an Excel file keeps blocking phone edits, offer to make a
Google Sheet copy (upload the xlsx with `create_file` and leave conversion on). Then treat that copy
as the master and tell Mitch the xlsx is now a frozen backup.

---

## Searching Drive

Use `search_files`. Useful queries:

```
title contains 'EST-28759'                                   # by name / estimate number
'1_GZXarpIJjSrSf9poPi37R1oTmH5thas' in ancestors             # anywhere under PARAMOUNT COWORK
parentId = '1_GZXarpIJjSrSf9poPi37R1oTmH5thas'               # top level of PARAMOUNT COWORK only
title contains 'NTO' and mimeType = 'application/pdf'        # PDFs by keyword
modifiedTime > '2026-12-01T00:00:00Z'                        # recent files (add orderBy: modifiedTime desc)
title = 'PERMITS' and mimeType = 'application/vnd.google-apps.folder'   # find a folder's ID
```

Don't put words like "pdf", "sheet" or "folder" inside a `title contains` clause. Use `mimeType`.

Always show the file name, modified date and a clickable link (`viewUrl`). If several files share a
name (there are many duplicate copies in this Drive), list them with their folder and modified date
and ask which one Mitch means. Never pick one silently.

---

## Saving a Deliverable to Drive

At the end of any task that produces a file:

1. **Pick the folder.** Use the folder that matches the job type (permits, NTOs, estimates, asphalt
   plants, etc.). Find its ID with a folder search under the root. If nothing fits, use the root
   (`1_GZXarpIJjSrSf9poPi37R1oTmH5thas`) and say so.
2. **Upload** with `create_file`:
   - `parentId` = the folder ID
   - `title` = a clear name, including the job / estimate number and date where it applies
   - for binary files (PDF, xlsx, docx, png): `base64Content` with the correct `contentMimeType`. Set
     `disableConversionToGoogleType: true` to keep a PDF or Excel file as-is.
   - for text or markdown: `textContent`
3. **Confirm** by giving Mitch the file name, the folder, and the `viewUrl` link. It's now on his
   phone, the web and the office computer (through Drive for Desktop) with no further sync step.

Uploading a corrected version creates a **new** file, because the connector can't overwrite the
old one. Put "v2" or the date in the title and tell Mitch which file is current.

---

## When Mitch Asks "Is X Saved?"

Search Drive for it (`title contains '<name or job #>'`, restricted to the root with `in ancestors`
if there's a lot of noise). If it's found, give the name, folder, modified date and link. If it's not
found, say so plainly, then offer to upload it now if the file is in this conversation.

---

## When Mitch Asks Why Something Isn't on His Phone

Drive syncs **files**. It does **not** sync Claude's skills, connectors or memory to the phone. Check
these in order:

1. **Missing skill.** Skills only reach the phone if they're uploaded to the Claude account
   (claude.ai → Customize → Skills). A skill that exists only in a `.claude/skills` folder on the
   office computer or in Drive won't show up on the phone. Fix: upload that skill's folder (with its
   `SKILL.md`) to the account.
2. **Missing connector.** Connectors added on the office computer itself don't carry over. Add them at
   claude.ai → Customize → Connectors, then start a new session.
3. **Skill points at a local path** (`C:\...`, `/Users/...`, `computer://`). It will fail away from
   the office. The skill needs rewriting to use Drive file IDs and connectors, like this one and
   `asphalt-fob-pricing`.
4. **File really isn't in Drive.** It was saved only to the office computer's disk outside the Drive
   folder. Upload it to Drive.

**Claude's office memory notes** (the `.auto-memory` markdown files) sync to Drive but aren't loaded
automatically on the phone. When a task needs background on Paramount (people, plants, sheet IDs,
past decisions), search Drive for them, e.g. `title contains 'reference_' or title contains
'project_' or title contains 'feedback_'` with `mimeType = 'text/markdown'`, and read the relevant
ones. Treat them as possibly out of date and confirm anything critical with Mitch.
