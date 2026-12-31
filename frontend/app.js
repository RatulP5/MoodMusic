const API = "";
let songs = [];
let allSongs = [];

// 1. Show one screen and hide the others
function showScreen(screenId) {
  document.getElementById("view-home").classList.add("hidden");
  document.getElementById("view-recommended").classList.add("hidden");
  document.getElementById("view-detail").classList.add("hidden");
  document.getElementById("view-all").classList.add("hidden");

  document.getElementById(screenId).classList.remove("hidden");

  const sidebar = document.getElementById("sidebar");
  if (screenId === "view-recommended" || screenId === "view-all") {
    sidebar.classList.add("hidden");
  } else {
    sidebar.classList.remove("hidden");
  }
}

// 2. Build a list of clickable song cards
function drawSongList(containerId, songs, showNumbers) {
  const container = document.getElementById(containerId);
  container.innerHTML = "";

  for (let i = 0; i < songs.length; i++) {
    const song = songs[i];

    const card = document.createElement("div");
    card.className = "song-card";

    if (showNumbers) {
      const rank = document.createElement("span");
      rank.className = "song-rank";
      rank.textContent = (i + 1) + ".";
      card.appendChild(rank);
    }

    const img = document.createElement("img");
    img.className = "song-art";
    img.src = song.artwork || "";
    card.appendChild(img);

    const info = document.createElement("div");
    info.className = "song-info";

    const title = document.createElement("div");
    title.className = "song-title";
    title.textContent = song.name;

    const artist = document.createElement("div");
    artist.className = "song-artist";
    artist.textContent = song.artist;

    info.appendChild(title);
    info.appendChild(artist);
    card.appendChild(info);

    card.onclick = function () {
      openSong(song);
    };
    container.appendChild(card);
  }
}

// 3. Open the Song Detail screen
async function openSong(song) {
  document.getElementById("detail-art").src = song.artwork || "";
  document.getElementById("detail-title").textContent = song.name;
  document.getElementById("detail-artist").textContent = song.artist;
  document.getElementById("detail-lyrics").textContent = "Loading lyrics...";

  const audio = document.getElementById("detail-audio");
  const source = document.getElementById("detail-audio-src");

  if (song.preview) {
    source.src = song.preview;
    source.type = song.preview.endsWith(".mp3") ? "audio/mpeg" : "audio/mp4";
    audio.load();
    audio.play().catch(function () {});
  } else {
    source.src = "";
    audio.load();
  }

  showScreen("view-detail");

  // Fetch lyrics
  const lyricsUrl = API + "/tracks/" + encodeURIComponent(song.id) + "/lyrics";
  const lyricsRes = await fetch(lyricsUrl);
  if (lyricsRes.ok) {
    const lyricsData = await lyricsRes.json();
    document.getElementById("detail-lyrics").textContent =
      lyricsData.lyrics || "No lyrics found.";
  } else {
    document.getElementById("detail-lyrics").textContent = "Lyrics not found.";
  }

  // Fetch 10 similar songs
  const simUrl = API + "/tracks/" + encodeURIComponent(song.id) + "/similar?top_k=10";
  const simRes = await fetch(simUrl);
  if (simRes.ok) {
    const similarSongs = await simRes.json();
    document.getElementById("sidebar-title").textContent = "Similar";
    drawSongList("sidebar-list", similarSongs, true);
  }
}

// 4. Search recommendations by typed mood
async function searchMood(text) {
  if (text.trim() === "") {
    return;
  }

  const res = await fetch(API + "/recommend", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      text: text,
      top_k: 10
    })
  });

  const data = await res.json();
  document.getElementById("recommended-query").textContent = 'For: "' + text + '"';
  drawSongList("recommended-list", data.results, false);
  showScreen("view-recommended");
}

// 5. Go back to Home
function goHome() {
  document.getElementById("detail-audio").pause();
  document.getElementById("sidebar-title").textContent = "Discover";
  drawSongList("sidebar-list", songs, true);
  showScreen("view-home");
}

// 6. All Songs & live search
async function loadAllSongs() {
  const res = await fetch(API + "/songs");
  allSongs = await res.json();
}

document.getElementById("all-songs-btn").onclick = async function () {
  if (allSongs.length === 0) {
    await loadAllSongs();
  }
  document.getElementById("song-search-input").value = "";
  drawSongList("all-songs-list", allSongs, false);
  showScreen("view-all");
};

document.getElementById("song-search-input").oninput = function () {
  const query = this.value.toLowerCase();
  const matches = [];

  for (let i = 0; i < allSongs.length; i++) {
    const song = allSongs[i];
    const nameMatch = song.name.toLowerCase().includes(query);
    const artistMatch = song.artist.toLowerCase().includes(query);

    if (nameMatch || artistMatch) {
      matches.push(song);
    }
  }

  drawSongList("all-songs-list", matches, false);
};

// 7. Form & Back buttons
document.getElementById("mood-form").onsubmit = function (event) {
  event.preventDefault();
  const text = document.getElementById("mood-input").value;
  searchMood(text);
};

document.getElementById("back-home-1").onclick = goHome;
document.getElementById("back-home-2").onclick = goHome;
document.getElementById("back-home-3").onclick = goHome;

// 8. Load 50 songs on startup
async function loadHome() {
  const res = await fetch(API + "/home?limit=25");
  songs = await res.json();
  drawSongList("sidebar-list", songs, true);
}

loadHome();
document.getElementById("shuffle-btn").addEventListener("click", () => {
  loadHome();
});