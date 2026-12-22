/* Copies gate/rules.json into gate/gate.js. Run it after editing the rules. */
"use strict";
const fs = require("fs"), path = require("path");
const js = path.join(__dirname, "gate.js");
const rules = JSON.parse(fs.readFileSync(path.join(__dirname, "rules.json"), "utf8"));
const src = fs.readFileSync(js, "utf8");
fs.writeFileSync(js, src.replace(/\/\*RULES\*\/[\s\S]*?\/\*END\*\//,
  () => "/*RULES*/" + JSON.stringify(rules, null, 2) + "/*END*/"));
