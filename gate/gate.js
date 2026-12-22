/* The claim gate, in the browser. Same rules as tools/claim_check.py.
 *
 * RULES is a copy of gate/rules.json so the page works offline and from a file.
 * gate/gate.test.js fails if the two ever drift apart, or if this and the
 * Python version disagree on any example in gate/cases.json. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.ClaimGate = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";
  var RULES = /*RULES*/{
  "_comment": "The claim gate's rules, in one place. tools/claim_check.py (the check that runs on every push) and gate/gate.js (the box on the page) both use this file, and gate/cases.json proves they agree. Patterns must work in both Python and JavaScript. They ignore capitals unless a rule says \"case\": true.",
  "numbers": [
    {
      "kind": "ratio",
      "pattern": "\\b\\d+(?:\\.\\d+)? (?:out of|in) \\d{1,3}\\b(?!,?\\d)"
    },
    {
      "kind": "percentage",
      "pattern": "\\b\\d{1,3}(?:\\.\\d+)?\\s?(?:%|per ?cent\\b)"
    },
    {
      "kind": "currency",
      "pattern": "[$£€]\\s?\\d[\\d,]*(?:\\.\\d+)?(?:\\s?(?:million|billion|trillion)\\b)?"
    },
    {
      "kind": "multiple",
      "pattern": "\\b\\d{1,3}(?:\\.\\d+)?x\\b"
    },
    {
      "kind": "count",
      "pattern": "\\b\\d{1,3}(?:,\\d{3})+\\b|\\b\\d{3,}\\b"
    }
  ],
  "words": [
    {
      "kind": "vague-most",
      "pattern": "\\b(?:most|the (?:vast )?majority|nearly all|almost all|nine out of ten)(?: of)?(?: (?:the|your|our|all|these|that))?(?: (?:reviewed|recorded|dash ?cam|camera|commercial|video|truck))?(?: of)? (?:fleets?|drivers?|footage|clips?|videos?|managers?|companies|vendors?|rollouts?|trucks?|accidents?|collisions?|crashes|claims|alerts?|customers?|systems?|cameras?|carriers?|shops?|programs?|programmes?|people)\\b",
      "why": "\"Most\" is a number with the digits left out. Who counted?"
    },
    {
      "kind": "vague-source",
      "pattern": "\\b(?:studies|research|surveys?|experts?|(?:the|our) data) (?:shows?|says?|proves?|suggests?|agrees?|confirms?)\\b",
      "why": "Which study? Name it and link it."
    },
    {
      "kind": "vague-source",
      "pattern": "\\b(?:reported|known|shown|seen) (?:consistently |widely |repeatedly )?by (?:fleets|drivers|customers|managers)\\b",
      "why": "Which fleets? Name the source."
    },
    {
      "kind": "promise",
      "pattern": "\\b(?:proven to|guaranteed? to|guarantees?)\\b",
      "why": "A promise needs proof. Name the proof or cut it."
    }
  ],
  "never": [
    {
      "kind": "up-to",
      "pattern": "\\bup to (?:[$£€]\\s?)?\\d[\\d,.]*\\s?(?:%|per ?cent\\b|x\\b)?",
      "why": "\"Up to\" is the best case dressed as the normal case. Not allowed, even with a source."
    },
    {
      "kind": "driver-rule",
      "pattern": "\\bcatch(?:es|ing)? (?:your |bad |the |unsafe |lazy )?drivers?\\b",
      "why": "Cameras are the driver's witness, never a way to catch drivers."
    },
    {
      "kind": "hype",
      "pattern": "\\b(?:game[- ]chang(?:ing|er)|best[- ]in[- ]class|industry[- ]leading|revolutionary|cutting[- ]edge)\\b",
      "why": "Hype. Say what it does instead."
    },
    {
      "kind": "competitor",
      "case": true,
      "pattern": "\\b(?:Samsara|Lytx|Netradyne|Verizon Connect|Motive)\\b",
      "why": "No named competitors. Say \"the camera system you already have\"."
    }
  ]
}/*END*/;

  var YEAR = /^(?:19|20)\d{2}$/;
  var NUMBER_WHY = "A number needs a source you can name and open.";

  /* Every finding in the text, in reading order, with overlaps removed:
   * "up to 40%" is one problem, not two. "never" rules win, then words. */
  function scan(text) {
    var found = [];
    function run(list, group) {
      list.forEach(function (rule) {
        var rx = new RegExp(rule.pattern, rule.case ? "g" : "gi"), m;
        while ((m = rx.exec(text))) {
          if (!m[0]) { rx.lastIndex++; continue; }
          var start = m.index, end = start + m[0].length;
          if (group === "numbers" && rule.kind === "count" && YEAR.test(m[0])) continue;
          if (found.some(function (f) { return start < f.end && end > f.start; })) continue;
          found.push({
            kind: rule.kind, group: group, token: m[0].trim(),
            why: rule.why || NUMBER_WHY, start: start, end: end,
            sourceable: group !== "never"
          });
        }
      });
    }
    run(RULES.never, "never");
    run(RULES.words, "words");
    run(RULES.numbers, "numbers");
    return found.sort(function (a, b) { return a.start - b.start; });
  }

  return { scan: scan, RULES: RULES };
});
