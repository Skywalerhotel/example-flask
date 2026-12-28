from flask import Flask, request, Response, render_template_string, url_for
import requests, urllib.parse

app = Flask(__name__)

# ================= HOME PAGE =================

HOME_HTML = """
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Stream Proxy</title>
<style>
body{
    margin:0;
    height:100vh;
    display:flex;
    justify-content:center;
    align-items:center;
    background:linear-gradient(135deg,#0f172a,#1e293b);
    font-family:Arial, sans-serif;
}
.card{
    background:#111827;
    padding:30px;
    border-radius:16px;
    box-shadow:0 10px 30px rgba(0,0,0,0.4);
    width:90%;
    max-width:500px;
}
h2{color:white;margin-bottom:20px;text-align:center}
input{
    width:100%;
    padding:12px;
    border-radius:10px;
    border:none;
    margin-bottom:15px;
    background:#1f2937;
    color:white;
    box-sizing:border-box;
}
button{
    width:100%;
    padding:12px;
    border:none;
    border-radius:10px;
    background:#2563eb;
    color:white;
    font-weight:bold;
    cursor:pointer;
}
button:hover{background:#1d4ed8}
.vessel-link{display:block;text-align:center;text-decoration:none;background:#0f9d78;color:white;padding:13px;border-radius:10px;font-weight:bold;margin-bottom:16px}.vessel-link:hover{background:#087f62}
</style>
</head>
<body>
<div class="card">
<h2>Media & Vessel Tools</h2>
<a href="{{ url_for('vessel_schedule') }}" class="vessel-link">🚢 Vessel Schedule</a>
<h3 style="color:white;text-align:center;margin:22px 0 12px">Video Player</h3>
<form method="get" action="{{ url_for('show_player') }}">
<input type="text" name="url" placeholder="https://example.com/video.mp4" required>
<button type="submit">Play Video</button>
</form>
</div>
</body>
</html>
"""

# ================= PLAYER PAGE =================

VIDEO_PLAYER_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>pasan Video Player</title>
<style>
  * { box-sizing: border-box; user-select: none; -webkit-user-select: none; }
  body {
    margin: 0;
    background: #0f0f0f;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    font-family: Roboto, Arial, sans-serif;
    color: #fff;
  }

  .player {
    width: 96%;
    max-width: 1080px;
    aspect-ratio: 16 / 9;
    background: #000;
    border-radius: 12px;
    overflow: hidden;
    position: relative;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.65);
    -webkit-touch-callout: none;
    touch-action: manipulation;
  }

  video {
    width: 100%;
    height: 100%;
    display: block;
    object-fit: contain;
    background: #000;
    pointer-events: none;
    -webkit-touch-callout: none;
  }

  /* Top Title Gradient */
  .top-bar {
    position: absolute;
    top: 0; left: 0; right: 0;
    padding: 14px 18px;
    background: linear-gradient(to bottom, rgba(0,0,0,0.75), transparent);
    font-size: 15px;
    font-weight: 500;
    transition: opacity 0.25s;
    pointer-events: none;
    z-index: 3;
  }

  /* Loader */
  .loader {
    position: absolute;
    top: 50%; left: 50%;
    transform: translate(-50%, -50%);
    width: 52px; height: 52px;
    border: 4px solid rgba(255,255,255,0.2);
    border-top: 4px solid #ff0000;
    border-radius: 50%;
    animation: spin 0.9s linear infinite;
    display: none;
    z-index: 4;
    pointer-events: none;
  }
  @keyframes spin { 100% { transform: translate(-50%, -50%) rotate(360deg); } }

  /* 2x Hold Speed Pill */
  .speed-pill {
    position: absolute;
    top: 18px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0, 0, 0, 0.78);
    color: #fff;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.3px;
    opacity: 0;
    transition: opacity 0.15s;
    pointer-events: none;
    z-index: 5;
  }
  .speed-pill.show { opacity: 1; }

  /* Double Tap Seek Indicator */
  .seek-indicator {
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    font-size: 20px;
    font-weight: 600;
    color: #fff;
    background: rgba(0, 0, 0, 0.55);
    padding: 16px 22px;
    border-radius: 40px;
    opacity: 0;
    transition: opacity 0.2s ease, transform 0.2s ease;
    pointer-events: none;
    z-index: 4;
  }
  .seek-indicator.left { left: 12%; }
  .seek-indicator.right { right: 12%; }
  .seek-show { opacity: 1; transform: translateY(-50%) scale(1.08); }

  /* Bottom Controls */
  .controls {
    position: absolute;
    bottom: 0; left: 0; right: 0;
    background: linear-gradient(to top, rgba(0,0,0,0.88) 0%, rgba(0,0,0,0.45) 60%, transparent 100%);
    padding: 24px 14px 10px;
    transition: opacity 0.25s;
    z-index: 6;
  }
  .hide { opacity: 0; pointer-events: none; }

  /* YouTube Seek Bar */
  .progress-wrap {
    position: relative;
    height: 20px;
    display: flex;
    align-items: center;
    cursor: pointer;
    margin-bottom: 6px;
    touch-action: none;
  }
  .progress {
    position: relative;
    width: 100%;
    height: 3.5px;
    background: rgba(255, 255, 255, 0.25);
    transition: height 0.12s ease;
  }
  .progress-wrap:hover .progress,
  .progress-wrap.dragging .progress {
    height: 5.5px;
  }
  .buffered {
    position: absolute;
    top: 0; left: 0; height: 100%;
    background: rgba(255, 255, 255, 0.45);
    width: 0%;
  }
  .played {
    position: absolute;
    top: 0; left: 0; height: 100%;
    background: #ff0000;
    width: 0%;
  }
  .scrubber {
    position: absolute;
    top: 50%;
    left: 0%;
    width: 13px; height: 13px;
    background: #ff0000;
    border-radius: 50%;
    transform: translate(-50%, -50%) scale(0);
    transition: transform 0.12s ease;
    pointer-events: none;
  }
  .progress-wrap:hover .scrubber,
  .progress-wrap.dragging .scrubber {
    transform: translate(-50%, -50%) scale(1);
  }
  .hover-time {
    position: absolute;
    bottom: 22px;
    transform: translateX(-50%);
    background: rgba(0, 0, 0, 0.85);
    color: #fff;
    font-size: 12px;
    padding: 3px 7px;
    border-radius: 4px;
    display: none;
    pointer-events: none;
  }

  /* Control Buttons Row */
  .row {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .left, .right {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .btn {
    background: none;
    border: none;
    color: #fff;
    width: 36px; height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    border-radius: 50%;
    position: relative;
    padding: 0;
  }
  .btn:hover { background: rgba(255, 255, 255, 0.14); }
  .btn svg { width: 22px; height: 22px; fill: #fff; }
  .btn.active::after {
    content: "";
    position: absolute;
    bottom: 4px;
    width: 18px;
    height: 2.5px;
    background: #ff0000;
    border-radius: 2px;
  }

  .vol-group {
    display: flex;
    align-items: center;
    gap: 4px;
  }
  .vol-slider {
    width: 0;
    opacity: 0;
    accent-color: #fff;
    cursor: pointer;
    transition: width 0.2s ease, opacity 0.2s ease;
  }
  .vol-group:hover .vol-slider,
  .vol-slider:focus {
    width: 68px;
    opacity: 1;
  }

  .time {
    font-size: 13px;
    color: #e5e5e5;
    margin-left: 4px;
    font-variant-numeric: tabular-nums;
  }

  select.speed-select {
    background: rgba(255,255,255,0.12);
    color: #fff;
    border: none;
    border-radius: 4px;
    padding: 4px 6px;
    font-size: 12px;
    cursor: pointer;
    outline: none;
  }
  select.speed-select option { background: #181818; color: #fff; }

  /* Popup Menus (Audio & Subtitles) */
  .popup-menu {
    position: absolute;
    bottom: 58px;
    right: 16px;
    background: rgba(24, 24, 24, 0.96);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 10px;
    min-width: 200px;
    padding: 6px 0;
    display: none;
    z-index: 10;
    box-shadow: 0 8px 24px rgba(0,0,0,0.6);
  }
  .popup-menu.open { display: block; }
  .popup-header {
    font-size: 12px;
    font-weight: 600;
    color: #aaa;
    padding: 6px 14px;
    border-bottom: 1px solid rgba(255,255,255,0.1);
    margin-bottom: 4px;
  }
  .popup-item {
    padding: 8px 14px;
    font-size: 13px;
    cursor: pointer;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .popup-item:hover { background: rgba(255,255,255,0.1); }
  .popup-item.selected { color: #ff4e45; font-weight: 600; }

  /* Fullscreen */
  .player:fullscreen {
    width: 100vw !important;
    height: 100vh !important;
    max-width: none !important;
    border-radius: 0 !important;
  }
</style>
</head>
<body>

<div class="player" id="player">
  <video id="video"
    src="{{ url_for('stream_video', url=video_url_encoded) }}"
    autoplay playsinline preload="auto" crossorigin="anonymous"></video>

  <div class="top-bar" id="topBar">pasan video player</div>
  <div class="loader" id="loader"></div>
  <div class="speed-pill" id="speedPill">2x ⏩</div>
  <div class="seek-indicator left" id="seekLeft">⏪ 10s</div>
  <div class="seek-indicator right" id="seekRight">10s ⏩</div>

  <!-- Subtitle Menu -->
  <div class="popup-menu" id="subMenu">
    <div class="popup-header">Subtitles / CC</div>
    <div id="subList"></div>
    <div class="popup-item" id="uploadSubBtn">➕ Load .vtt / .srt file</div>
    <input type="file" id="subFileInput" accept=".vtt,.srt" style="display:none">
  </div>

  <!-- Audio Track Menu -->
  <div class="popup-menu" id="audioMenu">
    <div class="popup-header">Audio Track</div>
    <div id="audioList"></div>
  </div>

  <div class="controls" id="controls">
    <div class="progress-wrap" id="progressWrap">
      <div class="hover-time" id="hoverTime">0:00</div>
      <div class="progress" id="progress">
        <div class="buffered" id="buffered"></div>
        <div class="played" id="played"></div>
        <div class="scrubber" id="scrubber"></div>
      </div>
    </div>

    <div class="row">
      <div class="left">
        <button class="btn" id="playPause" title="Play/Pause (Space)">
          <svg id="playIcon" viewBox="0 0 24 24"><path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/></svg>
        </button>

        <div class="vol-group">
          <button class="btn" id="mute" title="Mute (M)">
            <svg id="volIcon" viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02zM14 3.23v2.06c2.89.86 5 3.54 5 6.71s-2.11 5.85-5 6.71v2.06c4.01-.91 7-4.49 7-8.77s-2.99-7.86-7-8.77z"/></svg>
          </button>
          <input type="range" class="vol-slider" id="volume" min="0" max="1" step="0.05" value="1">
        </div>

        <span class="time"><span id="current">0:00</span> / <span id="duration">0:00</span></span>
      </div>

      <div class="right">
        <button class="btn" id="subBtn" title="Subtitles / CC">
          <svg viewBox="0 0 24 24"><path d="M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zM4 12h4v2H4v-2zm10 6H4v-2h10v2zm6 0h-4v-2h4v2zm0-4H10v-2h10v2z"/></svg>
        </button>

        <button class="btn" id="audioBtn" title="Audio Track">
          <svg viewBox="0 0 24 24"><path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z"/></svg>
        </button>

        <select class="speed-select" id="speed" title="Playback Speed">
          <option value="0.5">0.5x</option>
          <option value="1" selected>1x</option>
          <option value="1.25">1.25x</option>
          <option value="1.5">1.5x</option>
          <option value="2">2x</option>
        </select>

        <button class="btn" id="pip" title="Picture-in-Picture">
          <svg viewBox="0 0 24 24"><path d="M19 11h-8v6h8v-6zm4 8V4.98C23 3.88 22.1 3 21 3H3c-1.1 0-2 .88-2 1.98V19c0 1.1.9 2 2 2h18c1.1 0 2-.9 2-2zm-2 .02H3V4.97h18v14.05z"/></svg>
        </button>

        <button class="btn" id="fullscreen" title="Fullscreen (F)">
          <svg viewBox="0 0 24 24"><path d="M7 14H5v5h5v-2H7v-3zm-2-4h2V7h3V5H5v5zm12 7h-3v2h5v-5h-2v3zM14 5v2h3v3h2V5h-5z"/></svg>
        </button>
      </div>
    </div>
  </div>
</div>

<script>
const video = document.getElementById("video");
const player = document.getElementById("player");
const topBar = document.getElementById("topBar");
const loader = document.getElementById("loader");
const controls = document.getElementById("controls");
const progressWrap = document.getElementById("progressWrap");
const played = document.getElementById("played");
const buffered = document.getElementById("buffered");
const scrubber = document.getElementById("scrubber");
const hoverTime = document.getElementById("hoverTime");
const playPause = document.getElementById("playPause");
const playIcon = document.getElementById("playIcon");
const muteBtn = document.getElementById("mute");
const volume = document.getElementById("volume");
const speed = document.getElementById("speed");
const fullscreen = document.getElementById("fullscreen");
const pip = document.getElementById("pip");
const current = document.getElementById("current");
const duration = document.getElementById("duration");
const speedPill = document.getElementById("speedPill");
const seekLeft = document.getElementById("seekLeft");
const seekRight = document.getElementById("seekRight");

const subBtn = document.getElementById("subBtn");
const subMenu = document.getElementById("subMenu");
const subList = document.getElementById("subList");
const uploadSubBtn = document.getElementById("uploadSubBtn");
const subFileInput = document.getElementById("subFileInput");

const audioBtn = document.getElementById("audioBtn");
const audioMenu = document.getElementById("audioMenu");
const audioList = document.getElementById("audioList");

let hideTimer;
let isDragging = false;

/* Block browser long-press / right-click menu */
player.addEventListener("contextmenu", (e) => e.preventDefault());

const PLAY_SVG = '<path d="M8 5v14l11-7z"/>';
const PAUSE_SVG = '<path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>';

function updatePlayIcon() {
  playIcon.innerHTML = video.paused ? PLAY_SVG : PAUSE_SVG;
}

function togglePlay() {
  if (video.paused) video.play();
  else video.pause();
  updatePlayIcon();
}

playPause.onclick = togglePlay;
video.onplay = () => { updatePlayIcon(); showControls(); };
video.onpause = () => { updatePlayIcon(); showControls(); };

/* Loader */
video.onwaiting = () => loader.style.display = "block";
video.onplaying = () => loader.style.display = "none";
video.oncanplay = () => loader.style.display = "none";

/* Time & Progress */
function format(t) {
  if (isNaN(t)) return "0:00";
  const h = Math.floor(t / 3600);
  const m = Math.floor((t % 3600) / 60);
  const s = Math.floor(t % 60).toString().padStart(2, "0");
  return h > 0 ? `${h}:${m.toString().padStart(2, "0")}:${s}` : `${m}:${s}`;
}

video.ontimeupdate = () => {
  if (!isDragging && video.duration) {
    const pct = (video.currentTime / video.duration) * 100;
    played.style.width = pct + "%";
    scrubber.style.left = pct + "%";
    current.textContent = format(video.currentTime);
  }
};

video.onloadedmetadata = () => {
  duration.textContent = format(video.duration);
  renderAudioTracks();
  renderSubTracks();
};

video.onprogress = () => {
  if (video.buffered.length > 0 && video.duration) {
    const end = video.buffered.end(video.buffered.length - 1);
    buffered.style.width = (end / video.duration * 100) + "%";
  }
};

/* YouTube-Style Seek Bar (Smooth Tap + Drag Seeking) */
let seekTargetTime = 0;

function getSeekRatio(e) {
  const rect = progressWrap.getBoundingClientRect();
  return Math.min(Math.max((e.clientX - rect.left) / rect.width, 0), 1);
}

function updateSeekUI(e) {
  if (!video.duration) return;
  const ratio = getSeekRatio(e);
  seekTargetTime = ratio * video.duration;
  played.style.width = (ratio * 100) + "%";
  scrubber.style.left = (ratio * 100) + "%";
  current.textContent = format(seekTargetTime);
  hoverTime.style.display = "block";
  hoverTime.style.left = (ratio * 100) + "%";
  hoverTime.textContent = format(seekTargetTime);
}

progressWrap.addEventListener("pointerdown", (e) => {
  e.stopPropagation();
  isDragging = true;
  progressWrap.classList.add("dragging");
  progressWrap.setPointerCapture(e.pointerId);
  updateSeekUI(e);
});

progressWrap.addEventListener("pointermove", (e) => {
  if (!video.duration) return;
  if (isDragging) {
    updateSeekUI(e);
  } else {
    const ratio = getSeekRatio(e);
    hoverTime.style.display = "block";
    hoverTime.style.left = (ratio * 100) + "%";
    hoverTime.textContent = format(ratio * video.duration);
  }
});

function finishSeek(e) {
  if (!isDragging) return;
  e.stopPropagation();
  if (video.duration) {
    video.currentTime = seekTargetTime;
  }
  isDragging = false;
  progressWrap.classList.remove("dragging");
  hoverTime.style.display = "none";
}

progressWrap.addEventListener("pointerup", finishSeek);
progressWrap.addEventListener("pointercancel", finishSeek);
progressWrap.addEventListener("click", (e) => e.stopPropagation());
progressWrap.addEventListener("pointerleave", () => {
  if (!isDragging) hoverTime.style.display = "none";
});

/* Volume */
volume.oninput = () => {
  video.volume = volume.value;
  video.muted = volume.value == 0;
};
muteBtn.onclick = () => {
  video.muted = !video.muted;
  volume.value = video.muted ? 0 : (video.volume || 1);
};

/* Speed */
speed.onchange = () => video.playbackRate = parseFloat(speed.value);

/* Fullscreen & PiP */
fullscreen.onclick = () => {
  if (!document.fullscreenElement) player.requestFullscreen();
  else document.exitFullscreen();
};
pip.onclick = async () => {
  if (document.pictureInPictureElement) document.exitPictureInPicture();
  else if (video.requestPictureInPicture) await video.requestPictureInPicture();
};

/* ===== HOLD RIGHT SIDE FOR 2x SPEED ===== */
let holdTimer = null;
let isHoldingSpeed = false;
let prevSpeed = 1;
let suppressNextClick = false;

player.addEventListener("pointerdown", (e) => {
  if (e.target.closest(".controls") || e.target.closest(".popup-menu")) return;
  const rect = player.getBoundingClientRect();
  const isRightSide = (e.clientX - rect.left) > (rect.width / 2);

  if (isRightSide) {
    holdTimer = setTimeout(() => {
      isHoldingSpeed = true;
      suppressNextClick = true;
      prevSpeed = video.playbackRate;
      video.playbackRate = 2;
      speedPill.classList.add("show");
    }, 300);
  }
});

function stopHoldSpeed() {
  clearTimeout(holdTimer);
  if (isHoldingSpeed) {
    video.playbackRate = prevSpeed;
    speedPill.classList.remove("show");
    isHoldingSpeed = false;
  }
}

player.addEventListener("pointerup", stopHoldSpeed);
player.addEventListener("pointerleave", stopHoldSpeed);
player.addEventListener("pointercancel", stopHoldSpeed);

/* ===== DOUBLE TAP 10s SEEK & SINGLE CLICK PLAY/PAUSE ===== */
let lastTap = 0;
let clickTimer = null;

player.addEventListener("click", (e) => {
  if (e.target.closest(".controls") || e.target.closest(".popup-menu")) return;
  closeMenus();

  if (suppressNextClick) {
    suppressNextClick = false;
    return;
  }

  const now = Date.now();
  const tapGap = now - lastTap;
  lastTap = now;

  if (tapGap < 300 && tapGap > 0) {
    clearTimeout(clickTimer);
    const rect = player.getBoundingClientRect();
    const x = e.clientX - rect.left;
    if (x < rect.width / 2) {
      video.currentTime = Math.max(0, video.currentTime - 10);
      animateSeek(seekLeft);
    } else {
      video.currentTime = Math.min(video.duration || 0, video.currentTime + 10);
      animateSeek(seekRight);
    }
  } else {
    clickTimer = setTimeout(() => togglePlay(), 240);
  }
});

function animateSeek(el) {
  el.classList.add("seek-show");
  setTimeout(() => el.classList.remove("seek-show"), 400);
}

/* ===== SUBTITLES (CC) ===== */
function renderSubTracks() {
  subList.innerHTML = "";
  const tracks = Array.from(video.textTracks);
  const offItem = document.createElement("div");
  const anyShowing = tracks.some(t => t.mode === "showing");
  offItem.className = "popup-item" + (!anyShowing ? " selected" : "");
  offItem.textContent = "Off";
  offItem.onclick = () => {
    tracks.forEach(t => t.mode = "disabled");
    subBtn.classList.remove("active");
    renderSubTracks();
    closeMenus();
  };
  subList.appendChild(offItem);

  tracks.forEach((track, i) => {
    const item = document.createElement("div");
    item.className = "popup-item" + (track.mode === "showing" ? " selected" : "");
    item.textContent = track.label || `Subtitle ${i + 1}`;
    item.onclick = () => {
      tracks.forEach((t, idx) => t.mode = idx === i ? "showing" : "disabled");
      subBtn.classList.add("active");
      renderSubTracks();
      closeMenus();
    };
    subList.appendChild(item);
  });
}

uploadSubBtn.onclick = () => subFileInput.click();
subFileInput.onchange = (e) => {
  const file = e.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    let text = reader.result;
    if (file.name.toLowerCase().endsWith(".srt")) {
      text = "WEBVTT\\n\\n" + text
        .replace(/\\r+/g, "")
        .replace(/(\\d{2}:\\d{2}:\\d{2}),(\\d{3})/g, "$1.$2");
    }
    const blob = new Blob([text], { type: "text/vtt" });
    const url = URL.createObjectURL(blob);
    const trackEl = document.createElement("track");
    trackEl.kind = "subtitles";
    trackEl.label = file.name;
    trackEl.src = url;
    trackEl.default = true;
    video.appendChild(trackEl);

    Array.from(video.textTracks).forEach(t => t.mode = "disabled");
    trackEl.track.mode = "showing";
    subBtn.classList.add("active");
    renderSubTracks();
    closeMenus();
  };
  reader.readAsText(file);
  subFileInput.value = "";
};

/* ===== AUDIO TRACK SWITCHER ===== */
function renderAudioTracks() {
  audioList.innerHTML = "";
  const tracks = video.audioTracks;

  if (!tracks || tracks.length <= 1) {
    const item = document.createElement("div");
    item.className = "popup-item selected";
    item.textContent = "Default Audio";
    audioList.appendChild(item);
    return;
  }

  for (let i = 0; i < tracks.length; i++) {
    const t = tracks[i];
    const item = document.createElement("div");
    item.className = "popup-item" + (t.enabled ? " selected" : "");
    item.textContent = t.label || t.language || `Audio Track ${i + 1}`;
    item.onclick = () => {
      for (let j = 0; j < tracks.length; j++) {
        tracks[j].enabled = (j === i);
      }
      renderAudioTracks();
      closeMenus();
    };
    audioList.appendChild(item);
  }
}

/* Menus Toggle */
function closeMenus() {
  subMenu.classList.remove("open");
  audioMenu.classList.remove("open");
}

subBtn.onclick = (e) => {
  e.stopPropagation();
  const isOpen = subMenu.classList.contains("open");
  closeMenus();
  if (!isOpen) { renderSubTracks(); subMenu.classList.add("open"); }
};

audioBtn.onclick = (e) => {
  e.stopPropagation();
  const isOpen = audioMenu.classList.contains("open");
  closeMenus();
  if (!isOpen) { renderAudioTracks(); audioMenu.classList.add("open"); }
};

/* Keyboard Shortcuts */
document.onkeydown = (e) => {
  if (e.code === "Space") { e.preventDefault(); togglePlay(); }
  if (e.code === "ArrowRight") video.currentTime += 10;
  if (e.code === "ArrowLeft") video.currentTime -= 10;
  if (e.key.toLowerCase() === "f") fullscreen.click();
  if (e.key.toLowerCase() === "m") muteBtn.click();
};

/* Auto Hide Controls */
function showControls() {
  controls.classList.remove("hide");
  topBar.classList.remove("hide");
  clearTimeout(hideTimer);
  if (!video.paused) {
    hideTimer = setTimeout(() => {
      if (!subMenu.classList.contains("open") && !audioMenu.classList.contains("open")) {
        controls.classList.add("hide");
        topBar.classList.add("hide");
      }
    }, 3000);
  }
}
player.onmousemove = showControls;
player.ontouchstart = showControls;

/* 60s Forward Buffer */
setInterval(() => {
  if (video.buffered.length > 0 && video.duration) {
    const end = video.buffered.end(video.buffered.length - 1);
    if ((end - video.currentTime) < 60 && end < video.duration) {
      video.preload = "auto";
    }
  }
}, 4000);
</script>
</body>
</html>
"""

# ================= FLASK ROUTES =================

@app.route('/')
def home():
    return render_template_string(HOME_HTML)

@app.route('/player')
def show_player():
    url = request.args.get('url')
    if not url:
        return "No URL provided", 400
    encoded = urllib.parse.quote(url)
    return render_template_string(VIDEO_PLAYER_HTML, video_url_encoded=encoded)

@app.route('/stream')
def stream_video():
    encoded = request.args.get('url')
    if not encoded:
        return "Missing URL", 400

    video_url = urllib.parse.unquote(encoded)
    range_header = request.headers.get('Range')

    headers = {'User-Agent': 'Mozilla/5.0'}
    if range_header:
        headers['Range'] = range_header

    upstream = requests.get(video_url, headers=headers, stream=True)

    # Filter out hop-by-hop headers to prevent chunking/seeking glitches
    excluded = {'content-encoding', 'content-length', 'transfer-encoding', 'connection'}
    resp_headers = {
        k: v for k, v in upstream.headers.items()
        if k.lower() not in excluded
    }
    if 'Content-Length' in upstream.headers:
        resp_headers['Content-Length'] = upstream.headers['Content-Length']
    resp_headers.setdefault('Accept-Ranges', 'bytes')

    def generate():
        try:
            for chunk in upstream.iter_content(chunk_size=32768):
                if chunk:
                    yield chunk
        finally:
            upstream.close()

    return Response(generate(), status=upstream.status_code, headers=resp_headers)


# ================= SAGT VESSEL SCHEDULE =================
# Uses the public SAGT ePort report. No undocumented third-party API is assumed.
from datetime import datetime
from html.parser import HTMLParser
import re

SAGT_REPORT_URL = "https://eport.sagt.com.lk/PageTemplates/User/Reports/Tmp_FDateFT_TDateTT_Public.aspx?RptFId=202"
SAGT_SCHEDULE_URL = "https://www.sagt.com.lk/vessel-schedule.html"


class _ScheduleTableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.table, self.row, self.cell = [], None, None, None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = []
        elif tag == "tr" and self.table is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = ""

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join(self.cell.split()))
            self.cell = None
        elif tag == "tr" and self.row is not None and self.table is not None:
            if self.row:
                self.table.append(self.row)
            self.row = None
        elif tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None


def _header_key(value):
    value = re.sub(r"[^a-z]", "", (value or "").lower())
    if value in ("ship", "vessel", "shipname", "vesselname"):
        return "ship_name"
    return value if value in ("eta", "ata", "etd", "atd") else ""


def _parse_schedule_tables(html):
    parser = _ScheduleTableParser()
    parser.feed(html or "")
    output = []
    for table in parser.tables:
        header = None
        positions = {}
        for i, row in enumerate(table[:6]):
            mapped = {_header_key(v): j for j, v in enumerate(row) if _header_key(v)}
            if "ship_name" in mapped and any(k in mapped for k in ("eta", "ata", "etd", "atd")):
                header, positions = i, mapped
                break
        if header is None:
            continue
        for row in table[header + 1:]:
            record = {}
            for key in ("ship_name", "eta", "ata", "etd", "atd"):
                pos = positions.get(key)
                record[key] = row[pos].strip() if pos is not None and pos < len(row) else ""
            if any(record.values()):
                output.append(record)
    seen, unique = set(), []
    for row in output:
        key = tuple(row[k] for k in ("ship_name", "eta", "ata", "etd", "atd"))
        if key not in seen:
            seen.add(key)
            unique.append(row)
    return unique


def _fetch_sagt_schedule(from_date, to_date):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Linux; Android 10) AppleWebKit/537.36 Chrome/120.0 Mobile Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,*/*"
    })
    response = session.get(SAGT_REPORT_URL, timeout=25)
    response.raise_for_status()
    html = response.text

    # A few SAGT report deployments return the result table directly.
    rows = _parse_schedule_tables(html)
    if rows:
        return rows

    # Try a WebForms postback using the hidden state and date-named controls.
    hidden = {}
    for tag in re.findall(r"<input\b[^>]*>", html, flags=re.I):
        if re.search(r"type=['\"]hidden['\"]", tag, flags=re.I):
            name = re.search(r"name=['\"]([^'\"]+)['\"]", tag, flags=re.I)
            value = re.search(r"value=['\"]([^'\"]*)['\"]", tag, flags=re.I)
            if name:
                hidden[name.group(1)] = value.group(1) if value else ""

    from_display = datetime.strptime(from_date, "%Y-%m-%d").strftime("%d-%b-%Y")
    to_display = datetime.strptime(to_date, "%Y-%m-%d").strftime("%d-%b-%Y")
    date_names = []
    for tag in re.findall(r"<input\b[^>]*>", html, flags=re.I):
        name = re.search(r"name=['\"]([^'\"]+)['\"]", tag, flags=re.I)
        ident = re.search(r"id=['\"]([^'\"]+)['\"]", tag, flags=re.I)
        label = ((name.group(1) if name else "") + " " + (ident.group(1) if ident else "")).lower()
        if name and ("date" in label):
            date_names.append(name.group(1))
    for i, name in enumerate(date_names[:2]):
        hidden[name] = from_display if i == 0 else to_display

    action = re.search(r"<form[^>]*action=['\"]([^'\"]*)['\"]", html, flags=re.I)
    post_url = urllib.parse.urljoin(SAGT_REPORT_URL, action.group(1)) if action else SAGT_REPORT_URL
    if hidden:
        posted = session.post(post_url, data=hidden, timeout=30)
        posted.raise_for_status()
        rows = _parse_schedule_tables(posted.text)
        if rows:
            return rows

    # Also inspect report iframe content if present.
    for frame in re.findall(r"<iframe[^>]+src=['\"]([^'\"]+)['\"]", html, flags=re.I):
        frame_response = session.get(urllib.parse.urljoin(SAGT_REPORT_URL, frame), timeout=25)
        if frame_response.ok:
            rows = _parse_schedule_tables(frame_response.text)
            if rows:
                return rows

    raise RuntimeError(
        "SAGT did not return a readable result table. Its ASP.NET report may use "
        "a JavaScript/AJAX request that needs its current request parameters. "
        "Use the Open official SAGT link to check the live report."
    )


VESSEL_HTML = """
<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SAGT Vessel Schedule</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0b1220;color:#e8eef8;font-family:Arial,sans-serif}
header{padding:22px 18px;background:linear-gradient(120deg,#073b70,#075985)}
header a{color:#d9efff;text-decoration:none;font-size:14px}h1{margin:12px 0 5px;font-size:25px}
.sub,.count{color:#b9cde0;font-size:13px}main{max-width:1100px;margin:22px auto;padding:0 14px}
.panel{background:#121e30;border:1px solid #263a55;border-radius:16px;padding:17px;margin-bottom:18px}
.filters{display:grid;grid-template-columns:1fr 1fr auto;gap:12px;align-items:end}
label{display:block;font-size:13px;color:#b9c9dc;margin-bottom:7px}
input{width:100%;padding:13px;border-radius:9px;border:1px solid #40536d;background:#0a1423;color:white;font-size:15px}
button,.action{border:0;border-radius:9px;padding:13px 18px;background:#0879c9;color:white;font-weight:bold;cursor:pointer;text-decoration:none;display:inline-block}
button:disabled{opacity:.6}.actions{display:flex;gap:9px;flex-wrap:wrap;margin-top:14px}
.secondary{background:#253b55}.green{background:#087e63}.status{margin-top:12px;color:#a9c5df;font-size:13px;line-height:1.5}
.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;min-width:650px}
th,td{padding:13px 12px;border-bottom:1px solid #2a3b51;text-align:left;white-space:nowrap}
th{background:#18314c;color:#d9edff;font-size:13px}td{font-size:14px}
.empty{text-align:center;color:#aabbd0;padding:30px}.error{color:#ffb4b4}
@media(max-width:650px){.filters{grid-template-columns:1fr}.filters button{width:100%}main{margin-top:14px}}
@media print{body{background:white;color:#111}header{background:white;color:#111;padding:0 0 12px}
header a,.filters,.actions,.status{display:none!important}main{max-width:none;margin:0;padding:0}
.panel{background:white;border:0;padding:0}table{min-width:0}th{background:#e8edf2!important;color:#111!important}
th,td{border:1px solid #bbb;color:#111;padding:8px}}
</style></head><body>
<header><a href="/">← Back to Media Tools</a><h1>🚢 SAGT Vessel Schedule</h1>
<div class="sub">ETA · ATA · ETD · ATD · Ship Name</div></header>
<main><section class="panel"><form id="searchForm"><div class="filters">
<div><label for="fromDate">From date</label><input id="fromDate" type="date" required></div>
<div><label for="toDate">To date</label><input id="toDate" type="date" required></div>
<button id="searchBtn">Search SAGT</button></div></form>
<div class="actions"><button class="secondary" type="button" id="todayBtn">Today</button>
<button class="secondary" type="button" id="tomorrowBtn">Tomorrow</button>
<button class="green" type="button" onclick="window.print()">Print results</button>
<a class="action secondary" href="{{ official_url }}" target="_blank" rel="noopener">Open official SAGT</a></div>
<div id="status" class="status">Today and tomorrow are filled automatically.</div></section>
<section class="panel"><p id="count" class="count">No results loaded</p><div class="table-wrap">
<table><thead><tr><th>Ship Name</th><th>ETA</th><th>ATA</th><th>ETD</th><th>ATD</th></tr></thead>
<tbody id="results"><tr><td class="empty" colspan="5">Search a date range to view vessels.</td></tr></tbody></table>
</div></section></main>
<script>
const f=document.getElementById('fromDate'),t=document.getElementById('toDate');
const statusBox=document.getElementById('status'),rowsBox=document.getElementById('results');
const count=document.getElementById('count'),btn=document.getElementById('searchBtn');
const iso=d=>{let x=new Date(d.getTime()-d.getTimezoneOffset()*60000);return x.toISOString().slice(0,10)};
let now=new Date(),next=new Date(now);next.setDate(next.getDate()+1);f.value=iso(now);t.value=iso(next);
document.getElementById('todayBtn').onclick=()=>{f.value=iso(new Date());t.value=f.value};
document.getElementById('tomorrowBtn').onclick=()=>{let d=new Date();d.setDate(d.getDate()+1);f.value=iso(d);t.value=f.value};
function addCell(tr,value){let td=document.createElement('td');td.textContent=value||'—';tr.appendChild(td)}
document.getElementById('searchForm').onsubmit=async e=>{
 e.preventDefault();if(t.value<f.value){statusBox.textContent='To date must not be earlier than From date.';return}
 btn.disabled=true;btn.textContent='Loading…';statusBox.textContent='Requesting SAGT report…';
 rowsBox.innerHTML='<tr><td class="empty" colspan="5">Loading…</td></tr>';
 try{let q=new URLSearchParams({from:f.value,to:t.value});let r=await fetch('/api/vessels?'+q);
 let data=await r.json();if(!r.ok)throw new Error(data.error||'Request failed');
 rowsBox.innerHTML='';(data.results||[]).forEach(v=>{let tr=document.createElement('tr');
 ['ship_name','eta','ata','etd','atd'].forEach(k=>addCell(tr,v[k]));rowsBox.appendChild(tr)});
 if(!data.results.length)rowsBox.innerHTML='<tr><td class="empty" colspan="5">No vessel rows returned.</td></tr>';
 count.textContent=data.results.length+' result row(s) · '+data.source;statusBox.textContent=data.message||'Done';
 }catch(err){rowsBox.innerHTML='';let tr=document.createElement('tr'),td=document.createElement('td');
 td.colSpan=5;td.className='empty error';td.textContent=err.message;tr.appendChild(td);rowsBox.appendChild(tr);
 count.textContent='No results';statusBox.textContent=err.message+' Open official SAGT to verify.'}
 finally{btn.disabled=false;btn.textContent='Search SAGT'}
};
</script></body></html>
"""


@app.route("/vessels")
def vessel_schedule():
    return render_template_string(VESSEL_HTML, official_url=SAGT_SCHEDULE_URL)


@app.route("/api/vessels")
def api_vessels():
    from_date, to_date = request.args.get("from", ""), request.args.get("to", "")
    try:
        start = datetime.strptime(from_date, "%Y-%m-%d").date()
        end = datetime.strptime(to_date, "%Y-%m-%d").date()
        if end < start:
            return {"error": "To date must be on or after From date."}, 400
        if (end - start).days > 31:
            return {"error": "Please select a date range of 31 days or less."}, 400
        results = _fetch_sagt_schedule(from_date, to_date)
        return {"success": True, "from": from_date, "to": to_date,
                "source": "SAGT public ePort", "results": results}
    except ValueError:
        return {"error": "Dates must use YYYY-MM-DD format."}, 400
    except requests.RequestException as exc:
        app.logger.exception("SAGT request failed")
        return {"error": "Could not connect to SAGT: " + str(exc)}, 502
    except Exception as exc:
        app.logger.exception("SAGT schedule error")
        return {"error": str(exc)}, 502



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
