const state = {
  email: "",
  devOtp: "",
  colleges: [],
  selectedCollege: null,
  activeCategory: "All",
  items: [],
  requests: [],
  notifications: [],
  carouselIndex: {},
  uploadedPhotos: [],
  coverIdx: 0,
  gallery: { title: "", photos: [], index: 0 },
  user: null,
  touchStartX: 0
};

function updateConnectivityUI() {
  const bar = document.getElementById("netBar");
  const text = document.getElementById("netText");
  if (navigator.onLine) {
    bar.classList.remove("offline");
    text.textContent = "Online · Campus Loop Wi-Fi Sync Active";
  } else {
    bar.classList.add("offline");
    text.textContent = "Offline Mode · Viewing Cached Campus Inventory";
  }
}
window.addEventListener("online", updateConnectivityUI);
window.addEventListener("offline", updateConnectivityUI);
updateConnectivityUI();

const emailInput = document.getElementById("collegeEmail");
const gateError = document.getElementById("gateError");
const otpBoxes = [...document.querySelectorAll(".otp-box")];

function showGateError(msg) {
  gateError.textContent = msg;
  gateError.classList.remove("hidden");
}

document.getElementById("fillDemoEmail").addEventListener("click", () => {
  emailInput.value = "25071a04r8@vnrvjiet.in";
  gateError.classList.add("hidden");
});

document.getElementById("sendOtpBtn").addEventListener("click", async () => {
  gateError.classList.add("hidden");
  const email = emailInput.value.trim().toLowerCase();

  try {
    const res = await fetch("/api/auth/send-otp", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email })
    });
    const data = await res.json();

    if (!res.ok) return showGateError(data.error || "Verification failed.");

    state.email = email;
    state.selectedCollege = data.college;
    state.devOtp = data.dev_otp || "";

    document.getElementById("stepEmail").classList.add("hidden");
    document.getElementById("stepOtp").classList.remove("hidden");
    document.getElementById("otpBanner").textContent = `${data.message} · Test OTP: ${state.devOtp}`;
    otpBoxes[0].focus();
  } catch {
    showGateError("Cannot reach Campus Loop Python server. Make sure app.py is running.");
  }
});

otpBoxes.forEach((box, idx) => {
  box.addEventListener("input", () => {
    box.value = box.value.replace(/\D/g, "");
    if (box.value && idx < otpBoxes.length - 1) otpBoxes[idx + 1].focus();
  });
  box.addEventListener("keydown", (e) => {
    if (e.key === "Backspace" && !box.value && idx > 0) otpBoxes[idx - 1].focus();
  });
});

document.getElementById("fillDemoOtp").addEventListener("click", () => {
  if (!state.devOtp) return;
  state.devOtp.split("").forEach((digit, i) => { otpBoxes[i].value = digit; });
  gateError.classList.add("hidden");
});

document.getElementById("backToEmail").addEventListener("click", () => {
  document.getElementById("stepOtp").classList.add("hidden");
  document.getElementById("stepEmail").classList.remove("hidden");
  gateError.classList.add("hidden");
});

document.getElementById("verifyOtpBtn").addEventListener("click", async () => {
  const code = otpBoxes.map(b => b.value).join("");
  if (code.length !== 6) return showGateError("Enter all 6 digits of your verification OTP.");

  try {
    const res = await fetch("/api/auth/verify-otp", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: state.email, otp: code })
    });
    const data = await res.json();

    if (!res.ok) return showGateError(data.error || "Invalid OTP.");

    state.user = data.user;
    state.notifications = data.notifications || [];
    document.getElementById("authGate").classList.add("hidden");
    document.getElementById("mainApp").classList.remove("hidden");
    document.getElementById("bottomNav").classList.remove("hidden");
    await initApp();
  } catch {
    showGateError("Network error while verifying OTP.");
  }
});

async function initApp() {
  const colRes = await fetch("/api/colleges");
  const colData = await colRes.json();
  state.colleges = colData.colleges;

  const select = document.getElementById("collegeSelect");
  select.innerHTML = state.colleges.map(c => `<option value="${c.name}">${c.name}</option>`).join("");
  select.value = state.selectedCollege.name;

  select.addEventListener("change", () => {
    state.selectedCollege = state.colleges.find(c => c.name === select.value);
    loadAndRenderFeed();
  });

  document.getElementById("verifiedUserTag").textContent = `Verified: ${state.email}`;
  document.getElementById("profileName").textContent = state.email.split("@")[0].toUpperCase();
  document.getElementById("profileCollege").textContent = `${state.selectedCollege.name} · ${state.selectedCollege.zone}`;

  document.querySelectorAll("#categoryChips .chip").forEach(chip => {
    chip.addEventListener("click", () => {
      document.querySelectorAll("#categoryChips .chip").forEach(c => c.classList.remove("active"));
      chip.classList.add("active");
      state.activeCategory = chip.dataset.cat;
      loadAndRenderFeed();
    });
  });

  document.getElementById("alertsPillBtn").addEventListener("click", () => {
    switchTab("profile");
  });

  document.getElementById("markReadBtn").addEventListener("click", async () => {
    const res = await fetch("/api/notifications/read", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: state.email })
    });
    if (res.ok) {
      const data = await res.json();
      state.notifications = data.notifications;
      renderProfile();
    }
  });

  renderProfile();
  await loadAndRenderFeed();
}

function renderZoneStrip() {
  const c = state.selectedCollege;
  document.getElementById("zoneStrip").innerHTML = `
    <div class="zone-pill">Academic Zone<strong>${c.zone}</strong></div>
    <div class="zone-pill">Shuttle Handoff Corridor<strong>${c.shuttle}</strong></div>
    <div class="zone-pill">Smart Locker Bay<strong>${c.locker}</strong></div>
  `;
}

async function loadAndRenderFeed() {
  renderZoneStrip();
  const grid = document.getElementById("feedGrid");
  grid.innerHTML = `<div class="shimmer-card"></div><div class="shimmer-card"></div><div class="shimmer-card"></div>`;

  const params = new URLSearchParams({
    college: state.selectedCollege.name,
    category: state.activeCategory
  });

  try {
    const [itemsRes, reqsRes, notifRes] = await Promise.all([
      fetch(`/api/items?${params.toString()}`),
      fetch(`/api/requests?college=${encodeURIComponent(state.selectedCollege.name)}`),
      fetch(`/api/notifications?email=${encodeURIComponent(state.email)}`)
    ]);
    state.items = (await itemsRes.json()).items;
    state.requests = (await reqsRes.json()).requests;
    state.notifications = (await notifRes.json()).notifications;
    localStorage.setItem("campus_loop_cached_items", JSON.stringify(state.items));
  } catch {
    const cached = localStorage.getItem("campus_loop_cached_items");
    state.items = cached ? JSON.parse(cached) : [];
  }
  renderRequests();
  renderFeed();
  renderProfile();
}

function renderRequests() {
  const box = document.getElementById("requestsList");
  if (!state.requests || state.requests.length === 0) {
    box.innerHTML = `<div style="font-size:12px; color:var(--muted);">No open gear requests right now. Need something specific? Click "+ Request Gear".</div>`;
    return;
  }
  box.innerHTML = state.requests.map(r => `
    <div class="request-card">
      <div>
        <span class="request-tag">Needed · ${r.college.split(" ")[0]}</span>
        <div style="font-weight:700; font-size:14px;">${r.title}</div>
        <div style="font-size:12px; color:var(--muted); margin-top:2px;">${r.notes}</div>
      </div>
      <div style="display:flex; justify-content:space-between; align-items:center; padding-top:6px; border-top:1px solid var(--border);">
        <strong style="font-size:13px;">₹${r.offered_price}/day</strong>
        <button type="button" class="btn btn-primary btn-sm" onclick="fulfillRequest('${r.id}')">I Have This · Fulfill</button>
      </div>
    </div>
  `).join("");
}

window.fulfillRequest = async function(reqId) {
  const res = await fetch(`/api/requests/${reqId}/fulfill`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: state.email })
  });
  const data = await res.json();
  if (res.ok) {
    state.user = data.user;
    state.notifications = data.notifications;
    await loadAndRenderFeed();
  }
};

function renderFeed() {
  const grid = document.getElementById("feedGrid");
  grid.innerHTML = state.items.map(item => {
    const idx = state.carouselIndex[item.id] || 0;
    const hasMulti = item.photos.length > 1;
    return `
      <article class="card">
        <div class="carousel" ontouchstart="handleTouchStart(event)" ontouchend="handleTouchEnd(event, '${item.id}')">
          <img src="${item.photos[idx]}" alt="${item.title}" onclick="openGallery('${item.id}')" />
          <span class="photo-badge">${idx + 1}/${item.photos.length} photos</span>
          ${hasMulti ? `
            <button class="car-btn car-prev" onclick="stepCarousel('${item.id}', -1)">&lsaquo;</button>
            <button class="car-btn car-next" onclick="stepCarousel('${item.id}', 1)">&rsaquo;</button>
            <div class="car-dots">
              ${item.photos.map((_, i) => `<span class="car-dot ${i === idx ? "active" : ""}"></span>`).join("")}
            </div>
          ` : ""}
        </div>
        <div class="card-body">
          <div class="card-meta">
            <span>${item.category}</span>
            <span>${item.college === state.selectedCollege.name ? "Your Campus" : item.college.split(" ")[0]}</span>
          </div>
          <div class="card-title">${item.title}</div>
          <p class="card-desc">${item.desc}</p>
          <div class="handoff-tag"><strong>Handoff:</strong> ${item.handoff}</div>
          <div class="card-footer">
            <div class="price">₹${item.price} <span>/ day</span></div>
            <button class="btn btn-primary btn-sm" onclick="reserveItem('${item.id}')">Reserve Gear</button>
          </div>
        </div>
      </article>
    `;
  }).join("");
}

window.handleTouchStart = function(e) {
  state.touchStartX = e.changedTouches[0].screenX;
};

window.handleTouchEnd = function(e, itemId) {
  const diff = e.changedTouches[0].screenX - state.touchStartX;
  if (Math.abs(diff) > 35) stepCarousel(itemId, diff < 0 ? 1 : -1);
};

window.stepCarousel = function(itemId, delta) {
  const item = state.items.find(i => i.id === itemId);
  const cur = state.carouselIndex[itemId] || 0;
  state.carouselIndex[itemId] = (cur + delta + item.photos.length) % item.photos.length;
  renderFeed();
};

window.openGallery = function(itemId) {
  const item = state.items.find(i => i.id === itemId);
  state.gallery = { title: item.title, photos: item.photos, index: state.carouselIndex[itemId] || 0 };
  updateGalleryModal();
  document.getElementById("galleryModal").classList.remove("hidden");
};

function updateGalleryModal() {
  const { title, photos, index } = state.gallery;
  document.getElementById("galleryTitle").textContent = title;
  document.getElementById("galleryImg").src = photos[index];
  document.getElementById("galCounter").textContent = `Photo ${index + 1} of ${photos.length}`;
}

document.getElementById("galPrev").addEventListener("click", () => {
  const len = state.gallery.photos.length;
  state.gallery.index = (state.gallery.index - 1 + len) % len;
  updateGalleryModal();
});
document.getElementById("galNext").addEventListener("click", () => {
  const len = state.gallery.photos.length;
  state.gallery.index = (state.gallery.index + 1) % len;
  updateGalleryModal();
});
document.getElementById("closeGallery").addEventListener("click", () => {
  document.getElementById("galleryModal").classList.add("hidden");
});

window.reserveItem = async function(itemId) {
  const res = await fetch(`/api/items/${itemId}/reserve`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: state.email })
  });
  const data = await res.json();
  if (res.ok) {
    state.user = data.user;
    state.notifications = data.notifications;
    renderProfile();
    switchTab("profile");
  }
};

function renderProfile() {
  if (!state.user) return;
  const milestones = state.user.milestones;
  const doneCount = milestones.filter(m => m.done).length;
  const pct = Math.round((doneCount / milestones.length) * 100);

  document.getElementById("milestonePct").textContent = `${pct}% Complete`;
  document.getElementById("milestoneBar").style.width = `${pct}%`;
  document.querySelector('[data-tab="profile"]').textContent = `Profile (${doneCount}/4)`;

  const unreadCount = state.notifications.filter(n => !n.read).length;
  const pill = document.getElementById("alertsPillBtn");
  pill.textContent = `Alerts (${unreadCount})`;
  pill.classList.toggle("has-unread", unreadCount > 0);

  const notifBox = document.getElementById("notificationsList");
  if (state.notifications.length > 0) {
    notifBox.innerHTML = state.notifications.map(n => `
      <div class="milestone-item ${n.read ? "" : "notif-unread"}">
        <div>
          <strong>${n.title}</strong>
          <div style="font-size:12px;">${n.message}</div>
        </div>
        <span class="brand-badge" style="margin:0;">PIN: ${n.pin}</span>
      </div>
    `).join("");
  } else {
    notifBox.textContent = "No incoming peer alerts yet. When a classmate reserves your gear or fulfills your request, it appears here.";
  }

  document.getElementById("milestoneList").innerHTML = milestones.map(m => `
    <div class="milestone-item ${m.done ? "milestone-done" : ""}">
      <span>${m.done ? "✓" : "○"} ${m.label}</span>
      <strong>${m.done ? "Completed" : "Pending"}</strong>
    </div>
  `).join("");

  if (state.user.rentals.length > 0) {
    document.getElementById("myRentalsList").innerHTML = state.user.rentals.map(r => `
      <div class="milestone-item milestone-done">
        <div>
          <strong>${r.title}</strong>
          <div style="font-size:12px;">${r.handoff}</div>
        </div>
        <span class="brand-badge" style="margin:0;">PIN: ${r.pin}</span>
      </div>
    `).join("");
  }
}

function switchTab(tab) {
  document.querySelectorAll(".nav-btn[data-tab]").forEach(b => b.classList.toggle("active", b.dataset.tab === tab));
  document.getElementById("exploreView").classList.toggle("hidden", tab !== "explore");
  document.getElementById("profileView").classList.toggle("hidden", tab !== "profile");
}
document.querySelectorAll(".nav-btn[data-tab]").forEach(btn => {
  btn.addEventListener("click", () => switchTab(btn.dataset.tab));
});

// Request Gear Modal
const requestModal = document.getElementById("requestModal");
document.getElementById("openRequestModalBtn").addEventListener("click", () => requestModal.classList.remove("hidden"));
document.getElementById("closeRequestModal").addEventListener("click", () => requestModal.classList.add("hidden"));

document.getElementById("submitRequestBtn").addEventListener("click", async () => {
  const title = document.getElementById("reqTitle").value.trim();
  if (!title) return;

  const res = await fetch("/api/requests", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email: state.email,
      college: state.selectedCollege.name,
      category: document.getElementById("reqCat").value,
      title,
      offered_price: Number(document.getElementById("reqPrice").value) || 35,
      notes: document.getElementById("reqNotes").value.trim()
    })
  });

  if (res.ok) {
    const data = await res.json();
    state.user = data.user;
    document.getElementById("reqTitle").value = "";
    document.getElementById("reqNotes").value = "";
    requestModal.classList.add("hidden");
    await loadAndRenderFeed();
  }
});

// Multi-Photo List Item Modal
const listModal = document.getElementById("listModal");
const dropZone = document.getElementById("dropZone");
const photoInput = document.getElementById("photoInput");

document.getElementById("openListModalBtn").addEventListener("click", () => {
  document.getElementById("itemHandoff").value = state.selectedCollege.locker;
  listModal.classList.remove("hidden");
});
document.getElementById("closeListModal").addEventListener("click", () => listModal.classList.add("hidden"));

dropZone.addEventListener("click", () => photoInput.click());
dropZone.addEventListener("dragover", (e) => { e.preventDefault(); dropZone.classList.add("dragover"); });
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragover"));
dropZone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropZone.classList.remove("dragover");
  handleFiles(e.dataTransfer.files);
});
photoInput.addEventListener("change", (e) => handleFiles(e.target.files));

function handleFiles(fileList) {
  [...fileList].forEach(file => {
    if (!file.type.startsWith("image/")) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      state.uploadedPhotos.push(ev.target.result);
      renderThumbs();
    };
    reader.readAsDataURL(file);
  });
}

function renderThumbs() {
  document.getElementById("thumbGrid").innerHTML = state.uploadedPhotos.map((src, i) => `
    <div class="thumb ${i === state.coverIdx ? "cover" : ""}" onclick="setCover(${i})">
      <img src="${src}" alt="Upload preview ${i + 1}" />
      ${i === state.coverIdx ? "<span>COVER</span>" : ""}
    </div>
  `).join("");
}

window.setCover = function(idx) {
  state.coverIdx = idx;
  renderThumbs();
};

document.getElementById("publishItemBtn").addEventListener("click", async () => {
  const title = document.getElementById("itemTitle").value.trim();
  if (!title) return;

  const photos = [...state.uploadedPhotos];
  if (photos.length > 0 && state.coverIdx > 0) {
    const [cover] = photos.splice(state.coverIdx, 1);
    photos.unshift(cover);
  }

  const res = await fetch("/api/items", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email: state.email,
      college: state.selectedCollege.name,
      category: document.getElementById("itemCat").value,
      title,
      price: Number(document.getElementById("itemPrice").value) || 30,
      handoff: document.getElementById("itemHandoff").value.trim() || state.selectedCollege.locker,
      photos
    })
  });

  const data = await res.json();
  if (res.ok) {
    state.user = data.user;
    state.uploadedPhotos = [];
    state.coverIdx = 0;
    document.getElementById("itemTitle").value = "";
    document.getElementById("thumbGrid").innerHTML = "";
    listModal.classList.add("hidden");
    renderProfile();
    switchTab("explore");
    await loadAndRenderFeed();
  }
});
