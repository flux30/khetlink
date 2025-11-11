// Smooth animations and interactions

// Initialize GSAP ScrollTrigger
gsap.registerPlugin(ScrollTrigger);

// Auto-refresh chat every 5 seconds
// Smart chat auto-refresh with input preservation
(function() {
    if (window.location.pathname.includes('/chat/')) {
        let lastMessageId = null;
        
        // Get the initial message count
        function getLastMessageId() {
            const messages = document.querySelectorAll('.message');
            if (messages.length > 0) {
                return messages[messages.length - 1].textContent;
            }
            return null;
        }
        
        lastMessageId = getLastMessageId();
        
        // Auto-refresh function
        function refreshChat() {
            const messageInput = document.querySelector('.message-form textarea');
            const currentMessage = messageInput ? messageInput.value : '';
            const inputSelectionStart = messageInput ? messageInput.selectionStart : 0;
            const inputSelectionEnd = messageInput ? messageInput.selectionEnd : 0;
            
            const productId = window.location.pathname.split('/').pop();
            const messagesContainer = document.querySelector('.messages-container');
            
            fetch(`/chat/${productId}`)
                .then(response => response.text())
                .then(html => {
                    const parser = new DOMParser();
                    const newDoc = parser.parseFromString(html, 'text/html');
                    const newMessagesContainer = newDoc.querySelector('.messages-container');
                    
                    if (newMessagesContainer) {
                        // Update messages
                        messagesContainer.innerHTML = newMessagesContainer.innerHTML;
                        
                        // Auto-scroll to bottom to show new messages
                        messagesContainer.scrollTop = messagesContainer.scrollHeight;
                    }
                    
                    // Restore input text and cursor position
                    if (messageInput) {
                        messageInput.value = currentMessage;
                        messageInput.selectionStart = inputSelectionStart;
                        messageInput.selectionEnd = inputSelectionEnd;
                    }
                })
                .catch(error => console.log('Error refreshing chat:', error));
        }
        
        // Auto-refresh every 3 seconds
        setInterval(refreshChat, 3000);
        
        // Also refresh when user submits a message
        const form = document.querySelector('.message-form');
        if (form) {
            form.addEventListener('submit', function(e) {
                // Let the form submit naturally
                setTimeout(() => {
                    refreshChat();
                }, 500);
            });
        }
    }
})();

// Form validation helper
function validateForm(formData) {
    const errors = [];
    
    if (!formData.email || !formData.email.includes('@')) {
        errors.push('Valid email is required');
    }
    
    return errors;
}

// Smooth page transitions
window.addEventListener('beforeunload', () => {
    document.body.style.opacity = '0.7';
});

// Close alert automatically
document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
        alert.style.opacity = '0';
        setTimeout(() => alert.remove(), 500);
    }, 4000);
});
