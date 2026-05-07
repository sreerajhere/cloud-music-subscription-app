const API_BASE = "http://127.0.0.1:5000";

document.addEventListener("DOMContentLoaded", function () {
    const userNameBox = document.getElementById("userName");

    if (userNameBox) {
        userNameBox.innerText = localStorage.getItem("user_name") || "";
        loadSubscriptions();
    }
});

async function registerUser() {
    const email = document.getElementById("registerEmail").value;
    const user_name = document.getElementById("registerUsername").value;
    const password = document.getElementById("registerPassword").value;

    const response = await fetch(`${API_BASE}/register`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ email, user_name, password })
    });

    const data = await response.json();
    document.getElementById("registerMessage").innerText = data.message;

    if (response.ok) {
        setTimeout(() => {
            window.location.href = "index.html";
        }, 1000);
    }
}

async function loginUser() {
    const email = document.getElementById("loginEmail").value;
    const password = document.getElementById("loginPassword").value;

    const response = await fetch(`${API_BASE}/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ email, password })
    });

    const data = await response.json();
    document.getElementById("loginMessage").innerText = data.message;

    if (response.ok) {
        localStorage.setItem("user_email", email);
        localStorage.setItem("user_name", data.user_name);

        setTimeout(() => {
            window.location.href = "main.html";
        }, 1000);
    }
}

async function querySongs() {
    const title = document.getElementById("titleInput").value;
    const year = document.getElementById("yearInput").value;
    const artist = document.getElementById("artistInput").value;
    const album = document.getElementById("albumInput").value;

    if (!title && !year && !artist && !album) {
        document.getElementById("queryMessage").innerText = "Please enter at least one search field.";
        return;
    }

    const params = new URLSearchParams({ title, year, artist, album });

    const response = await fetch(`${API_BASE}/search?${params.toString()}`);
    const songs = await response.json();

    const container = document.getElementById("songsContainer");
    container.innerHTML = "";

    if (songs.length === 0) {
        document.getElementById("queryMessage").innerText = "No result is retrieved. Please query again.";
        return;
    }

    document.getElementById("queryMessage").innerText = "";

    songs.forEach(song => {
        container.appendChild(createSongCard(song, true));
    });
}

function createSongCard(song, showSubscribeButton) {
    const card = document.createElement("div");
    card.className = "song-card";

    const buttonHtml = showSubscribeButton
        ? `<button onclick="subscribeSong('${song.song_id}')">Subscribe</button>`
        : `<button class="remove-button" onclick="removeSubscription('${song.song_id}')">Remove</button>`;

    card.innerHTML = `
        <img src="${song.image_url}" alt="Artist Image">
        <h3>${song.title}</h3>
        <p><strong>Artist:</strong> ${song.artist}</p>
        <p><strong>Album:</strong> ${song.album}</p>
        <p><strong>Year:</strong> ${song.year}</p>
        ${buttonHtml}
    `;

    return card;
}

async function subscribeSong(song_id) {
    const user_email = localStorage.getItem("user_email");

    const response = await fetch(`${API_BASE}/subscribe`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ user_email, song_id })
    });

    const data = await response.json();
    alert(data.message);

    loadSubscriptions();
}

async function loadSubscriptions() {
    const user_email = localStorage.getItem("user_email");
    const container = document.getElementById("subscriptionsContainer");

    if (!user_email || !container) {
        return;
    }

    const response = await fetch(`${API_BASE}/subscriptions/${user_email}`);
    const songs = await response.json();

    container.innerHTML = "";

    if (songs.length === 0) {
        container.innerHTML = "<p>No subscriptions yet.</p>";
        return;
    }

    songs.forEach(song => {
        container.appendChild(createSongCard(song, false));
    });
}

async function removeSubscription(song_id) {
    const user_email = localStorage.getItem("user_email");

    const response = await fetch(`${API_BASE}/unsubscribe`, {
        method: "DELETE",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ user_email, song_id })
    });

    const data = await response.json();
    alert(data.message);

    loadSubscriptions();
}

function logoutUser() {
    localStorage.clear();
    window.location.href = "index.html";
}