/**
 * Fantasy Top 6 Tracker — live "top 6 in points" board for ESPN league 1450714.
 * Every team also gets a win each week for finishing in the top 6 in points.
 * ESPN shows the head-to-head score live but not where you sit in that top 6.
 *
 * The league is private, so ESPN needs Mitch's login cookies. They live ONLY in
 * Script Properties (ESPN_S2, ESPN_SWID), typed in by Mitch in the editor.
 * Never put them in this file, and never return them to the page.
 * Read-only: this script only GETs from ESPN.
 */

var LEAGUE_ID = 1450714;
var SEASON = 2026;
var TOP_N = 6;
var API = 'https://lm-api-reads.fantasy.espn.com/apis/v3/games/ffl/seasons/' + SEASON;
var BENCH_SLOTS = { 20: true, 21: true }; // bench, IR
// Manual record corrections the league agreed on (ESPN still shows the old record).
// 12/03 Mitch: Nick (Dad Bod, team 6) +1 W -1 L; Chino (Touch My Penix Jr, team 9) -1 W +1 L.
var RECORD_ADJ = { 6: { w: 1, l: -1 }, 9: { w: -1, l: 1 } };

function doGet() {
  return HtmlService.createHtmlOutputFromFile('Index')
    .setTitle('Top 6 Tracker')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1');
}

/** Run this once from the editor after adding the two Script Properties. */
function testEspn() {
  var b = buildBoard_();
  Logger.log('Week ' + b.week + ': ' + b.teams.length + ' teams. Leader: ' +
    b.teams[0].name + ' ' + b.teams[0].live);
  if (b.bracket) Logger.log('Bracket champ: ' + b.bracket.champion);
}

/** Called by the page. Cached ~45 s so 12 guys refreshing don't hammer ESPN. */
function getBoard() {
  var cache = CacheService.getScriptCache();
  var hit = cache.get('board6');
  if (hit) {
    // CacheService sometimes keeps entries past their TTL, so check the age ourselves.
    var c = JSON.parse(hit);
    if (c && c.updated && Date.now() - c.updated < 45000) return c;
  }
  var out;
  try {
    out = buildBoard_();
  } catch (e) {
    var msg = String(e && e.message || e);
    if (msg.indexOf('SETUP') === 0) return { error: 'setup' };
    if (msg.indexOf('AUTH') === 0) return { error: 'auth' };
    return { error: 'espn' };
  }
  try { cache.put('board6', JSON.stringify(out), 45); } catch (e) {}
  return out;
}

function espnGet_(url) {
  var p = PropertiesService.getScriptProperties();
  var s2 = p.getProperty('ESPN_S2'), swid = p.getProperty('ESPN_SWID');
  // League is public since 12/03, so no cookies needed. Cookies are only an optional fallback.
  var opts = { muteHttpExceptions: true };
  if (s2 && swid) opts.headers = { Cookie: 'espn_s2=' + s2 + '; SWID=' + swid };
  var r = UrlFetchApp.fetch(url, opts);
  var code = r.getResponseCode();
  if (code === 401 || code === 403) throw new Error(s2 ? 'AUTH' : 'SETUP');
  if (code !== 200) throw new Error('ESPN ' + code);
  return JSON.parse(r.getContentText());
}

function proSchedule_() {
  var cache = CacheService.getScriptCache();
  var hit = cache.get('pro');
  if (hit) return JSON.parse(hit);
  var d = espnGet_(API + '?view=proTeamSchedules_wl');
  var games = {}; // "proTeamId|week" -> {date, official}
  (d.settings.proTeams || []).forEach(function (t) {
    var g = t.proGamesByScoringPeriod || {};
    Object.keys(g).forEach(function (wk) {
      var x = g[wk][0];
      games[t.id + '|' + wk] = { date: x.date, official: !!x.statsOfficial };
    });
  });
  try { cache.put('pro', JSON.stringify(games), 600); } catch (e) {}
  return games;
}

function buildBoard_() {
  var base = API + '/segments/0/leagues/' + LEAGUE_ID;
  var status = espnGet_(base + '?view=mStatus&view=mSettings');
  var week = status.status.currentMatchupPeriod;
  var regWeeks = status.settings.scheduleSettings.matchupPeriodCount;

  var d = espnGet_(base + '?view=mTeam&view=mMatchupScore&view=mScoreboard&scoringPeriodId=' + week);
  var pro = proSchedule_();
  var now = Date.now();
  var playoffTeams = status.settings.scheduleSettings.playoffTeamCount || 6;
  return assembleBoard_(d, pro, week, regWeeks, playoffTeams, now, Math.random);
}

/** Everything after the ESPN calls. Split out so it can be tested with sample data. */
function assembleBoard_(d, pro, week, regWeeks, playoffTeams, now, rand) {
  var members = {};
  (d.members || []).forEach(function (m) { members[m.id] = m; });

  var teams = {};
  d.teams.forEach(function (t) {
    var owner = members[(t.owners || [])[0]] || {};
    var rec = t.record.overall;
    var adj = RECORD_ADJ[t.id] || { w: 0, l: 0 };
    teams[t.id] = {
      id: t.id,
      name: String(t.name || ((t.location || '') + ' ' + (t.nickname || ''))).trim() || ('Team ' + t.id),
      owner: String(owner.firstName || owner.displayName || '').trim(),
      w: rec.wins + adj.w, l: rec.losses + adj.l, adjusted: !!RECORD_ADJ[t.id],
      pf: Math.round(rec.pointsFor * 100) / 100,
      seed: t.playoffSeed,
      live: 0, proj: 0, opp: null, oppLive: 0, oppProj: 0,
      left: 0, playing: 0, done: 0,
      top6: 0, weeks: []
    };
  });

  // Past weeks: who finished top 6 in points.
  var byWeek = {};
  d.schedule.forEach(function (m) {
    var wk = m.matchupPeriodId;
    if (wk > regWeeks) return;
    [m.home, m.away].forEach(function (side) {
      if (!side) return;
      (byWeek[wk] = byWeek[wk] || []).push({ id: side.teamId, pts: side.totalPoints });
    });
  });
  for (var wk = 1; wk < week && wk <= regWeeks; wk++) {
    var rows = (byWeek[wk] || []).slice().sort(function (a, b) { return b.pts - a.pts; });
    rows.forEach(function (r, i) {
      if (!teams[r.id]) return;
      var top = i < TOP_N;
      if (top) teams[r.id].top6++;
      teams[r.id].weeks.push({ wk: wk, pts: r.pts, rank: i + 1, top: top });
    });
  }

  // This week, live.
  d.schedule.filter(function (m) { return m.matchupPeriodId === week; }).forEach(function (m) {
    var sides = [m.home, m.away];
    sides.forEach(function (side, i) {
      if (!side || !teams[side.teamId]) return;
      var other = sides[1 - i];
      var t = teams[side.teamId];
      t.live = round2_(side.totalPointsLive != null ? side.totalPointsLive : side.totalPoints);
      t.proj = round2_(side.totalProjectedPointsLive != null ? side.totalProjectedPointsLive : side.totalProjectedPoints || 0);
      if (other) {
        t.opp = other.teamId;
        t.oppLive = round2_(other.totalPointsLive != null ? other.totalPointsLive : other.totalPoints);
        t.oppProj = round2_(other.totalProjectedPointsLive || other.totalProjectedPoints || 0);
      }
      var roster = side.rosterForCurrentScoringPeriod || side.rosterForMatchupPeriod;
      ((roster && roster.entries) || []).forEach(function (e) {
        if (BENCH_SLOTS[e.lineupSlotId]) return;
        var proTeam = e.playerPoolEntry && e.playerPoolEntry.player && e.playerPoolEntry.player.proTeamId;
        var g = pro[proTeam + '|' + week];
        if (!g || g.official) t.done++;
        else if (g.date > now) t.left++;
        else if (now - g.date < 4.5 * 3600 * 1000) t.playing++;
        else t.done++;
      });
    });
  });

  var list = Object.keys(teams).map(function (k) { return teams[k]; });
  list.forEach(function (t) {
    // A team named only punctuation (e.g. ".") shows as "<owner>'s team".
    if (!/[A-Za-z0-9]/.test(t.name) && t.owner) t.name = t.owner + "'s team";
  });
  list.forEach(function (t) { if (t.opp && teams[t.opp]) t.oppName = teams[t.opp].name; });
  // Standing with the corrections applied. League rule (changed 12/14): all 6 playoff
  // spots go by record, ties broken by total points for.
  var order = seedOrder_(list.map(function (t) { return t.id; }),
    function (id) { return teams[id].w; }, function (id) { return teams[id].pf; });
  order.forEach(function (id, i) { teams[id].rank = i + 1; });
  list.sort(function (a, b) { return b.live - a.live || b.proj - a.proj; });

  var odds = null, sims = 5000;
  if (week <= regWeeks && playoffTeams === 6) {
    var pairs = {};
    d.schedule.forEach(function (m) {
      if (m.matchupPeriodId < week || m.matchupPeriodId > regWeeks || !m.home || !m.away) return;
      (pairs[m.matchupPeriodId] = pairs[m.matchupPeriodId] || []).push([m.home.teamId, m.away.teamId]);
    });
    odds = simulateOdds_(list, pairs, week, regWeeks, sims, rand);
  }

  var bracket = playoffTeams === 6 ? buildBracket_(teams, d.schedule, week, regWeeks) : null;

  return {
    week: week,
    regWeeks: regWeeks,
    topN: TOP_N,
    medianWeek: week <= regWeeks,
    updated: now,
    teams: list,
    odds: odds,
    oddsSims: sims,
    bracket: bracket
  };
}

/**
 * Live playoff bracket. 6 teams, fixed: 3v6 and 4v5 in round 1 (1 and 2 on bye),
 * 1 plays the 4/5 winner and 2 plays the 3/6 winner, then the final.
 *
 * Regular season: seeds are where everyone would finish if this week ends the way
 * ESPN projects it right now (projected H2H win + projected top-6 win + projected points).
 * Playoffs: seeds are the final regular-season standings.
 *
 * Each game is scored by what we know: finished week = real points; this week = ESPN's
 * live projection; a week not started = each team's regular-season average.
 */
function buildBracket_(teams, schedule, week, regWeeks) {
  var ids = Object.keys(teams).map(Number);
  var inSeason = week <= regWeeks;
  var w = {}, l = {}, pf = {};
  ids.forEach(function (id) { w[id] = teams[id].w; l[id] = teams[id].l; pf[id] = teams[id].pf; });

  if (inSeason) {
    var byProj = ids.slice().sort(function (a, b) { return teams[b].proj - teams[a].proj; });
    byProj.forEach(function (id, i) { if (i < TOP_N) w[id]++; else l[id]++; });
    ids.forEach(function (id) {
      var t = teams[id];
      if (t.opp) { if (t.proj > t.oppProj) w[id]++; else if (t.proj < t.oppProj) l[id]++; }
      pf[id] = round2_(pf[id] + t.proj);
    });
  }

  var seeds = seedOrder_(ids, function (id) { return w[id]; }, function (id) { return pf[id]; }).slice(0, 6);
  var seedOf = {};
  seeds.forEach(function (id, i) { seedOf[id] = i + 1; });

  // Points by team for each matchup period.
  var pts = {};
  schedule.forEach(function (m) {
    [m.home, m.away].forEach(function (s) {
      if (!s) return;
      (pts[m.matchupPeriodId] = pts[m.matchupPeriodId] || {})[s.teamId] = s.totalPoints;
    });
  });
  function avg(id) {
    var wk = teams[id].weeks;
    if (wk.length) return round2_(wk.reduce(function (a, x) { return a + x.pts; }, 0) / wk.length);
    return round2_(teams[id].pf / Math.max(1, regWeeks));
  }

  function side(id, period) {
    var t = teams[id], s = { id: id, seed: seedOf[id], name: t.name };
    if (period < week) { s.score = round2_((pts[period] || {})[id] || 0); }
    else if (period === week) { s.live = t.live; s.score = t.proj; s.left = t.left; s.playing = t.playing; }
    else { s.score = avg(id); }
    return s;
  }
  function game(a, b, period) {
    var status = period < week ? 'final' : period === week ? 'live' : 'future';
    var A = side(a, period), B = side(b, period);
    // Tie goes to the higher seed.
    var winner = A.score > B.score || (A.score === B.score && A.seed < B.seed) ? a : b;
    return { period: period, status: status, a: A, b: B, winner: winner };
  }

  var p1 = regWeeks + 1, p2 = regWeeks + 2, p3 = regWeeks + 3;
  var g36 = game(seeds[2], seeds[5], p1);
  var g45 = game(seeds[3], seeds[4], p1);
  var s1 = game(seeds[0], g45.winner, p2);
  var s2 = game(seeds[1], g36.winner, p2);
  var fin = game(s1.winner, s2.winner, p3);

  return {
    projectedSeeds: inSeason,
    seeds: seeds.map(function (id, i) {
      return { seed: i + 1, id: id, name: teams[id].name, w: w[id], l: l[id], pf: pf[id] };
    }),
    rounds: [
      { name: 'Round 1', period: p1, byes: [seeds[0], seeds[1]], games: [g36, g45] },
      { name: 'Semifinals', period: p2, games: [s1, s2] },
      { name: 'Championship', period: p3, games: [fin] }
    ],
    champion: fin.winner,
    championFinal: fin.status === 'final'
  };
}

/**
 * Monte Carlo of the rest of the season. Each team's weekly score ~ Normal(its
 * season average, its own week-to-week spread). This week: ESPN's live projection,
 * with the spread shrunk by how much of the lineup has already played.
 * Each regular week = H2H win + a win for top 6 in points. Seeds: wins, then points.
 * 6-team fixed bracket: 3v6, 4v5; 1 plays the 4/5 winner, 2 plays the 3/6 winner; final.
 */
function simulateOdds_(teams, pairs, week, regWeeks, sims, rand) {
  var ids = teams.map(function (t) { return t.id; });
  var info = {};
  teams.forEach(function (t) {
    var pts = t.weeks.map(function (w) { return w.pts; });
    var n = pts.length;
    var mean = n ? pts.reduce(function (a, b) { return a + b; }, 0) / n : (t.proj || 110);
    var sd = 25;
    if (n >= 3) {
      var v = pts.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / (n - 1);
      sd = Math.max(12, Math.sqrt(v));
    }
    var total = t.left + t.playing + t.done;
    var frac = total ? (t.left + 0.5 * t.playing) / total : 1;
    info[t.id] = { mean: mean, sd: sd, cur: t.proj || mean, curSd: sd * Math.sqrt(frac), w: t.w, pf: t.pf };
  });
  function gauss() {
    var u = 0, v = 0;
    while (u === 0) u = rand();
    while (v === 0) v = rand();
    return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  }
  function score(id, wk) {
    var x = info[id];
    return wk === week ? x.cur + x.curSd * gauss() : x.mean + x.sd * gauss();
  }
  var out = {};
  ids.forEach(function (id) { out[id] = { po: 0, bye: 0, champ: 0 }; });

  for (var s = 0; s < sims; s++) {
    var w = {}, pf = {};
    ids.forEach(function (id) { w[id] = info[id].w; pf[id] = info[id].pf; });
    for (var wk = week; wk <= regWeeks; wk++) {
      var sc = {};
      ids.forEach(function (id) { sc[id] = score(id, wk); pf[id] += sc[id]; });
      (pairs[wk] || []).forEach(function (p) {
        if (sc[p[0]] > sc[p[1]]) w[p[0]]++; else w[p[1]]++;
      });
      ids.slice().sort(function (a, b) { return sc[b] - sc[a]; }).slice(0, TOP_N)
        .forEach(function (id) { w[id]++; });
    }
    var seeds = seedOrder_(ids, function (id) { return w[id]; }, function (id) { return pf[id]; }).slice(0, 6);
    seeds.forEach(function (id, i) { out[id].po++; if (i < 2) out[id].bye++; });
    var game = function (a, b) { return score(a, 0) >= score(b, 0) ? a : b; };
    var r36 = game(seeds[2], seeds[5]), r45 = game(seeds[3], seeds[4]);
    var f1 = game(seeds[0], r45), f2 = game(seeds[1], r36);
    out[game(f1, f2)].champ++;
  }
  ids.forEach(function (id) {
    out[id].po /= sims; out[id].bye /= sims; out[id].champ /= sims;
  });
  return out;
}

/** All seeds by record (wins), ties broken by total points for. */
function seedOrder_(ids, winsOf, ptsOf) {
  return ids.slice().sort(function (a, b) { return winsOf(b) - winsOf(a) || ptsOf(b) - ptsOf(a); });
}

if (typeof module !== 'undefined') module.exports = {
  simulateOdds_: simulateOdds_, seedOrder_: seedOrder_, buildBracket_: buildBracket_, assembleBoard_: assembleBoard_
};

function round2_(n) { return Math.round((Number(n) || 0) * 100) / 100; }
