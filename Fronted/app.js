const API_URL = "https://fastapi-games-api.onrender.com";
const DEFAULT_COVER = "https://placehold.co/600x340/35147a/fad318?text=GameVault";

let jwtToken = localStorage.getItem("jwt_token") || "";
let currentGames = [];

// Referencias al DOM
const authStatus = document.getElementById("authStatus");
const openLoginBtn = document.getElementById("openLoginBtn");
const logoutBtn = document.getElementById("logoutBtn");
const lockedLoginBtn = document.getElementById("lockedLoginBtn");
const openGameModalBtn = document.getElementById("openGameModalBtn");
const refreshBtn = document.getElementById("refreshBtn");
const resetFilterBtn = document.getElementById("resetFilterBtn");

const lockedState = document.getElementById("lockedState");
const gamesGrid = document.getElementById("gamesGrid");
const toastContainer = document.getElementById("toastContainer");

const loginModal = document.getElementById("loginModal");
const gameModal = document.getElementById("gameModal");
const loginForm = document.getElementById("loginForm");
const gameForm = document.getElementById("gameForm");
const filterForm = document.getElementById("filterForm");

// Utilidades de UI
function showToast(message, type = "info") {
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${message}</span>`;
  toastContainer.innerHTML = "";
  toastContainer.appendChild(toast);
  setTimeout(() => toast.remove(), 4500);
}

function openModal(modal) {
  modal.classList.remove("hidden");
}

function closeModal(modal) {
  modal.classList.add("hidden");
}

function updateAuthUI() {
  if (jwtToken) {
    authStatus.textContent = "JWT Activo";
    authStatus.className = "status-pill online";
    openLoginBtn.classList.add("hidden");
    logoutBtn.classList.remove("hidden");
    lockedState.classList.add("hidden");
    gamesGrid.classList.remove("hidden");
  } else {
    authStatus.textContent = "Sin sesión";
    authStatus.className = "status-pill offline";
    openLoginBtn.classList.remove("hidden");
    logoutBtn.classList.add("hidden");
    lockedState.classList.remove("hidden");
    gamesGrid.classList.add("hidden");
  }
}

// 1. Autenticación -> POST /login
loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  try {
    const res = await fetch(`${API_URL}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Credenciales inválidas");

    jwtToken = data;
    localStorage.setItem("jwt_token", jwtToken);
    closeModal(loginModal);
    updateAuthUI();
    showToast("Sesión iniciada correctamente. Token JWT guardado.", "success");
    loadGames();
  } catch (err) {
    showToast(err.message, "error");
  }
});

logoutBtn.addEventListener("click", () => {
  jwtToken = "";
  currentGames = [];
  localStorage.removeItem("jwt_token");
  updateAuthUI();
  showToast("Sesión cerrada.", "info");
});

// 2. Consultar todos los videojuegos -> GET /games (con Bearer JWT)
async function loadGames() {
  if (!jwtToken) {
    updateAuthUI();
    return;
  }

  try {
    const res = await fetch(`${API_URL}/games`, {
      headers: { "Authorization": `Bearer ${jwtToken}` }
    });

    const data = await res.json();
    if (res.status === 401 || res.status === 403) {
      jwtToken = "";
      localStorage.removeItem("jwt_token");
      updateAuthUI();
      throw new Error(data.detail || "Token expirado o inválido. Inicia sesión de nuevo.");
    }
    if (!res.ok) throw new Error(data.detail || "Error al cargar videojuegos");

    currentGames = data;
    renderGames(currentGames);
  } catch (err) {
    showToast(err.message, "error");
  }
}

// Filtrar por género -> GET /games/?genre=...
filterForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const genre = document.getElementById("genreFilter").value.trim();
  if (genre.length < 3) {
    showToast("Ingresa al menos 3 caracteres para filtrar por género.", "info");
    return;
  }

  try {
    const res = await fetch(`${API_URL}/games/?genre=${encodeURIComponent(genre)}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || data.detail || "No se encontraron videojuegos");

    currentGames = data;
    renderGames(currentGames);
    showToast(`Mostrando resultados para el género "${genre}".`, "info");
  } catch (err) {
    renderGames([]);
    showToast(err.message, "error");
  }
});

resetFilterBtn.addEventListener("click", () => {
  document.getElementById("genreFilter").value = "";
  loadGames();
});

// Renderizado de tarjetas con portada
function renderGames(games) {
  if (!games.length) {
    gamesGrid.innerHTML = `
      <div class="empty-state" style="grid-column: 1 / -1;">
        <div class="empty-icon">🎮</div>
        <h2>No hay videojuegos registrados</h2>
        <p>Agrega el primer título a tu base de datos SQLite.</p>
      </div>`;
    return;
  }

  gamesGrid.innerHTML = games.map((game) => {
    const coverSrc = game.image_url && game.image_url.trim() !== ""
      ? escapeHtml(game.image_url)
      : DEFAULT_COVER;

    return `
      <article class="game-card">
        <div class="card-cover">
          <img src="${coverSrc}" alt="${escapeHtml(game.title)}" onerror="this.src='${DEFAULT_COVER}'">
          <div class="cover-overlay">
            <span class="platform-tag">${escapeHtml(game.platform)}</span>
            <span class="rating-badge">★ ${Number(game.rating).toFixed(1)}</span>
          </div>
        </div>
        <div class="card-body">
          <span class="genre-label">${escapeHtml(game.genre)}</span>
          <h3 class="game-title">${escapeHtml(game.title)}</h3>
          <p class="game-desc">${escapeHtml(game.description)}</p>
          <div class="card-meta">
            <span>Lanzamiento: <strong>${game.release_year}</strong></span>
            <span>ID #${game.id}</span>
          </div>
          <div class="card-actions">
            <button class="btn-outline" onclick="openEditGame(${game.id})">Editar</button>
            <button class="btn-danger" onclick="deleteGame(${game.id})">Eliminar</button>
          </div>
        </div>
      </article>
    `;
  }).join("");
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

// 3. Crear o actualizar -> POST /games | PUT /games/{id}
openGameModalBtn.addEventListener("click", () => {
  gameForm.reset();
  document.getElementById("gameId").value = "";
  document.getElementById("gameModalTitle").textContent = "Registrar Videojuego";
  document.getElementById("saveGameBtn").textContent = "Guardar";
  openModal(gameModal);
});

window.openEditGame = function (id) {
  const game = currentGames.find((g) => g.id === id);
  if (!game) return;

  document.getElementById("gameId").value = game.id;
  document.getElementById("title").value = game.title;
  document.getElementById("platform").value = game.platform;
  document.getElementById("genre").value = game.genre;
  document.getElementById("release_year").value = game.release_year;
  document.getElementById("rating").value = game.rating;
  document.getElementById("image_url").value = game.image_url ?? "";
  document.getElementById("description").value = game.description;

  document.getElementById("gameModalTitle").textContent = `Editar Videojuego #${game.id}`;
  document.getElementById("saveGameBtn").textContent = "Actualizar";
  openModal(gameModal);
};

gameForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const id = document.getElementById("gameId").value;

  const payload = {
    title: document.getElementById("title").value.trim(),
    description: document.getElementById("description").value.trim(),
    release_year: parseInt(document.getElementById("release_year").value, 10),
    rating: parseFloat(document.getElementById("rating").value),
    genre: document.getElementById("genre").value.trim(),
    platform: document.getElementById("platform").value.trim(),
    image_url: document.getElementById("image_url").value.trim()
  };

  const url = id ? `${API_URL}/games/${id}` : `${API_URL}/games`;
  const method = id ? "PUT" : "POST";

  try {
    const res = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (!res.ok) {
      const errorMsg = Array.isArray(data.detail)
        ? data.detail.map((d) => `${d.loc[1]}: ${d.msg}`).join(" | ")
        : (data.message || data.detail || "Error al guardar");
      throw new Error(errorMsg);
    }

    closeModal(gameModal);
    showToast(data.message || "Operación completada.", "success");
    loadGames();
  } catch (err) {
    showToast(err.message, "error");
  }
});

// 4. Eliminar -> DELETE /games/{id}
window.deleteGame = async function (id) {
  if (!confirm(`¿Seguro que deseas eliminar el videojuego #${id}?`)) return;

  try {
    const res = await fetch(`${API_URL}/games/${id}`, { method: "DELETE" });
    const data = await res.json();
    if (!res.ok) throw new Error(data.message || "No se pudo eliminar");

    showToast(data.message || "Videojuego eliminado.", "success");
    loadGames();
  } catch (err) {
    showToast(err.message, "error");
  }
};

// Eventos de modales y botones
openLoginBtn.addEventListener("click", () => openModal(loginModal));
lockedLoginBtn.addEventListener("click", () => openModal(loginModal));
refreshBtn.addEventListener("click", loadGames);

document.querySelectorAll("[data-close]").forEach((btn) => {
  btn.addEventListener("click", () => {
    const target = document.getElementById(btn.getAttribute("data-close"));
    closeModal(target);
  });
});

// Inicialización
updateAuthUI();
if (jwtToken) loadGames();