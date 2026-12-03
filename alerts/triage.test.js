/* Tests for the triage engine. Run: node alerts/triage.test.js
 * No framework — node's assert, so CI needs no install.
 *
 * The tests that matter are the ones asserting what must NEVER happen:
 * un-actionable alerts interrupting, low-trust alerts interrupting, stale
 * alerts escalating, and driver events routed as discipline.
 */
const assert = require("assert");
const T = require("./triage.js");
const sample = require("./sample-alerts.json");

const NOW = sample._reference_now;
let passed = 0;
function test(name, fn) {
  try { fn(); passed++; }
  catch (e) { console.error("FAIL: " + name + "\n  " + e.message); process.exitCode = 1; }
}

const at = (mins) => new Date(new Date(NOW).getTime() - mins * 60000).toISOString();
const one = (family, extra) => T.triage(
  [Object.assign({ id: "X", family: family, vehicle: "T-1", at: at(5) }, extra || {})],
  { now: NOW }
).rows[0];

// ----------------------------------------------------------- never interrupt
test("un-actionable alerts are always suppressed, however many arrive", () => {
  ["idling", "geofence", "harsh_event"].forEach((f) => {
    const r = one(f);
    assert.strictEqual(r.bucket, "suppressed", f + " should be suppressed");
    assert.match(r.reason, /not actionable/);
  });
});

test("a low-trust family never interrupts even when fresh and severe", () => {
  const r = one("camera_distraction");
  assert.notStrictEqual(r.bucket, "now");
  assert.match(r.reason, /false positives/);
});

test("trust penalty is applied from the observed false-positive rate", () => {
  const r = one("camera_distraction");
  const penalty = r.parts.find((p) => p.name === "trust penalty");
  assert.ok(penalty.value < 0, "expected a negative trust component");
});

// ------------------------------------------------------------------ staleness
test("a stale alert is moved to missed-window, not escalated", () => {
  const fresh = one("camera_drowsiness", { at: at(10) });
  const stale = one("camera_drowsiness", { at: at(600) });
  assert.strictEqual(fresh.bucket, "now");
  assert.strictEqual(stale.bucket, "missed");
  assert.ok(stale.score <= fresh.score, "staleness must never raise the score");
});

test("missed-window reason names how long it sat and what the window was", () => {
  const stale = one("camera_drowsiness", { at: at(600) });
  assert.match(stale.reason, /sat .* past its .* action window/);
});

// --------------------------------------------------------------- do interrupt
test("safety-grade and fresh does interrupt", () => {
  ["out_of_service", "dtc_critical", "temp_excursion", "hos_violation"].forEach((f) => {
    assert.strictEqual(one(f).bucket, "now", f + " should interrupt");
  });
});

test("out-of-shift holds a non-safety alert to shift start", () => {
  const night = new Date(new Date(NOW).setHours(3, 0, 0, 0)).toISOString();
  const r = T.triage([{ family: "dtc_predictive", vehicle: "T-9", at: night }],
                     { now: night }).rows[0];
  assert.notStrictEqual(r.bucket, "now");
});

// ------------------------------------------------------------------- dedupe
test("repeats on one unit collapse into a single row with a count", () => {
  const alerts = [15, 30, 45, 60].map((m, i) =>
    ({ id: "r" + i, family: "harsh_event", vehicle: "T-19", at: at(m) }));
  const r = T.triage(alerts, { now: NOW });
  assert.strictEqual(r.afterDedupe, 1);
  assert.strictEqual(r.rows[0].count, 4);
  assert.strictEqual(r.collapsed, 3);
});

test("different vehicles never collapse together", () => {
  const r = T.triage([
    { family: "harsh_event", vehicle: "T-1", at: at(10) },
    { family: "harsh_event", vehicle: "T-2", at: at(12) }
  ], { now: NOW });
  assert.strictEqual(r.afterDedupe, 2);
});

test("a repeat raises time-to-consequence by exactly one, and caps at 4", () => {
  const single = one("dtc_predictive");
  const repeated = T.triage(
    [{ family: "dtc_predictive", vehicle: "T-1", at: at(5) },
     { family: "dtc_predictive", vehicle: "T-1", at: at(20) }], { now: NOW }).rows[0];
  assert.strictEqual(repeated.time ?? repeated.parts[0].value,
                     (single.parts[0].value) + 1);
  const critical = T.triage(
    [{ family: "dtc_critical", vehicle: "T-2", at: at(5) },
     { family: "dtc_critical", vehicle: "T-2", at: at(9) }], { now: NOW }).rows[0];
  assert.ok(critical.parts[0].value <= 4, "time component must cap at 4");
});

// ------------------------------------------------------------- the driver rule
test("driver-conduct events are flagged as such", () => {
  T.DRIVER_EVENT.forEach((f) => assert.strictEqual(one(f).driverEvent, true));
});

test("driver-event recommendations never route to discipline", () => {
  T.DRIVER_EVENT.forEach((f) => {
    const r = one(f);
    assert.match(r.action, /discipline step/i, f + ": must rule out discipline");
    assert.match(r.action, /not a discipline step|Never a discipline step/i, f);
    assert.doesNotMatch(r.action, /\b(catch|caught|gotcha|surveil)/i, f + ": no surveillance framing");
  });
});

test("actionable driver events lead with exoneration", () => {
  const r = one("camera_drowsiness", { at: at(5) });
  assert.strictEqual(r.actionable ?? r.parts[2].value > 0, true);
  assert.match(r.action, /clear the driver/i);
});

test("a suppressed driver event does not tell anyone to go pull footage", () => {
  const r = one("harsh_event");
  assert.strictEqual(r.bucket, "suppressed");
  assert.doesNotMatch(r.action, /Pull the footage/i,
    "the recommendation must not contradict the engine's own suppression");
  assert.match(r.action, /weekly coaching summary/i);
});

test("no recommendation anywhere uses surveillance language", () => {
  const r = T.triage(sample.alerts, { now: NOW });
  r.rows.forEach((row) => {
    assert.doesNotMatch(row.action, /\b(catch|caught|gotcha|surveil)/i,
      row.label + ": surveillance framing is a hard no-go");
  });
});

// ----------------------------------------------------------- auditability
test("every row shows its arithmetic", () => {
  const r = T.triage(sample.alerts, { now: NOW });
  r.rows.forEach((row) => {
    assert.ok(Array.isArray(row.parts) && row.parts.length === 4, "4 score components");
    const sum = row.parts.reduce((t, p) => t + p.value, 0);
    assert.strictEqual(sum, row.score, row.label + ": components must sum to the score");
  });
});

test("every row carries a named bucket reason", () => {
  const r = T.triage(sample.alerts, { now: NOW });
  r.rows.forEach((row) => assert.ok(row.reason && row.reason.length > 10, row.label));
});

test("nothing is dropped: every input is accounted for in some bucket", () => {
  const r = T.triage(sample.alerts, { now: NOW });
  const inBuckets = Object.values(r.buckets).reduce((t, b) => t + b.length, 0);
  assert.strictEqual(inBuckets, r.afterDedupe);
  const counted = r.rows.reduce((t, row) => t + row.count, 0);
  assert.strictEqual(counted, r.received, "collapsed duplicates must still be counted");
});

// ------------------------------------------------------------------ robustness
test("empty input does not throw", () => {
  const r = T.triage([], { now: NOW });
  assert.strictEqual(r.received, 0);
  assert.strictEqual(r.interruptions, 0);
});

test("unknown family degrades to a cautious default rather than throwing", () => {
  const r = one("something_nobody_mapped");
  assert.ok(r.score <= 3);
  assert.strictEqual(r.bucket, "suppressed");
});

test("a missing or unparseable timestamp does not throw", () => {
  [undefined, "", "not a date"].forEach((v) => {
    const r = T.triage([{ family: "dtc_critical", vehicle: "T-1", at: v }], { now: NOW });
    assert.strictEqual(r.rows.length, 1);
  });
});

test("sample data is labelled synthetic", () => {
  assert.match(sample._synthetic, /SYNTHETIC/);
  assert.match(sample._synthetic, /Not from ZenduIT/i);
});

test("the sample run removes most of the noise", () => {
  const r = T.triage(sample.alerts, { now: NOW });
  assert.ok(r.interruptions < r.received / 3,
    "26 alerts should not produce more than 8 interruptions, got " + r.interruptions);
});

console.log(passed + " triage tests passed");
