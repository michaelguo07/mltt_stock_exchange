import fs from "fs";
import path from "path";

// ─── Paths ───────────────────────────────────────────────
const PLAYERS_JSON = path.resolve("data/players.json");
const SPINDEX_JSON = path.resolve("data/spindex.json");
const CSV_FILE = path.resolve("csv_data/mltt_match_results_detailed.csv");
const HISTORY_DIR = path.resolve("history");

// ─── Load data ───────────────────────────────────────────
const players = JSON.parse(fs.readFileSync(PLAYERS_JSON, "utf-8"));
const spindexData = JSON.parse(fs.readFileSync(SPINDEX_JSON, "utf-8"));

// ─── Name normalization & lookup ─────────────────────────
function normalize(name) {
  return name
    .toLowerCase()
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9 ]/g, "")
    .trim();
}

const nameToId = {};
const nameToSpindex = {};
for (const p of players) {
  nameToId[normalize(p.name)] = p.player_id;
  nameToSpindex[normalize(p.name)] = spindexData[p.name] || p.spindex || 2500;
}

// CSV name aliases → players.json name
const aliases = {
  "jens lundquist": "Jens Lundqvist",
  "shuo yang": "Shuao Yang",
  "choi haeeun": "Choi HaeEun",
  "lubomir pistej": "Lubomir Pistej",
  "manu lebesson": "Emmanuel Lebesson",
  "emmanuel lebesson": "Manu Lebesson",
  "baek kwang-il": "Baek Kwang-Il",
  "marcos madrid": "Marcos Madrid Mantilla",
  "mohamed shouman": "Mohammed Shouman",
  "alexandru cazacu": "Alex Cazacu",
  "aditya sareen": "Adi Sareen",
  "seunghwan oh": "Seung Hwan Oh",
};

function findPlayerId(csvName) {
  if (!csvName || csvName.trim() === "") return null;
  const norm = normalize(csvName);
  if (nameToId[norm] != null) return nameToId[norm];
  for (const [aliasKey, canonical] of Object.entries(aliases)) {
    if (norm === normalize(aliasKey) || norm === normalize(canonical)) {
      const cNorm = normalize(canonical);
      if (nameToId[cNorm] != null) return nameToId[cNorm];
      const aNorm = normalize(aliasKey);
      if (nameToId[aNorm] != null) return nameToId[aNorm];
    }
  }
  for (const [key, id] of Object.entries(nameToId)) {
    if (key.includes(norm) || norm.includes(key)) return id;
  }
  return null;
}

function getSpindex(csvName) {
  if (!csvName) return 2500;
  const norm = normalize(csvName);
  if (nameToSpindex[norm] != null) return nameToSpindex[norm];
  // Check aliases
  for (const [aliasKey, canonical] of Object.entries(aliases)) {
    if (norm === normalize(aliasKey) || norm === normalize(canonical)) {
      const cNorm = normalize(canonical);
      if (nameToSpindex[cNorm] != null) return nameToSpindex[cNorm];
      const aNorm = normalize(aliasKey);
      if (nameToSpindex[aNorm] != null) return nameToSpindex[aNorm];
    }
  }
  // Check spindexData directly by iterating
  for (const [name, rating] of Object.entries(spindexData)) {
    if (normalize(name) === norm) return rating;
  }
  return 2600; // default for non-drafted opponents
}

// ─── CSV Parsing ─────────────────────────────────────────
function parseCSVLine(line) {
  const fields = [];
  let current = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') inQuotes = !inQuotes;
    else if (ch === "," && !inQuotes) { fields.push(current.trim()); current = ""; }
    else if (ch !== "\r") current += ch;
  }
  fields.push(current.trim());
  return fields;
}

const csvRaw = fs.readFileSync(CSV_FILE, "utf-8");
const lines = csvRaw.split("\n").filter(l => l.trim());
const header = parseCSVLine(lines[0]);
const rows = lines.slice(1).map(l => {
  const fields = parseCSVLine(l);
  const obj = {};
  header.forEach((h, i) => { obj[h] = fields[i] || ""; });
  return obj;
});
rows.sort((a, b) => new Date(a.Date) - new Date(b.Date));

// ─── FORMULA ─────────────────────────────────────────────
//
//  delta = round(baseDelta × upsetMultiplier) + goldenGameBonus
//
//  1. baseDelta (from match score):
//     3-0 win → +5,  2-1 win → +3
//     1-2 loss → -3,  0-3 loss → -5
//
//  2. upsetMultiplier (SPINDEX-based, HIGHEST priority):
//     ratingDiff = opponent_SPINDEX − player_SPINDEX
//     For WINS:   multiplier = clamp(1 + ratingDiff/250, 0.4, 2.0)
//     For LOSSES: multiplier = clamp(1 − ratingDiff/250, 0.4, 2.0)
//
//     Examples:
//       Beat someone 200pts higher → 1.8× reward (upset win!)
//       Beat someone 200pts lower  → 0.2× reward (expected, meh)
//       Lose to someone 200pts lower  → 1.8× penalty (upset loss!)
//       Lose to someone 200pts higher → 0.2× penalty (expected, forgivable)
//
//  3. goldenGameBonus (LEAST priority):
//     Win golden game → +2
//     Lose golden game → −1
//
// ──────────────────────────────────────────────────────────

function clamp(val, min, max) {
  return Math.min(max, Math.max(min, val));
}

function calcDelta(gamesWon, gamesLost, playerSpindex, opponentSpindex) {
  const won = gamesWon > gamesLost;

  // 1. Base delta from match score
  let baseDelta;
  if (won) {
    baseDelta = gamesWon === 3 ? 5 : (gamesLost === 0 ? 4 : 3);
  } else {
    baseDelta = gamesLost === 3 ? -5 : (gamesWon === 0 ? -4 : -3);
  }

  // 2. SPINDEX upset multiplier
  const ratingDiff = opponentSpindex - playerSpindex;
  let multiplier;
  if (won) {
    // Beating a higher-rated player = bigger multiplier
    multiplier = clamp(1 + ratingDiff / 250, 0.4, 2.0);
  } else {
    // Losing to a lower-rated player = bigger multiplier (more punishment)
    multiplier = clamp(1 - ratingDiff / 250, 0.4, 2.0);
  }

  return Math.round(baseDelta * multiplier);
}

// ─── Process matches ─────────────────────────────────────
const history = {};

function addResult(playerName, opponentName, gamesWon, gamesLost, date) {
  const pid = findPlayerId(playerName);
  if (pid == null) return;

  const playerSpindex = getSpindex(playerName);
  const opponentSpindex = getSpindex(opponentName);
  const delta = calcDelta(gamesWon, gamesLost, playerSpindex, opponentSpindex);
  const won = gamesWon > gamesLost;

  if (!history[pid]) history[pid] = [];
  history[pid].push({
    date,
    vs: opponentName || "Unknown",
    result: won ? "Win" : "Loss",
    delta
  });
}

function addGoldenGame(playerName, won, date) {
  const pid = findPlayerId(playerName);
  if (pid == null) return;
  if (!history[pid]) history[pid] = [];

  // Golden game bonus: +2 for win, -1 for loss
  const bonus = won ? 2 : -1;
  history[pid].push({
    date,
    vs: "Golden Game",
    result: won ? "Win" : "Loss",
    delta: bonus
  });
}

// Process each match
for (const row of rows) {
  const date = row.Date;
  if (!date) continue;

  // ── Singles 1-4 ──
  for (const s of ["S1", "S2", "S3", "S4"]) {
    const playerA = row[`${s} Team A Player`];
    const playerB = row[`${s} Team B Player`];
    const scoreA = parseInt(row[`${s} Team A Score`]) || 0;
    const scoreB = parseInt(row[`${s} Team B Score`]) || 0;
    if (playerA && playerB) {
      addResult(playerA, playerB, scoreA, scoreB, date);
      addResult(playerB, playerA, scoreB, scoreA, date);
    }
  }

  // ── Golden Game ──
  const ggScoreA = parseInt(row["GG Team A Score"]) || 0;
  const ggScoreB = parseInt(row["GG Team B Score"]) || 0;
  const ggPlayersA = (row["GG Team A Players"] || "").split(",").map(s => s.trim()).filter(Boolean);
  const ggPlayersB = (row["GG Team B Players"] || "").split(",").map(s => s.trim()).filter(Boolean);

  if (ggScoreA > 0 || ggScoreB > 0) {
    const teamAWon = parseInt(row["GG Team A Round Score"]) > parseInt(row["GG Team B Round Score"]);

    // Each player on the golden game roster gets the bonus/penalty
    for (const name of ggPlayersA) {
      addGoldenGame(name, teamAWon, date);
    }
    for (const name of ggPlayersB) {
      addGoldenGame(name, !teamAWon, date);
    }
  }
}

// ─── Write history files ─────────────────────────────────
if (!fs.existsSync(HISTORY_DIR)) fs.mkdirSync(HISTORY_DIR, { recursive: true });

let totalFiles = 0;
let totalEntries = 0;
const missing = new Set();

for (const p of players) {
  const pid = p.player_id;
  const entries = history[pid] || [];
  entries.sort((a, b) => new Date(a.date) - new Date(b.date));

  fs.writeFileSync(
    path.join(HISTORY_DIR, `${pid}.json`),
    JSON.stringify(entries, null, 2)
  );
  totalFiles++;
  totalEntries += entries.length;
  if (entries.length === 0) missing.add(p.name);
}

console.log(`✅ Generated ${totalFiles} history files with ${totalEntries} total entries`);
if (missing.size > 0) {
  console.log(`⚠️  Players with no match data: ${[...missing].join(", ")}`);
}

// ─── Update stock prices in players.json ─────────────────
const updatedPlayers = players.map(p => {
  const entries = history[p.player_id] || [];
  let stock = p.IPO;
  for (const e of entries) {
    stock += e.delta;
  }
  stock = Math.max(1, Math.round(stock * 100) / 100);
  return { ...p, stock };
});

fs.writeFileSync(PLAYERS_JSON, JSON.stringify(updatedPlayers, null, 2));
console.log(`✅ Updated stock prices in players.json`);

// ─── Print some examples ─────────────────────────────────
console.log("\n📊 Stock price changes (sample):");
for (const p of updatedPlayers.slice(0, 10)) {
  const diff = p.stock - p.IPO;
  const sign = diff >= 0 ? "+" : "";
  console.log(`  ${p.name}: $${p.IPO} → $${p.stock} (${sign}${diff})`);
}
