let currentSort = { key: "stock", direction: "desc" };

async function loadTeams() {
  const res = await fetch("data/teams.json");
  return await res.json();
}

if (!localStorage.getItem("loggedInUser")) {
  window.location.href = "login.html";
}

async function loadPlayers() {
  const res = await fetch("data/players.json");
  return await res.json();
}

function renderPlayers(players, teams) {
  const container = document.getElementById("playerCards");
  container.innerHTML = "";

  players.forEach(p => {
    const currentStock = p.stock ?? p.IPO;
    const change = currentStock - p.IPO;
    const changePct = ((change / p.IPO) * 100).toFixed(1);
    const isPositive = change >= 0;
    const teamColor = (teams.find(t => t.name === p.team)?.primary_color) || "#e5e7eb";

    const card = document.createElement("div");
    card.className = "stock-card";
    card.addEventListener("click", () => {
      window.location.href = `player.html?id=${p.player_id}`;
    });

    // Arrow SVG icons
    const arrowUp = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="m7 7 10 10"/><path d="M17 7v10"/><path d="M7 7h10"/></svg>`;
    const arrowDown = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#f87171" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="m7 17 10-10"/><path d="M17 17H7"/><path d="M17 7v10"/></svg>`;

    card.innerHTML = `
      <div class="card-left">
        <div class="card-avatar-wrap">
          <img src="${p.player_image}" class="card-avatar" alt="${p.name}">
          <img src="${p.team_logo}" class="card-team-badge" alt="${p.team}">
        </div>
        <div class="card-info">
          <span class="card-name">${p.name}</span>
          <span class="card-team" style="color: ${teamColor};">${p.team}</span>
          <span class="card-draft">#${p.pick} Pick</span>
        </div>
      </div>

      <div class="card-right">
        <div class="card-price-wrap">
          <span class="card-price">$${currentStock.toFixed(2)}</span>
          <div class="card-change ${isPositive ? 'green' : 'red'}">
            ${isPositive ? arrowUp : arrowDown}
            <span>${isPositive ? '+' : ''}$${change.toFixed(2)} (${isPositive ? '+' : ''}${changePct}%)</span>
          </div>
        </div>
        <button class="card-buy-btn" onclick="event.stopPropagation(); window.location.href='player.html?id=${p.player_id}';">
          Trade
        </button>
      </div>
    `;

    container.appendChild(card);
  });
}

function setSort(key) {
  if (currentSort.key === key) {
    currentSort.direction = currentSort.direction === "asc" ? "desc" : "asc";
  } else {
    currentSort.key = key;
    currentSort.direction = "desc";
  }

  updateSortIndicators();
  applyAndRender();
}


function applyFilters(players) {
  const search = document.getElementById("searchInput").value.toLowerCase();
  let filtered = players.filter(p =>
    p.name.toLowerCase().includes(search)
  );

  const dir = currentSort.direction === "asc" ? 1 : -1;

  if (currentSort.key === "name") {
    filtered.sort((a, b) => a.name.localeCompare(b.name) * dir);
  }
  else if (currentSort.key === "team") {
    filtered.sort((a, b) => a.team.localeCompare(b.team) * dir);
  }
  else if (currentSort.key === "stock") {
    filtered.sort((a, b) => ((a.stock ?? a.IPO) - (b.stock ?? b.IPO)) * dir);
  }
  else if (currentSort.key === "change") {
    filtered.sort((a, b) => {
      const changeA = (a.stock ?? a.IPO) - a.IPO;
      const changeB = (b.stock ?? b.IPO) - b.IPO;
      return (changeA - changeB) * dir;
    });
  }
  else if (currentSort.key === "draft") {
    filtered.sort((a, b) => (a.pick - b.pick) * dir);
  }

  return filtered;
}

function updateSortIndicators() {
  ["name", "stock", "change", "draft"].forEach(k => {
    const el = document.getElementById(`sort-${k}`);
    const btn = document.getElementById(`sortBtn-${k}`);
    if (!el || !btn) return;

    btn.classList.remove("active");
    if (currentSort.key === k) {
      el.textContent = currentSort.direction === "asc" ? "▲" : "▼";
      btn.classList.add("active");
    } else {
      el.textContent = "";
    }
  });
}


async function main() {
  const players = await loadPlayers();
  const teams = await loadTeams();

  window.ALL_PLAYERS = players;
  window.ALL_TEAMS = teams;

  document.getElementById("searchInput").addEventListener("input", applyAndRender);

  updateSortIndicators();
  applyAndRender();
}


function applyAndRender() {
  const filtered = applyFilters(window.ALL_PLAYERS);
  renderPlayers(filtered, window.ALL_TEAMS);
}



main();
