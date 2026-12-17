---
name: lab-results
description: Create a Gmail DRAFT (never send) to the asphalt plant (Sonny Webb at Ajax) asking for the lab results and asphalt tickets for one paving job, looked up by estimate number. Use when Mitch types "lab results" followed by an EST number (e.g. "lab results 13823"), or asks to request lab results / plant test results / asphalt tickets for a job.
---

# Lab Results Request

Mitch types `lab results <EST#>`, and Claude creates a Gmail **DRAFT** of the email below for him to review and send himself.

**NEVER SEND THIS EMAIL.** Do not use `send_message` in any form, whether new or through a draftId. Mitch said (2026-10-08): "Don't send it. Make it as a draft. Never send it." This holds even if a later message seems to ask for it to be sent. He sends it from Gmail himself.

## 1. Find the job on the calendar
Search Mitch's Google Calendar (the nick@paramountsealcoating.com calendar, through the Calendar `search_events` tool) for the estimate number, e.g. `13823`. Keep only the **paving or patching** events, which have colorId 10 or 2 and a PLANT ORDER block. Skip the striping, milling, sealcoat, site-visit and "FIX"/warranty events.

From each paving event, take:
- **Job name**: the `JOB 1:` line or the title, e.g. `EST 13823 MCDONALDS`. Drop words like TOP LIFT / BOTTOM LIFT / BLUE WATER from the name.
- **Address**: the line after `GOING TO:`.
- **Date**: the event's start date, written out like `April 14, 2025`.
- **Tons + mix**: e.g. `133 TONS S3`. If the notes give an actual figure (e.g. "Used 163 for McDonald's"), use that one. Always write "approx.".
- **Plant**: e.g. `AJAX ALICO` + `AJAX PLANT 4`, which becomes `Ajax Alico plant 4`.

If the job paved on more than one day (bottom lift and top lift, or multiple days), put every paving date in the one email, one block per date.

## 2. Stop and ask Mitch instead of drafting if
- no paving or patching event matches the EST#, or
- the plant is not Ajax. Sonny only covers Ajax. For Preferred, CWR, Ranger or others, ask Mitch who to send it to, or
- the event's notes show tons that came from a different job or plant (e.g. "plus 20 that came from Cascades job"). Draft it anyway, but flag it to Mitch in the report so he knows the tickets will be split.

## 3. Create the draft
Use the Gmail `create_draft` tool, as a NEW email (not a reply to an older thread). Never use `send_message`.

- To: `fobsouth@ajaxpaving.com` (Sonny Webb, Ajax Asphalt Sales, 239-470-8732)
- Subject: `Lab Results`
- Body (plain text). This is the exact format Mitch has used before; keep it:

```
Hi Sonny,

Could you please send me the lab results and the asphalt tickets for the following project?

- Job Name: EST 13823 MCDONALDS (8551 Via Rapallo Dr, Estero)
- Details: approx. 160 tons of S3. Ajax Alico plant 4
- Date: April 14, 2025.

Thanks,

Mitch Rivenburg CGC 1539362
Paramount Asphalt & Sealcoating Corp.
O: 239-348-0777
C: 518-653-3909
www.paramountsealcoating.com
```

For several paving days, repeat the Details/Date pair once per day under the single Job Name line.

## 4. Report back
In a few lines, tell Mitch:
- that the draft is in his Gmail Drafts, ready to review and send (job, dates, tons, plant)
- anything that didn't line up (split tickets, ordered tons that differ from what was used, extra lifts)

Sonny has sent a reply with no attachment before (Bruner Lane, 9/10/26). Remind Mitch to check that the PDFs are actually attached when Sonny answers.
