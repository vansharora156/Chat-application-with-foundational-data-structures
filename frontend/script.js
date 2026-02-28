let ws;
let currentUser = "";
let selectedChat = null;
let chats = {};
let myProfilePic = localStorage.getItem('profilePic') || "";
let myBio = localStorage.getItem('profileBio') || "Hey there! I am using WhatsApp.";

function connect() {
    ws = new WebSocket("ws://localhost:8000/ws");

    ws.onopen = () => {
        console.log("Connected to server");
    };

    ws.onmessage = (event) => {
        handleIncomingMessage(event.data);
    };

    ws.onclose = () => {
        console.log("Disconnected. Retrying...");
        setTimeout(connect, 2000);
    };
}

function handleIncomingMessage(data) {
    console.log("RAW:", data);

    // Basic protocol parsing
    if (data.startsWith("SUCCESS LOGIN")) {
        currentUser = document.getElementById("username").value;
        ws.send("LIST"); // Request user list
        showApp();
    } else if (data.startsWith("USERS")) {
        let listStr = data.substring(6).trim();
        if (listStr) {
            let names = listStr.split(",");
            names.forEach(name => {
                name = name.trim();
                if (name && name !== currentUser && name !== "null") {
                    if (!chats[name]) chats[name] = [];
                }
            });
            updateChatList();
        }
    } else if (data.startsWith("SUCCESS REGISTER")) {
        alert("Registration successful! Please login.");
    } else if (data.startsWith("ERROR")) {
        document.getElementById("auth-message").innerText = data;
    } else if (data.startsWith("FROM")) {
        // Format: FROM sender message
        let parts = data.split(" ");
        let sender = parts[1];
        let message = parts.slice(2).join(" ");

        if (!chats[sender]) chats[sender] = [];
        chats[sender].push({ type: 'received', text: message, time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) });

        if (selectedChat === sender) {
            renderMessages();
        }
        updateChatList();
    }
}

function login() {
    let u = document.getElementById("username").value;
    let p = document.getElementById("password").value;
    if (!u || !p) return;
    if (!ws || ws.readyState !== WebSocket.OPEN) {
        alert("Server not connected");
        return;
    }
    ws.send(`LOGIN ${u} ${p}`);
}

function register() {
    let u = document.getElementById("username").value;
    let p = document.getElementById("password").value;
    if (!u || !p) return;
    ws.send(`REGISTER ${u} ${p}`);
}

function showApp() {
    document.getElementById("auth-screen").classList.add("hidden");
    document.getElementById("main-app").classList.remove("hidden");
    updateMyProfileUI();
    updateChatList();
    selectChat(selectedChat);
}

function updateMyProfileUI() {
    let pic = myProfilePic || `https://ui-avatars.com/api/?name=${currentUser}&background=random`;
    document.getElementById("my-avatar").innerHTML = `<img src="${pic}" alt="Avatar" title="${myBio}">`;
}

function handleProfilePicUpload(event) {
    let file = event.target.files[0];
    if (file) {
        let reader = new FileReader();
        reader.onload = function (e) {
            myProfilePic = e.target.result;
            localStorage.setItem('profilePic', myProfilePic);
            document.getElementById("large-profile-pic").src = myProfilePic;
            updateMyProfileUI();
        };
        reader.readAsDataURL(file);
    }
}

function openProfileModal() {
    document.getElementById("large-profile-pic").src = myProfilePic || `https://ui-avatars.com/api/?name=${currentUser}&background=random`;
    document.getElementById("display-name").innerText = currentUser;
    document.getElementById("display-bio").innerText = myBio;
    document.getElementById("profile-sidebar").classList.remove("hidden");
}

function closeProfileModal() {
    document.getElementById("profile-sidebar").classList.add("hidden");
}

function editProfileField(field) {
    if (field === 'name') {
        alert("Username changing is currently disabled on the server.");
    } else if (field === 'bio') {
        let newBio = prompt("Enter new About info:", myBio);
        if (newBio !== null && newBio.trim() !== "") {
            myBio = newBio.trim();
            localStorage.setItem('profileBio', myBio);
            document.getElementById("display-bio").innerText = myBio;
            updateMyProfileUI();
        }
    }
}

function selectChat(name) {
    if (!name) return;
    selectedChat = name;
    document.getElementById("current-chat-name").innerText = name;
    document.getElementById("current-chat-avatar").src = `https://ui-avatars.com/api/?name=${name}&background=random`;
    document.getElementById("current-chat-status").innerText = "Online";

    // Update active class in chat list
    document.querySelectorAll('.chat-item').forEach(item => {
        item.classList.remove('active');
        if (item.querySelector('.chat-name').innerText === name) {
            item.classList.add('active');
        }
    });

    renderMessages();
}

function renderMessages() {
    const container = document.getElementById("messages");
    container.innerHTML = "";

    if (!selectedChat) return;

    const msgs = chats[selectedChat] || [];
    msgs.forEach(m => {
        const div = document.createElement("div");
        div.className = `message ${m.type}`;
        div.innerHTML = `
            <div class="bubble">
                <p>${m.text}</p>
                <span class="time">${m.time} ${m.read ? '<i class="fas fa-check-double read"></i>' : (m.type === 'sent' ? '<i class="fas fa-check"></i>' : '')}</span>
            </div>
        `;
        container.appendChild(div);
    });
    container.scrollTop = container.scrollHeight;
}

function sendMessage() {
    if (!selectedChat || selectedChat === "null") {
        alert("Please select a contact first");
        return;
    }
    let input = document.getElementById("message-input");
    let text = input.value.trim();
    if (!text) return;

    ws.send(`SEND ${selectedChat} ${text}`);

    // Optimistic UI update
    if (!chats[selectedChat]) chats[selectedChat] = [];
    chats[selectedChat].push({
        type: 'sent',
        text: text,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    });

    input.value = "";
    renderMessages();
    updateChatList();
}

function updateChatList() {
    const list = document.getElementById("chat-list");
    list.innerHTML = "";

    Object.keys(chats).forEach(name => {
        const lastMsg = chats[name].length > 0 ? chats[name][chats[name].length - 1] : { text: "No messages yet", time: "" };
        const item = document.createElement("div");
        item.className = `chat-item ${selectedChat === name ? 'active' : ''}`;
        item.onclick = () => selectChat(name);
        item.innerHTML = `
            <div class="avatar">
                <img src="https://ui-avatars.com/api/?name=${name}&background=random" alt="${name}">
            </div>
            <div class="chat-info">
                <div class="chat-top">
                    <span class="chat-name">${name}</span>
                    <span class="chat-time">${lastMsg.time}</span>
                </div>
                <div class="chat-bottom">
                    <span class="chat-msg">${lastMsg.text}</span>
                </div>
            </div>
        `;
        list.appendChild(item);
    });
}

function handleKeyPress(e) {
    if (e.key === "Enter") sendMessage();
}

function startNewChat() {
    let name = prompt("Enter username of the person you want to chat with:");
    if (name && name.trim() !== "" && name !== currentUser) {
        name = name.trim();
        if (!chats[name]) chats[name] = [];
        updateChatList();
        selectChat(name);
    }
}

function filterChats(query) {
    query = query.toLowerCase();
    document.querySelectorAll('.chat-item').forEach(item => {
        let name = item.querySelector('.chat-name').innerText.toLowerCase();
        if (name.includes(query)) {
            item.style.display = 'flex';
        } else {
            item.style.display = 'none';
        }
    });
}

function searchMessages() {
    let query = prompt("Search in this chat:");
    if (!query || !selectedChat) return;
    query = query.toLowerCase();

    let found = 0;
    const msgs = document.querySelectorAll('#messages .message .bubble p');
    msgs.forEach(p => {
        if (p.innerText.toLowerCase().includes(query)) {
            p.style.backgroundColor = 'yellow';
            p.style.color = 'black';
            if (found === 0) p.scrollIntoView({ behavior: 'smooth', block: 'center' });
            found++;
        } else {
            p.style.backgroundColor = '';
            p.style.color = '';
        }
    });

    if (found === 0) {
        alert("No messages found containing: " + query);
    }
}

function clearSelectedChat() {
    if (!selectedChat) return;
    if (confirm(`Are you sure you want to clear chat history with ${selectedChat}?`)) {
        chats[selectedChat] = [];
        renderMessages();
        updateChatList();
    }
}

function toggleEmojiPicker(event) {
    if (event) event.stopPropagation();
    let picker = document.getElementById('emoji-picker');
    if (picker.style.display === 'none' || picker.style.display === '') {
        picker.style.display = 'grid';
    } else {
        picker.style.display = 'none';
    }
}

function addEmoji(emoji) {
    let input = document.getElementById("message-input");
    input.value += emoji;
    input.focus();
}

function handleFileUpload(event) {
    let file = event.target.files[0];
    if (file) {
        if (selectedChat) {
            let input = document.getElementById("message-input");
            input.value = `[File attached: ${file.name}]`;
            sendMessage();
        } else {
            alert("Please select a chat to send files.");
        }
    }
}

document.addEventListener('click', function (event) {
    let picker = document.getElementById('emoji-picker');
    let smileIcon = document.querySelector('.fa-smile');
    if (picker && picker.style.display === 'grid') {
        if (!picker.contains(event.target) && event.target !== smileIcon) {
            picker.style.display = 'none';
        }
    }
});

// Start connection
connect();
