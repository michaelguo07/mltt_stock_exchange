import fs from "fs";

// MLTT API: docs at https://web.mltt.com/api/swagger
const BASE_URL = "https://web.mltt.com/api";
const SEASON = 3;

// Output file
const OUTPUT_FILE = "data/match_ids.json";

// Helper fetch
async function apiGet(url) {
  const res = await fetch(url, {
    headers: { Accept: "application/json" }
  });

  if (!res.ok) {
    throw new Error(`API error ${res.status}: ${url}`);
  }

  return res.json();
}

async function main() {
  console.log("📅 Fetching schedules...");
  const schedulesRes = await apiGet(`${BASE_URL}/schedules?season=${SEASON}`);

  const schedules = schedulesRes.data || schedulesRes;
  console.log(`✅ Found ${schedules.length} schedules`);

  const matches = [];

  for (const schedule of schedules) {
    console.log(`📍 Schedule: ${schedule.venue} (${schedule.id})`);

    const matchesRes = await apiGet(
      `${BASE_URL}/schedules/${schedule.id}/matches`
    );

    const scheduleMatches = matchesRes.data || matchesRes;
    if (!Array.isArray(scheduleMatches)) continue;

    for (const match of scheduleMatches) {
      // API uses team1/team2 with .points (not teamA/teamB with .score)
      const t1 = match.team1 || match.teamA;
      const t2 = match.team2 || match.teamB;
      const score1 = t1?.points ?? t1?.score;
      const score2 = t2?.points ?? t2?.score;

      const isCompleted =
        score1 != null && score2 != null;

      if (!isCompleted) continue;

      if (!t1 || !t2) {
        console.warn(`⚠️ Skipping match ${match.id} (missing team info)`);
        continue;
      }

      matches.push({
        matchId: match.id,
        team1Id: t1.id,
        team2Id: t2.id,
        teamAScore: score1,
        teamBScore: score2,
        date: match.startDate || match.date,
        scheduleId: schedule.id,
        venue: schedule.venue
      });
    }

  }

  fs.writeFileSync(OUTPUT_FILE, JSON.stringify(matches, null, 2));
  console.log(`💾 Saved ${matches.length} completed matches → ${OUTPUT_FILE}`);
}

main().catch(err => {
  console.error("❌ Failed:", err.message);
});
