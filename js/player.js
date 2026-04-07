function getParam(name) {
  return new URLSearchParams(window.location.search).get(name);
}

function getLoggedInUser() {
  return localStorage.getItem("loggedInUser");
}

function getPortfolios() {
  return JSON.parse(localStorage.getItem("portfolios") || "{}");
}

function savePortfolios(p) {
  localStorage.setItem("portfolios", JSON.stringify(p));
}

async function loadPlayers() {
  return await (await fetch("data/players.json")).json();
}

async function loadHistory(id) {
  try {
    return await (await fetch(`history/${id}.json`)).json();
  } catch {
    return [];
  }
}

async function loadTeams() {
  return await (await fetch("data/teams.json")).json();
}


function renderChart(history, ipo) {
  const ctx = document.getElementById("stockChart");

  let labels = [];
  let prices = [];

  if (history.length === 0) {
    labels = ["IPO"];
    prices = [ipo];
  } else {
    let current = ipo;
    history.forEach(h => {
      labels.push(h.date);
      current += h.delta;
      prices.push(Number(current.toFixed(2)));
    });
  }

  new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [{
        label: "Stock Price",
        data: prices,
        tension: 0.3,
        pointRadius: 4
      }]
    },
    options: {
      plugins: { legend: { labels: { color: "#e5e7eb" } } },
      scales: {
        x: { ticks: { color: "#9ca3af" } },
        y: { ticks: { color: "#9ca3af" } }
      }
    }
  });
}

let CURRENT_PLAYER = null;

function getShares(holdings, playerId) {
  const h = holdings[playerId];
  if (h == null) return 0;
  return typeof h === "number" ? h : (h.shares || 0);
}

function updateTradeUI() {
  const userId = getLoggedInUser();
  const portfolios = getPortfolios();

  const userPortfolio = portfolios[userId];
  if (!userPortfolio) {
    document.getElementById("userCash").textContent = "0.00";
    document.getElementById("userShares").textContent = "0";
    return;
  }
  const cash = userPortfolio.cash.toFixed(2);
  const shares = getShares(userPortfolio.holdings, CURRENT_PLAYER.player_id);

  document.getElementById("userCash").textContent = cash;
  document.getElementById("userShares").textContent = shares;
}

function buyShares() {
  const amount = Number(document.getElementById("buyAmount").value);
  if (!amount || amount <= 0) return alert("Enter a valid amount.");

  const userId = getLoggedInUser();
  const portfolios = getPortfolios();
  const user = portfolios[userId];
  const price = (CURRENT_PLAYER.stock ?? CURRENT_PLAYER.IPO);
  const cost = price * amount;

  if (user.cash < cost) {
    alert("Not enough cash.");
    return;
  }

  user.cash -= cost;
  const prev = user.holdings[CURRENT_PLAYER.player_id];
  const prevShares = getShares(user.holdings, CURRENT_PLAYER.player_id);
  const prevCost = (prev && typeof prev === "object" && prev.totalCost) ? prev.totalCost : prevShares * price;
  user.holdings[CURRENT_PLAYER.player_id] = {
    shares: prevShares + amount,
    totalCost: prevCost + cost
  };

  savePortfolios(portfolios);
  updateTradeUI();
  document.getElementById("buyAmount").value = "";
}

function sellShares() {
  const amount = Number(document.getElementById("sellAmount").value);
  if (!amount || amount <= 0) return alert("Enter a valid amount.");

  const userId = getLoggedInUser();
  const portfolios = getPortfolios();
  const user = portfolios[userId];
  const owned = user.holdings[CURRENT_PLAYER.player_id] || 0;

  if (amount > owned) {
    alert("Not enough shares.");
    return;
  }

  const price = (CURRENT_PLAYER.stock ?? CURRENT_PLAYER.IPO);
  const revenue = price * amount;
  const prev = user.holdings[CURRENT_PLAYER.player_id];
  const prevShares = getShares(user.holdings, CURRENT_PLAYER.player_id);
  const prevTotalCost = (prev && typeof prev === "object" && prev.totalCost != null) ? prev.totalCost : prevShares * price;
  const newShares = prevShares - amount;
  const newTotalCost = newShares <= 0 ? 0 : (prevTotalCost * (newShares / prevShares));

  user.cash += revenue;
  if (newShares <= 0) {
    delete user.holdings[CURRENT_PLAYER.player_id];
  } else {
    user.holdings[CURRENT_PLAYER.player_id] = { shares: newShares, totalCost: newTotalCost };
  }

  savePortfolios(portfolios);
  updateTradeUI();
  document.getElementById("sellAmount").value = "";
}

async function main() {
  const id = getParam("id");
  const players = await loadPlayers();
const teams = await loadTeams(); // ✅ LOAD TEAMS
const player = players.find(p => p.player_id == id);

  CURRENT_PLAYER = player;

  if (!player) return alert("Player not found.");

  document.getElementById("playerName").textContent = player.name;
  document.getElementById("draftPick").textContent = player.pick;
  const teamObj = teams.find(t => t.name === player.team);

document.getElementById("teamName").textContent = player.team;

if (teamObj) {
  document.getElementById("teamName").style.color = teamObj.primary_color;
}

  document.getElementById("teamLogo").src = player.team_logo;
  document.getElementById("playerImage").src = player.player_image;

  const stock = player.stock ?? player.IPO;
  document.getElementById("currentStock").textContent = `$${stock.toFixed(2)}`;
  document.getElementById("ipoPrice").textContent = `$${player.IPO.toFixed(2)}`;

  const history = await loadHistory(id);
  const historyList = document.getElementById("historyList");

  if (history.length === 0) {
    historyList.innerHTML = "<li>No history yet.</li>";
  } else {
    history.forEach(h => {
      const li = document.createElement("li");
      li.textContent = `${h.date} — ${h.result} vs ${h.vs} — Δ ${h.delta >= 0 ? "+" : ""}${h.delta}`;
      historyList.appendChild(li);
    });
  }

  renderChart(history, player.IPO);
  updateTradeUI();
}

main();
