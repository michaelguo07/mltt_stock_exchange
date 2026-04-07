document.addEventListener("DOMContentLoaded", async () => {
  const userId = localStorage.getItem("user_id") || localStorage.getItem("loggedInUser");
  if (!userId) {
    alert("You must be logged in to view your portfolio.");
    window.location.href = "login.html";
    return;
  }

  const players = await fetch("data/players.json").then(r => r.json());
  const users = JSON.parse(localStorage.getItem("users") || "[]");
  const portfolios = JSON.parse(localStorage.getItem("portfolios") || "{}");

  const user = users.find(u => String(u.user_id) === String(userId));
  const portfolio = portfolios[userId] || portfolios[String(userId)];

  if (!portfolio) {
    alert("Portfolio not found.");
    return;
  }

  // ✅ 3. Header elements
  const usernameEl = document.getElementById("username");
  const cashEl = document.getElementById("cash");
  const investedEl = document.getElementById("invested");
  const netWorthEl = document.getElementById("netWorth");
  const roiEl = document.getElementById("roi");

  usernameEl.textContent = user ? user.username : "User";
  cashEl.textContent = `$${Number(portfolio.cash).toFixed(2)}`;

  const holdingsBody = document.getElementById("holdingsBody");
  let totalInvested = 0;
  let totalHoldingsValue = 0;

  for (const playerId in portfolio.holdings) {
    const holding = portfolio.holdings[playerId];
    const player = players.find(p => String(p.player_id) === String(playerId));
    if (!player) continue;

    const shares = (holding && typeof holding === "object" && holding.shares != null)
      ? holding.shares
      : (typeof holding === "number" ? holding : 0);
    const totalCost = (holding && typeof holding === "object" && holding.totalCost != null)
      ? holding.totalCost
      : 0;
    const avg = shares > 0 ? totalCost / shares : 0;
    const current = player.stock ?? player.IPO;

    const costBasis = totalCost || (shares * current);
    const value = shares * current;
    const profit = value - costBasis;

    totalInvested += costBasis;
    totalHoldingsValue += value;

    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${player.name}</td>
      <td>${player.team}</td>
      <td>${shares}</td>
      <td>$${avg.toFixed(2)}</td>
      <td>$${Number(current).toFixed(2)}</td>
      <td>$${value.toFixed(2)}</td>
      <td class="${profit >= 0 ? "green" : "red"}">$${profit.toFixed(2)}</td>
    `;
    holdingsBody.appendChild(row);
  }

  investedEl.textContent = `$${totalInvested.toFixed(2)}`;

  const netWorth = portfolio.cash + totalHoldingsValue;
  netWorthEl.textContent = `$${netWorth.toFixed(2)}`;

  const roi = totalInvested > 0
    ? (((netWorth - 1000) / 1000) * 100).toFixed(2)
    : "0.00";

  roiEl.textContent = `${roi}%`;

  const historyEl = document.getElementById("historyList");
  const transactions = portfolio.transactions || [];
  if (transactions.length === 0) {
    historyEl.innerHTML = "<li>No transactions yet.</li>";
  } else {
    transactions.forEach(tx => {
      const player = players.find(p => p.player_id === tx.player_id);
      const li = document.createElement("li");
      li.innerHTML = `
        <strong>${(tx.type || "").toUpperCase()}</strong> —
        ${player?.name || "Unknown"} (${tx.shares} @ $${tx.price})
        <span>${tx.date || ""}</span>
      `;
      historyEl.appendChild(li);
    });
  }
});
