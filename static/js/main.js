// Auto-refresh page every 30 seconds for live updates
document.addEventListener('DOMContentLoaded', function() {
    // Auto refresh on index page
    if (window.location.pathname === '/') {
        setInterval(function() {
            // Only refresh if user is not actively interacting
            if (document.hidden === false) {
                location.reload();
            }
        }, 30000); // 30 seconds
    }
    
    // Add tooltips to all elements with title attribute
    var tooltips = document.querySelectorAll('[title]');
    tooltips.forEach(function(element) {
        new bootstrap.Tooltip(element);
    });
    
    // Auto-hide alerts after 5 seconds
    var alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
    
    // Add confirmation for important actions
    var confirmButtons = document.querySelectorAll('[data-confirm]');
    confirmButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            var message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
                return false;
            }
        });
    });
    
    // Real-time status indicators
    function updateStatusIndicators() {
        var statusElements = document.querySelectorAll('.status-indicator');
        statusElements.forEach(function(element) {
            // Add pulse animation for active PvP players
            if (element.classList.contains('status-pvp')) {
                element.style.animation = 'pulse 2s infinite';
            }
        });
    }
    
    updateStatusIndicators();
    
    // Add CSS animation for pulse effect
    var style = document.createElement('style');
    style.textContent = `
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.5; }
            100% { opacity: 1; }
        }
    `;
    document.head.appendChild(style);
    
    console.log('PvP система Devast.io - веб-интерфейс загружен');
    console.log('Сервер работает на порту 8000');
    console.log('Webhook endpoint: /devast');
});

// Function to copy webhook command to clipboard
function copyWebhookCommand() {
    var command = '!start-webhook=' + window.location.hostname;
    navigator.clipboard.writeText(command).then(function() {
        alert('Команда скопирована в буфер обмена: ' + command);
    });
}

// Function to show player details
function showPlayerDetails(playerId) {
    // This would be implemented to show detailed player information
    console.log('Showing details for player:', playerId);
}
