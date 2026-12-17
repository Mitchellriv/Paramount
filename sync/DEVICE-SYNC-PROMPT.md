Paste everything below the line into Claude Code (or Claude Desktop / Cowork) on EACH computer: office PC, laptop, and MacBook. Run it once per machine.

---------------------------------------------------------------------

You're running a Claude sync audit for Mitch at Paramount Asphalt & Sealcoating. Goal: anything Claude-related that exists ONLY on this computer gets pushed up to the shared places (the Claude account and Google Drive), so every device (office PC, laptop, MacBook, phone) has the same skills, connectors and context.

THE OFFICE PC IS THE MASTER. Mitch's rule: the way Claude works on the office desktop is how it should work everywhere. Its skills, rules and notes win any conflict. On the laptop and MacBook, report differences but treat the office version as correct. On the office PC, package everything so the other devices can match it.

RULES
- Do not delete, move or overwrite anything. This audit only reads, plus writes new files into the CLAUDE SYNC folder.
- NEVER copy API keys, tokens, passwords or secrets into any report or zip. Redact them as [REDACTED].
- If a step can't run on this machine (missing tool, no permission), write "SKIPPED: <reason>" for that step and keep going.
- Work on your own. Ask me only at the end if something is truly ambiguous.

STEP 0. Identify this machine
Record: computer name (hostname), OS, which Claude app(s) are installed (Claude Code CLI, Claude Desktop, Cowork), and which Claude account email this machine is signed into (run /status in Claude Code, or check the Desktop app's settings). If that account is NOT mitch@paramountsealcoating.com, put this at the TOP of the report: "WARNING: DIFFERENT CLAUDE ACCOUNT. Skills and connectors from the main account will never appear here."

STEP 1. Find every skill on this machine
Search all of these and list each skill folder that contains a SKILL.md (give the name from its frontmatter, its path, and its last-modified date):
- ~/.claude/skills/
- ~/.claude/plugins/ (installed plugins and their skills)
- any project folders that have .claude/skills/ (search the home folder, depth 6, skipping node_modules and Library caches)
- the Cowork workspace folder, if there is one (usually the Google Drive folder "GOOGLE DRIVE PARAMOUNT COWORK", which has .claude/skills/ inside)
- on Windows also C:\google drive mirror\ and G:\ (Shared drives), if they exist

STEP 2. Compare with the Claude account
These 31 skills/plugins are ALREADY in Mitch's Claude account (as of 2026-12-17):
adobe-for-creativity, ajax-nto, ajax-price-email, ajax-weekly-orders, asphalt-fob-pricing, brainstorming, calendar-event-updater, cowork-plugin-management, dispatch-email, find-skills, fmb-permit, gilbert-assistant, google-drive, lead-followup-system, milling-notification, modify-updater, mss-fdot-estimate, operations, paramount-schedule-updater, paramount-scheduler, paramount-striping-takeoff, patching-scheduler, paving-billing-summary, paving-pl-tracker, pdf-viewer, preferred-nto, productivity, sales, striping-inventory-tracker, striping-takeoff-entry, weekly-invoicing

Sort every skill from Step 1 into one of these groups:
A) MISSING FROM ACCOUNT: the name isn't on the list above
B) LOCAL COPY IS NEWER: the name is on the list, but the local copy was modified after 2026-12-01 or looks different/longer. Say what's different, if you can tell.
C) SAME: already in the account and nothing new locally
On the OFFICE PC, for every account skill this machine also has a copy of, compare the local SKILL.md against what this session loads from the account. If the office copy differs, it goes in group B and gets zipped, because the office version replaces the account version.
Already handled from the phone (zipped as exact copies of the Drive versions, dated Dec 10, Dec 9 and Oct 8): phasing-map, parking-site-map, lab-results. If this machine's copy of any of those is different or newer than those dates, put it in group B.
Known missing from the account, older: junk-email-scan, daily-junk-email-scan, daily-schedule-sheet-updater and paramount-daily-schedule. Confirm whether this machine has them, and whether its copy is newer than what's in Google Drive.

For every skill in groups A and B, also check whether it depends on this computer. Search its files for C:\, G:\, /Users/, ~/, computer://, Excel COM, PowerShell, local .py/.ps1 scripts, or local file paths. Mark each one either "PORTABLE (works from phone as-is)" or "LOCAL-DEPENDENT: <what it depends on>".

STEP 3. Package skills that need uploading
For every skill in groups A and B, zip its whole folder (SKILL.md plus any scripts/ and references/ folders) so the zip contains one top-level folder named after the skill. Name it <skill-name>__<hostname>.zip.

STEP 4. Connectors and MCP servers on this machine
List every MCP server configured here, with name and type only, and secrets redacted:
- run `claude mcp list` (Claude Code)
- ~/.claude.json and any .mcp.json files in project folders
- Claude Desktop config: on Mac ~/Library/Application Support/Claude/claude_desktop_config.json, on Windows %APPDATA%\Claude\claude_desktop_config.json
For each one, say whether it's (a) a claude.ai connector that already follows the account, or (b) LOCAL-ONLY: set up only on this machine, so it won't appear on other devices. For local-only ones, say whether a claude.ai connector exists for the same service (e.g. Google Drive, Gmail, Slack, QuickBooks, Asana).

STEP 5. Claude's memory / notes on this machine
List memory files that aren't already in Google Drive: CLAUDE.md files (~/.claude/CLAUDE.md and in project folders), ~/.claude/projects/*/memory/, and any .auto-memory folder outside the Google Drive Cowork folder. Copy any that are missing from Drive into the upload (see Step 6), in a subfolder named memory__<hostname>.

STEP 5B. OFFICE PC ONLY: export the office rules as a skill
Build a skill named paramount-reference that carries this machine's CURRENT working knowledge to every device. Its sources are the live CLAUDE.md files and memory files on this PC, not the old Drive backup folder "instruction-files-before-trim-2026-10-08".
- Copy rules, preferences, corrections and reference facts (people, vendors, plants, sheet/file IDs and paths, "always/never" rules, formats Mitch approved) as faithfully as possible. Don't invent, soften or "improve" any rule. Where two notes conflict, keep the newer one and mention the conflict in the report.
- Group it by topic: People & roles, Vendors & plants, Key files & IDs, Scheduling, Pricing, Email & dispatch, Formatting & approval rules, Other.
- Frontmatter description: "Paramount Asphalt & Sealcoating master reference: Mitch's standing rules, preferences, people, vendors, plants and key file IDs from the office PC. Use at the start of any Paramount task, and whenever a task depends on how Mitch wants things done."
- Leave out passwords, API keys and tokens.
- Zip it as paramount-reference__<hostname>.zip and include it in Step 6.

STEP 6. Upload everything to Google Drive
Target folder: Google Drive → GOOGLE DRIVE PARAMOUNT COWORK → CLAUDE SYNC
(folder ID 18wKZ_ZZbjyQWEQWqr4wkYfl4O8zLnrhA, https://drive.google.com/drive/folders/18wKZ_ZZbjyQWEQWqr4wkYfl4O8zLnrhA)
Create a subfolder named <hostname>-<YYYY-MM-DD> and put into it: the skill zips, the memory copies, and the report from Step 7.
How to upload, in order of preference:
1. If Google Drive for Desktop is installed, copy the files into the local path of that folder.
2. Otherwise, if this Claude session has the Google Drive connector, upload with create_file (parentId = the folder ID, PDFs/zips with disableConversionToGoogleType = true).
3. Otherwise, save everything to a folder named CLAUDE-SYNC-UPLOAD on the Desktop, and tell me to drag it into that Drive folder in a browser.

STEP 7. Write the report
Save SYNC-REPORT-<hostname>-<YYYY-MM-DD>.md with these sections: Machine (Step 0), Skills (groups A/B/C with PORTABLE or LOCAL-DEPENDENT), Connectors/MCP (Step 4), Memory files (Step 5), What was uploaded, and "WHAT MITCH NEEDS TO DO", a short numbered checklist, for example:
- upload these zips at claude.ai → Customize → Skills: ...
- add these connectors at claude.ai → Customize → Connectors: ...
- sign this machine into mitch@paramountsealcoating.com (if Step 0 found a different account)
End your reply to me with that same checklist.

STEP 8. Check that this machine RECEIVES from the account
In this session, check whether you can see the account skills from Step 2's list. You can test a few: paramount-scheduler, dispatch-email, asphalt-fob-pricing. Also check whether the claude.ai connectors (Gmail, Google Calendar, Google Drive, QuickBooks) are available here. Report which are missing. If account skills aren't showing up here, say so plainly in the checklist. This app or install may not load account skills, and in that case the fix is the Claude Desktop app signed into the same account, not copying files by hand.
