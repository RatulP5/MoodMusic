const API = "http://127.0.0.1:8000";

const viewHome = document.getElementById("view-home");
const viewRecommended = document.getElementById("view-recommended");
const viewDetail = document.getElementById("view-detail");
const sidebar = document.getElementById("sidebar");
const sidebarTitle = document.getElementById("sidebar-title");
const sidebarList = document.getElementById("sidebar-list");
const recList = document.getElementById("recommended-list");

const moodForm = document.getElementById("mood-form");
const moodInput = document.getElementById("mood-input");
const micBtn = document.getElementById("mic-btn");

let popularTracks = [];

function showView(view) {
  viewHome.classList.add("hidden");
  viewRecommended.classList.add("hidden");
  viewDetail.classList.add("hidden");
  view.classList.remove("hidden");

  if (view === viewRecommended) {
    sidebar.classList.add("hidden");
  } else {
    sidebar.classList.remove("hidden");
  }
}

function renderCards(container, songs, showRank = false) {
  container.innerHTML = "";
  songs.forEach((song, idx) => {
    const card = document.createElement("div");
    card.className = "song-card";
    card.innerHTML = `
      ${showRank ? `<span class="song-rank">${idx + 1}.</span>` : ""}
      <img class="song-art" src="${song.artwork || ""}" alt="" />
      <div class="song-info">
        <div class="song-title">${song.name}</div>
        <div class="song-artist">${song.artist}</div>
      </div>
    `;
    card.addEventListener("click", () => openSong(song));
    container.appendChild(card);
  });
}

async function loadPopular() {
  const res = await fetch(`${API}/popular?limit=50`);
  popularTracks = await res.json();
  sidebarTitle.textContent = "Popular";
  renderCards(sidebarList, popularTracks, true);
}

async function runRecommend(text) {
  if (!text.trim()) return;
  const res = await fetch(`${API}/recommend`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text, target_v: 0.5, target_e: 0.5, top_k: 10 }),
  });
  const data = await res.json();
  renderCards(recList, data.results, false);
  showView(viewRecommended);
}

async function openSong(song) {
  document.getElementById("detail-art").src = song.artwork || "";
  document.getElementById("detail-title").textContent = song.name;
  document.getElementById("detail-artist").textContent = song.artist;
  const audio = document.getElementById("detail-audio");
  audio.src = song.preview || "";
  document.getElementById("detail-lyrics").textContent = "Loading lyrics...";

  showView(viewDetail);

  // Lazy load lyrics + similar 10 in parallel
  const [lyricsRes, simRes] = await Promise.all([
    fetch(`${API}/tracks/${encodeURIComponent(song.id)}/lyrics`),
    fetch(`${API}/tracks/${encodeURIComponent(song.id)}/similar?top_k=10`),
  ]);

  if (lyricsRes.ok) {
    const lData = await lyricsRes.json();
    document.getElementById("detail-lyrics").textContent = lData.lyrics || "No lyrics found.";
  } else {
    document.getElementById("detail-lyrics").textContent = "Lyrics not found.";
  }

  if (simRes.ok) {
    const simTracks = await simRes.json();
    sidebarTitle.textContent = "Similar";
    renderCards(sidebarList, simTracks, true);
  }
}

function goHome() {
  document.getElementById("detail-audio").pause();
  sidebarTitle.textContent = "Popular";
  renderCards(sidebarList, popularTracks, true);
  showView(viewHome);
}

moodForm.addEventListener("submit", (e) => {
  e.preventDefault();
  runRecommend(moodInput.value);
});

document.getElementById("back-home-1").addEventListener("click", goHome);
document.getElementById("back-home-2").addEventListener("click", goHome);

// Web Speech API (optional voice input)
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
if (!SpeechRecognition) {
  micBtn.disabled = true;
} else {
  const recognition = new SpeechRecognition();
  recognition.lang = "en-US";
  recognition.interimResults = false;

  micBtn.addEventListener("click", () => {
    recognition.start();
    micBtn.textContent = "...";
  });

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    moodInput.value = transcript;
    micBtn.textContent = "Mic";
    runRecommend(transcript);
  };

  recognition.onerror = () => (micBtn.textContent = "Mic");
  recognition.onend = () => (micBtn.textContent = "Mic");
}

loadPopular();