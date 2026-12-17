/**
 * CalendarAddressLookup.gs — Paramount Paving Scheduler
 *
 * Repeat customers: the address on the Google Calendar (nick@) is the source
 * of truth, because Mitch corrects addresses there after scheduling. The
 * Master Estimates sheet only holds the address from the first schedule.
 *
 * Add this as a NEW script file in the Paving Scheduler Apps Script project
 * (no existing code is replaced). The UI calls:
 *   google.script.run.withSuccessHandler(cb).getCalendarAddress(jobName, pdfAddress)
 *
 * Returns null when there's no prior job, otherwise:
 *   { address, eventTitle, eventDate, updated, ambiguous, others: [{address, eventTitle, eventDate}] }
 */

var CAL_ADDR_CALENDAR_ID = 'nick@paramountsealcoating.com';
var CAL_ADDR_YEARS_BACK = 4;
var CAL_ADDR_YEARS_FWD = 1;

function getCalendarAddress(jobName, pdfAddress) {
  var name = calAddrNormName_(jobName);
  if (!name) return null;

  var cal = CalendarApp.getCalendarById(CAL_ADDR_CALENDAR_ID);
  if (!cal) throw new Error('Calendar not found: ' + CAL_ADDR_CALENDAR_ID);

  var now = new Date();
  var start = new Date(now.getFullYear() - CAL_ADDR_YEARS_BACK, 0, 1);
  var end = new Date(now.getFullYear() + CAL_ADDR_YEARS_FWD, 11, 31);
  var events = cal.getEvents(start, end, { search: jobName });

  var hits = events.map(function (ev) {
    return {
      title: ev.getTitle(),
      description: ev.getDescription(),
      location: ev.getLocation(),
      start: ev.getStartTime(),
      updated: ev.getLastUpdated()
    };
  });
  return pickCalendarAddress_(hits, jobName, pdfAddress);
}

/** Pure selection logic (no Apps Script services) — unit-testable. */
function pickCalendarAddress_(hits, jobName, pdfAddress) {
  var name = calAddrNormName_(jobName);
  if (!name) return null;

  var matches = [];
  hits.forEach(function (h) {
    // Only scheduler-made job events: "EST 12345 <job name> ..."
    var m = /^\s*EST\s*#?\s*\d+\s+(.*)$/i.exec(h.title || '');
    if (!m) return;
    var titleName = calAddrNormName_(m[1]);
    if (titleName !== name && titleName.indexOf(name) !== 0) return;
    var addr = calAddrFromDescription_(h.description) || String(h.location || '').trim();
    if (!addr) return;
    matches.push({ address: addr, eventTitle: h.title, start: h.start, updated: h.updated });
  });
  if (!matches.length) return null;

  // Most recently edited event wins: that's the address Mitch last touched.
  matches.sort(function (a, b) {
    return (b.updated - a.updated) || (b.start - a.start);
  });

  // Distinct addresses, newest-edited first.
  var seen = {}, distinct = [];
  matches.forEach(function (mt) {
    var key = calAddrNormAddr_(mt.address);
    if (seen[key]) return;
    seen[key] = true;
    distinct.push(mt);
  });

  // Same name at different sites (e.g. two Hampton Inns): prefer the one in
  // the PDF's city if that narrows it to one.
  var chosen = distinct[0];
  if (distinct.length > 1 && pdfAddress) {
    var city = calAddrCity_(pdfAddress);
    if (city) {
      var inCity = distinct.filter(function (d) {
        return calAddrNormAddr_(d.address).indexOf(city) !== -1;
      });
      if (inCity.length >= 1) chosen = inCity[0];
    }
  }

  var tz = (typeof Session !== 'undefined') ? Session.getScriptTimeZone() : 'America/New_York';
  var fmt = function (d) {
    return (typeof Utilities !== 'undefined')
      ? Utilities.formatDate(d, tz, 'M/d/yyyy')
      : (d.getMonth() + 1) + '/' + d.getDate() + '/' + d.getFullYear();
  };

  return {
    address: chosen.address,
    eventTitle: chosen.eventTitle,
    eventDate: fmt(chosen.start),
    updated: fmt(chosen.updated),
    ambiguous: distinct.length > 1,
    others: distinct.filter(function (d) { return d !== chosen; }).map(function (d) {
      return { address: d.address, eventTitle: d.eventTitle, eventDate: fmt(d.start) };
    })
  };
}

/** Pull "ADDRESS: ..." out of the scheduler's event description. */
function calAddrFromDescription_(desc) {
  if (!desc) return '';
  var text = String(desc)
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<[^>]+>/g, '')
    .replace(/&nbsp;/g, ' ')
    .replace(/&amp;/g, '&');
  var m = /^\s*ADDRESS\s*:\s*(.+?)\s*$/im.exec(text);
  return m ? m[1].trim() : '';
}

/** Strip day/phase suffixes so "Hampton Inn PAVING DAY 1 OF 2" == "Hampton Inn". */
function calAddrNormName_(s) {
  return String(s || '')
    .replace(/\b(PAVING|MILLING|PATCHING|STRIPING|SEALCOAT(ING)?)?\s*DAY\s+\d+\s+OF\s+\d+\b/ig, ' ')
    .replace(/^\s*EST\s*#?\s*\d+\s+/i, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}

function calAddrNormAddr_(s) {
  return String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
}

/** "123 Main St, Fort Myers, FL 33901" -> "fort myers" */
function calAddrCity_(addr) {
  var parts = String(addr || '').split(',').map(function (p) { return p.trim(); }).filter(String);
  if (parts.length < 2) return '';
  var city = parts.length >= 3 ? parts[parts.length - 2] : parts[1].replace(/\b[A-Z]{2}\b.*$/, '');
  return calAddrNormAddr_(city);
}

/** Run from the Apps Script editor: logs what the lookup finds for a job. */
function test_getCalendarAddress() {
  Logger.log(JSON.stringify(getCalendarAddress('Hampton Inn', ''), null, 2));
}
