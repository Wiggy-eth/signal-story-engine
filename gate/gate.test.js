/* node gate/gate.test.js */
"use strict";
const fs = require("fs"), path = require("path"), assert = require("assert");
const Gate = require("./gate.js");
const read = (f) => JSON.parse(fs.readFileSync(path.join(__dirname, f), "utf8"));

assert.deepStrictEqual(Gate.RULES, read("rules.json"),
  "gate.js is out of date: run node gate/sync.js");

const cases = read("cases.json");
for (const c of cases) {
  assert.deepStrictEqual(Gate.scan(c.text).map((f) => f.kind), c.expect, c.text);
}
console.log(`${cases.length + 1} gate tests passed`);
