import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const targets = process.argv.slice(2);
if (targets.length === 0) {
  console.error("Usage: node scripts/qa-luma.mjs <image1.png> [image2.png ...]");
  process.exit(1);
}

let allPass = true;
for (const file of targets) {
  if (!fs.existsSync(file)) {
    console.error(`MISSING: ${file}`);
    allPass = false;
    continue;
  }
  const res = spawnSync(
    "ffmpeg",
    [
      "-hide_banner",
      "-i",
      file,
      "-vf",
      "signalstats,metadata=print:key=lavfi.signalstats.YAVG",
      "-f",
      "null",
      "-",
    ],
    { encoding: "utf8" }
  );
  const combined = `${res.stdout ?? ""}\n${res.stderr ?? ""}`;
  const match = combined.match(/YAVG=([\d.]+)/);
  if (!match) {
    console.error(`ERR ${path.basename(file)} -> unable to read YAVG`);
    allPass = false;
    continue;
  }
  const yavg = Number(match[1]);
  const ok = yavg >= 100 && yavg <= 130;
  console.log(
    `${ok ? "PASS" : "WARN"} ${path.basename(file)} -> YAVG=${yavg.toFixed(1)} (target 100-130, ideal 112)`
  );
  if (!ok) allPass = false;
}

process.exit(allPass ? 0 : 2);
