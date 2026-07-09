// CleanVision - Rewards/Profile JavaScript

document.addEventListener('DOMContentLoaded', function() {
    const loadProfileBtn = document.getElementById('loadProfileBtn');
    const usernameInput = document.getElementById('usernameInput');
    
    loadProfileBtn.addEventListener('click', loadProfile);
    
    // Allow Enter key to load profile
    usernameInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            loadProfile();
        }
    });
});

async function loadProfile() {
    const username = document.getElementById('usernameInput').value.trim();
    const profileSection = document.getElementById('profileSection');
    const errorSection = document.getElementById('errorSection');
    const errorMessage = document.getElementById('errorMessage');
    
    // Hide sections
    profileSection.style.display = 'none';
    errorSection.style.display = 'none';
    
    if (!username) {
        errorMessage.textContent = 'Please enter a username';
        errorSection.style.display = 'block';
        return;
    }
    
    try {
        const response = await fetch(`/api/user/${encodeURIComponent(username)}`);
        const data = await response.json();
        
        if (data.success) {
            displayProfile(data.user, data.reports);
            profileSection.style.display = 'block';
        } else {
            errorMessage.textContent = data.error || 'User not found';
            errorSection.style.display = 'block';
        }
    } catch (error) {
        errorMessage.textContent = 'Error: ' + error.message;
        errorSection.style.display = 'block';
    }
}

function displayProfile(user, reports) {
    // Update profile stats
    document.getElementById('profileTotalPoints').textContent = user.total_points;
    document.getElementById('profileContributions').textContent = user.contribution_count;
    document.getElementById('profileUsername').textContent = user.username;
    
    // Generate badges
    generateBadges(user);
    
    // Display history
    displayHistory(reports);
}

function generateBadges(user) {
    const badgesContainer = document.getElementById('badgesContainer');
    badgesContainer.innerHTML = '';
    
    const badges = [];
    
    // First Contribution Badge
    if (user.contribution_count >= 1) {
        badges.push('🎯 First Contribution');
    }
    
    // Points Badges
    if (user.total_points >= 100) {
        badges.push('💎 Centurion (100+ points)');
    } else if (user.total_points >= 50) {
        badges.push('⭐ Half Century (50+ points)');
    } else if (user.total_points >= 10) {
        badges.push('🌱 Starter (10+ points)');
    }
    
    // Contribution Badges
    if (user.contribution_count >= 50) {
        badges.push('🏆 Super Contributor (50+ reports)');
    } else if (user.contribution_count >= 20) {
        badges.push('📸 Active Contributor (20+ reports)');
    } else if (user.contribution_count >= 5) {
        badges.push('📝 Regular Contributor (5+ reports)');
    }
    
    // Clean Detector Badge (if most reports are unclean)
    // This would require additional calculation, simplified here
    
    if (badges.length === 0) {
        badgesContainer.innerHTML = '<p style="color: #666;">No badges yet. Keep contributing to earn badges!</p>';
    } else {
        badges.forEach(badge => {
            const badgeElement = document.createElement('div');
            badgeElement.className = 'badge';
            badgeElement.textContent = badge;
            badgesContainer.appendChild(badgeElement);
        });
    }
}

function displayHistory(reports) {
    const historyContainer = document.getElementById('historyContainer');
    
    if (reports.length === 0) {
        historyContainer.innerHTML = '<p style="text-align: center; padding: 2rem; color: #666;">No submission history yet.</p>';
        return;
    }
    
    historyContainer.innerHTML = '';
    
    reports.forEach(report => {
        const historyItem = document.createElement('div');
        historyItem.className = 'history-item';
        
        const date = new Date(report.timestamp).toLocaleString();
        const statusClass = report.status === 'clean' ? 'clean' : 'unclean';
        
        historyItem.innerHTML = `
            <div class="history-item-info">
                <div style="font-weight: 600; margin-bottom: 0.25rem;">${date}</div>
                <div style="color: #666; font-size: 0.9rem;">
                    ${report.location || 'No location provided'}
                </div>
            </div>
            <div style="display: flex; align-items: center; gap: 1rem;">
                <span class="history-item-status ${statusClass}">${report.status.toUpperCase()}</span>
                <span class="history-item-points">+${report.points_awarded}</span>
            </div>
        `;
        
        historyContainer.appendChild(historyItem);
    });
}
