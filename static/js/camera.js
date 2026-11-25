const video = document.getElementById("video");
const canvas = document.getElementById("canvas");
const startBtn = document.getElementById("startBtn");
const detectBtn = document.getElementById("detectBtn");
const placeholder = document.getElementById("cameraPlaceholder");
const statusEl = document.getElementById("status");
const movieGrid = document.getElementById("movieGrid");
const resultTitle = document.getElementById("resultTitle");
const confidenceEl = document.getElementById("confidence");
let stream = null;

startBtn.addEventListener("click", async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({video: {facingMode: "user"}, audio: false});
    video.srcObject = stream;
    placeholder.hidden = true;
    detectBtn.disabled = false;
    startBtn.textContent = "Camera enabled";
    statusEl.textContent = "Camera ready. Click Detect emotion.";
  } catch (err) {
    statusEl.textContent = "Camera access was blocked or is unavailable. Allow camera permission in your browser.";
  }
});

detectBtn.addEventListener("click", async () => {
  if (!stream) return;
  detectBtn.disabled = true;
  statusEl.textContent = "Analyzing facial expression…";
  const ctx = canvas.getContext("2d");
  canvas.width = 320; canvas.height = 240;
  ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({image: canvas.toDataURL("image/jpeg", 0.85)})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Prediction failed.");
    resultTitle.textContent = `Movies for ${data.emotion.toLowerCase()} mood`;
    confidenceEl.textContent = `Model confidence: ${data.confidence}%`;
    statusEl.textContent = "Here are some movie ideas. Your expression may not reflect how you actually feel.";
    renderMovies(data.movies || []);
  } catch (err) {
    statusEl.textContent = err.message;
  } finally {
    detectBtn.disabled = false;
  }
});

function renderMovies(movies) {
  movieGrid.innerHTML = "";
  if (!movies.length) {
    movieGrid.innerHTML = '<p class="empty">No movies found. Add movies to the database to populate recommendations.</p>';
    return;
  }
  for (const movie of movies) {
    const card = document.createElement("article");
    card.className = "movie-card";

    const poster = movie.poster_url
  ? `<img
       class="poster"
       src="${escapeHtml(movie.poster_url)}"
       alt="${escapeHtml(movie.title)} poster"
       style="width:100%;height:300px;object-fit:cover"
       onerror="this.style.display='none';this.nextElementSibling.style.display='flex'"
     >
     <div class="poster" style="display:none">🎬</div>`
  : `<div class="poster">🎬</div>`;
    // const poster = movie.poster_url
    //   ? `<img class="poster" src="${escapeHtml(movie.poster_url)}" alt="${escapeHtml(movie.title)} poster" style="width:100%;object-fit:cover">`
    //   : `<div class="poster">🎬</div>`;
    // card.innerHTML = `${poster}<div class="movie-info"><h3>${escapeHtml(movie.title)}</h3><div class="genres">${escapeHtml((movie.genres || "").replaceAll("|", " · "))}</div><p>${escapeHtml(movie.overview || "Discover this movie.")}</p></div>`;
    const movieLink = safeMovieLink(movie.movie_link);

const watchButton = movieLink
  ? `<a href="${escapeHtml(movieLink)}"
       target="_blank"
       rel="noopener noreferrer"
       class="watch-btn">
       ▶ Watch Trailer
     </a>`
  : "";

  function safeMovieLink(value) {
  if (!value) return "";

  try {
    const url = new URL(value);
    return ["http:", "https:"].includes(url.protocol)
      ? url.href
      : "";
  } catch {
    return "";
  }
}

card.innerHTML = `
  ${poster}
  <div class="movie-info">
    <h3>${escapeHtml(movie.title)}</h3>
    <div class="genres">
      ${escapeHtml((movie.genres || "").replaceAll("|", " · "))}
    </div>
    <p>${escapeHtml(movie.overview || "Discover this movie.")}</p>
    ${watchButton}
  </div>
`;
    movieGrid.appendChild(card);
  }
}
function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, ch => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
}
