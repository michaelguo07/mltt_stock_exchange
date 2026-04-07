function login() {
  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value.trim();
  const msg = document.getElementById("msg");

  let users = JSON.parse(localStorage.getItem("users") || "[]");
  const user = users.find(u => u.username === username && u.password === password);

  if (!user) {
    msg.textContent = "Invalid credentials.";
    return;
  }

  localStorage.setItem("username", user.username);
  localStorage.setItem("user_id", user.user_id);
  localStorage.setItem("loggedInUser", user.user_id);
  window.location.href = "index.html";

}
