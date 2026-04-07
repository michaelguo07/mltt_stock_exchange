function signup() {
  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value.trim();
  const msg = document.getElementById("msg");

  if (!username || !password) {
    msg.textContent = "Fill all fields.";
    return;
  }

  let users = JSON.parse(localStorage.getItem("users") || "[]");

  if (users.find(u => u.username === username)) {
    msg.textContent = "Username already exists.";
    return;
  }

  const user_id = Date.now();

  users.push({ user_id, username, password });
  localStorage.setItem("users", JSON.stringify(users));

  let portfolios = JSON.parse(localStorage.getItem("portfolios") || "{}");

  portfolios[user_id] = {
    cash: 1000,
    holdings: {}
  };

  localStorage.setItem("portfolios", JSON.stringify(portfolios));

  msg.textContent = "Account created! Redirecting...";
  setTimeout(() => window.location.href = "login.html", 1000);
}
