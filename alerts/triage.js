/* Alert triage engine.
 *
 * The problem: a fleet alerting system sends everything with the same weight,
 * so by the second month the fleet manager checks it after something happens
 * instead of before. That is not a notification-settings problem. It is a
 * ranking problem.
 *
 * This ranks. Four factors, stated, with the arithmetic shown for every alert
 * and a named reason for every suppression. Nothing is hidden silently —
 * a triage system people cannot audit is one they stop trusting, which puts
 * them back where they started.
 *
 * Runs unchanged in the browser and in node.
 */
(function (root) {
  "use strict";

  // ---------------------------------------------------------------- taxonomy
  // time_to_consequence: how long before this costs something
  // consequence: what it costs if ignored
  // actionable: can a named person do something about it right now
  // false_positive_rate: observed, per alert family — the trust penalty
  //
  // These weights are the editable policy. They are not physics, and a fleet
  // that disagrees should change them rather than work around the ranking.
  const FAMILIES = {
    dtc_critical:      { label: "Critical engine fault",    time: 4, consequence: 4, actionable: 2, fp: 0.05, window: 60 },
    dtc_predictive:    { label: "Fault with failure window", time: 2, consequence: 3, actionable: 1, fp: 0.18, window: 10080 },
    dvir_defect:       { label: "DVIR defect reported",      time: 3, consequence: 4, actionable: 2, fp: 0.04, window: 240 },
    out_of_service:    { label: "Out-of-service condition",  time: 4, consequence: 4, actionable: 2, fp: 0.02, window: 60 },
    hos_violation:     { label: "Hours-of-service breach",   time: 4, consequence: 3, actionable: 2, fp: 0.03, window: 30 },
    temp_excursion:    { label: "Cold chain excursion",      time: 4, consequence: 4, actionable: 2, fp: 0.08, window: 30 },
    camera_distraction:{ label: "Distraction event",         time: 1, consequence: 2, actionable: 1, fp: 0.35, window: 2880 },
    camera_drowsiness: { label: "Drowsiness event",          time: 3, consequence: 4, actionable: 2, fp: 0.30, window: 120 },
    harsh_event:       { label: "Harsh braking / cornering",  time: 1, consequence: 1, actionable: 0, fp: 0.45, window: 10080 },
    device_offline:    { label: "Device offline",            time: 2, consequence: 2, actionable: 1, fp: 0.22, window: 1440 },
    pm_due:            { label: "PM interval due",           time: 1, consequence: 2, actionable: 1, fp: 0.02, window: 20160 },
    geofence:          { label: "Geofence entry / exit",      time: 1, consequence: 1, actionable: 0, fp: 0.10, window: 1440 },
    idling:            { label: "Excess idling",             time: 1, consequence: 1, actionable: 0, fp: 0.15, window: 10080 },
    battery_low:       { label: "Battery voltage low",       time: 2, consequence: 3, actionable: 1, fp: 0.12, window: 2880 }
  };

  // Alert families about a driver's own conduct. These are routed to coaching
  // review, never to a discipline queue, and the UI says so. A triage tool that
  // sorted drivers by badness would make the camera rollout harder, which is
  // the opposite of useful. See memory/no-go-list.md, the driver rule.
  const DRIVER_EVENT = new Set(["camera_distraction", "camera_drowsiness", "harsh_event"]);

  const DEFAULTS = {
    now: null,                 // Date; defaults to real now
    shiftStartHour: 6,
    shiftEndHour: 18,
    dedupeWindowMinutes: 180,
    trustFloor: 0.33,          // above this false-positive rate, never interrupt
    nowThreshold: 8,
    todayThreshold: 5
  };

  function family(a) {
    return FAMILIES[a.family] ||
      { label: a.family || "Unknown", time: 1, consequence: 1, actionable: 0, fp: 0.5, window: 1440 };
  }

  function humanAge(mins) {
    if (mins === null || mins === undefined) return "no timestamp";
    if (mins < 60) return Math.round(mins) + " min";
    if (mins < 1440) return (mins / 60).toFixed(1).replace(/\.0$/, "") + " h";
    return (mins / 1440).toFixed(1).replace(/\.0$/, "") + " d";
  }

  function minutesAgo(a, now) {
    const t = new Date(a.at).getTime();
    if (isNaN(t)) return null;
    return Math.max(0, (now.getTime() - t) / 60000);
  }

  function inShift(now, opt) {
    const h = now.getHours();
    return h >= opt.shiftStartHour && h < opt.shiftEndHour;
  }

  // ------------------------------------------------------------------ dedupe
  // Same vehicle, same family, inside the window = one entry with a count.
  // Repetition nudges urgency up by one, because a fault that keeps firing is
  // a fault that is getting worse — but it does not multiply the noise.
  function collapse(alerts, now, opt) {
    const groups = new Map();
    const order = [];
    alerts.forEach(function (a) {
      const key = (a.vehicle || "?") + "|" + a.family;
      const mins = minutesAgo(a, now);
      const g = groups.get(key);
      if (g && mins !== null && g.newestMinutes !== null &&
          Math.abs(mins - g.newestMinutes) <= opt.dedupeWindowMinutes) {
        g.count += 1;
        if (mins < g.newestMinutes) { g.newestMinutes = mins; g.at = a.at; }
        return;
      }
      if (g) { g.count += 1; return; }
      const rec = Object.assign({}, a, { count: 1, newestMinutes: mins });
      groups.set(key, rec);
      order.push(rec);
    });
    return order;
  }

  // ------------------------------------------------------------------ scoring
  function score(a, now, opt) {
    const f = family(a);
    const repeat = a.count > 1 ? 1 : 0;
    const time = Math.min(4, f.time + repeat);
    const consequence = f.consequence;
    const actionable = f.actionable;
    const trustPenalty = f.fp >= opt.trustFloor ? 3 : f.fp >= 0.2 ? 1 : 0;

    const total = time + consequence + actionable - trustPenalty;

    const parts = [
      { name: "time to consequence", value: time, max: 4,
        why: repeat ? "repeat firing on the same unit raises it by one" : null },
      { name: "consequence if ignored", value: consequence, max: 4, why: null },
      { name: "actionable now", value: actionable, max: 2,
        why: actionable === 0 ? "nothing a person can do about this one right now" : null },
      { name: "trust penalty", value: -trustPenalty, max: 0,
        why: trustPenalty ? Math.round(f.fp * 100) + "% of these have been false positives" : null }
    ];

    return { family: f, time: time, consequence: consequence, actionable: actionable,
             trustPenalty: trustPenalty, total: total, parts: parts };
  }

  // ------------------------------------------------------------------ bucket
  function bucket(a, s, now, opt) {
    // An alert whose action window has passed cannot be an interruption — the
    // moment it was useful is gone. It is not escalated either. It is counted,
    // because a pile of these IS alert fatigue, stated as a number instead of
    // as a feeling.
    const age = a.newestMinutes;
    const w = s.family.window;
    if (age !== null && age !== undefined && w && age > w && s.actionable > 0 &&
        s.total >= opt.todayThreshold) {
      return { bucket: "missed",
               reason: "sat " + humanAge(age) + " — past its " + humanAge(w) +
                       " action window, so it is no longer an interruption" };
    }
    if (s.actionable === 0) {
      return { bucket: "suppressed",
               reason: "not actionable — belongs in a weekly report, not an alert" };
    }
    if (s.trustPenalty >= 3) {
      return { bucket: "today",
               reason: "low trust (" + Math.round(s.family.fp * 100) + "% false positives) — never interrupts, reviewed in batch" };
    }
    if (s.total >= opt.nowThreshold && s.time >= 3) {
      if (!inShift(now, opt) && s.consequence < 4) {
        return { bucket: "today",
                 reason: "would interrupt outside shift hours and the consequence is not safety-grade — held to shift start" };
      }
      return { bucket: "now", reason: "high consequence and the clock is already running" };
    }
    if (s.total >= opt.todayThreshold) {
      return { bucket: "today", reason: "worth doing today, not worth an interruption" };
    }
    return { bucket: "week", reason: "scheduled work — goes on the list, not in your pocket" };
  }

  function recommend(a, s) {
    if (DRIVER_EVENT.has(a.family)) {
      // A single low-trust flag is noise. Saying "pull the footage" on something
      // the engine just suppressed would contradict its own ranking.
      if (s.actionable === 0) {
        return "Goes in the weekly coaching summary, not in anyone's pocket. One flag " +
               "on its own is noise — " + Math.round(s.family.fp * 100) + "% of these " +
               "are false positives. Never a discipline step on its own.";
      }
      return "Pull the footage and review it. Most reviews clear the driver — " +
             "if this one does, send it to them. Coaching review, not a discipline step.";
    }
    switch (a.family) {
      case "dtc_critical":   return "Call the driver. Decide whether this unit finishes the run.";
      case "out_of_service": return "Unit does not move until this is cleared. Tell dispatch now.";
      case "temp_excursion": return "Confirm the reefer setpoint and the door log before the load is rejected.";
      case "hos_violation":  return "Dispatch reassigns the remaining stops. Log the cause.";
      case "dvir_defect":    return "Open the work order and check parts availability before scheduling.";
      case "dtc_predictive": return "Add to the Monday list and order the part against the list, not the failure.";
      case "device_offline":  return "Check whether the unit is parked or the device has dropped. One phone call.";
      case "pm_due":         return "Schedule into an existing bay slot.";
      case "battery_low":    return "Flag for the next yard check.";
      default:               return "Review in the weekly report.";
    }
  }

  function triage(alerts, options) {
    const opt = Object.assign({}, DEFAULTS, options || {});
    const now = opt.now ? new Date(opt.now) : new Date();
    const collapsed = collapse(alerts || [], now, opt);

    const rows = collapsed.map(function (a) {
      const s = score(a, now, opt);
      const b = bucket(a, s, now, opt);
      return {
        alert: a,
        label: s.family.label,
        count: a.count,
        minutesAgo: a.newestMinutes,
        score: s.total,
        parts: s.parts,
        bucket: b.bucket,
        reason: b.reason,
        action: recommend(a, s),
        driverEvent: DRIVER_EVENT.has(a.family)
      };
    });

    rows.sort(function (x, y) {
      return y.score - x.score || (x.minutesAgo || 0) - (y.minutesAgo || 0);
    });

    const by = { now: [], today: [], week: [], missed: [], suppressed: [] };
    rows.forEach(function (r) { by[r.bucket].push(r); });

    return {
      now: now,
      received: (alerts || []).length,
      afterDedupe: collapsed.length,
      collapsed: (alerts || []).length - collapsed.length,
      buckets: by,
      rows: rows,
      interruptions: by.now.length,
      missedWindow: by.missed.length,
      noiseRemoved: (alerts || []).length - by.now.length
    };
  }

  const api = { triage: triage, score: score, collapse: collapse, bucket: bucket, humanAge: humanAge,
                FAMILIES: FAMILIES, DEFAULTS: DEFAULTS, DRIVER_EVENT: DRIVER_EVENT };

  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.Triage = api;
})(typeof self !== "undefined" ? self : this);
