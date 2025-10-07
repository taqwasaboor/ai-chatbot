let socket;
let isConnected = false;

// Connect to WebSocket when page loads
window.addEventListener('DOMContentLoaded', function() {
    connectWebSocket();
    
    // Allow Enter key to send message
    document.getElementById('messageInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });
});

function connectWebSocket() {
    // Fixed WebSocket URL
    socket = new WebSocket('ws://127.0.0.1:8000/ws');
    
    socket.onopen = function(event) {
        console.log('Connected to WebSocket');
        isConnected = true;
        updateSendButton();
    };
    
    socket.onmessage = function(event) {
        const data = JSON.parse(event.data);
        displayMessage(data.message, 'bot');
    };
    
    socket.onclose = function(event) {
        console.log('WebSocket connection closed');
        isConnected = false;
        updateSendButton();
    };
    
    socket.onerror = function(error) {
        console.error('WebSocket error:', error);
        isConnected = false;
        updateSendButton();
    };
}

function sendMessage() {
    const messageInput = document.getElementById('messageInput');
    const message = messageInput.value.trim();
    
    if (message === '' || !isConnected) {
        return;
    }
    
    // Display user message
    displayMessage(message, 'user');
    
    // Send to server
    socket.send(JSON.stringify({
        message: message
    }));
    
    // Clear input
    messageInput.value = '';
}

function displayMessage(message, sender) {
    const messagesContainer = document.getElementById('messages');
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = `<strong>${sender === 'user' ? 'You' : 'Bot'}:</strong> ${message}`;
    
    messageDiv.appendChild(messageContent);
    messagesContainer.appendChild(messageDiv);
    
    // Scroll to bottom
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function updateSendButton() {
    const sendButton = document.getElementById('sendButton');
    sendButton.disabled = !isConnected;
    sendButton.textContent = isConnected ? 'Send' : 'Connecting...';
}