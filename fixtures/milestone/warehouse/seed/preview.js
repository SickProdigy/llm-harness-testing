const { replay } = require("./dashboard.js");
const fs = require("node:fs");

try {
  const batch = JSON.parse(fs.readFileSync(0, "utf8"));
  console.log(JSON.stringify(replay(batch)));
} catch {
  console.error("invalid batch");
  process.exitCode = 2;
}
