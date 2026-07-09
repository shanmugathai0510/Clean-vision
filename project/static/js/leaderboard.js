// CleanVision - Leaderboard JavaScript

document.addEventListener('DOMContentLoaded', function() {
    loadLeaderboard();
});

async function loadLeaderboard() {
    const loading = document.getElementById('loading');
    const leaderboardTable = document.getElementById('leaderboardTable');
    const leaderboardBody = document.getElementById('leaderboardBody');
    
    try {
        const response = await fetch('/api/leaderboard?limit=20');
        const data = await response.json();
        
        if (data.success) {
            // Update stats
            document.getElementById('totalUsers').textContent = data.total_users;
            document.getElementById('totalReports').textContent = data.total_reports;
            
            // Populate leaderboard
            leaderboardBody.innerHTML = '';
            
            if (data.leaderboard.length === 0) {
                leaderboardBody.innerHTML = '<tr><td colspan="5" style="text-align: center; padding: 2rem;">No users yet. Be the first to contribute!</td></tr>';
            } else {
                data.leaderboard.forEach((user, index) => {
                    const row = document.createElement('tr');
                    
                    const rank = index + 1;
                    let rankBadge = '';
                    if (rank === 1) {
                        rankBadge = '<span class="rank-badge gold">🥇</span>';
                    } else if (rank === 2) {
                        rankBadge = '<span class="rank-badge silver">🥈</span>';
                    } else if (rank === 3) {
                        rankBadge = '<span class="rank-badge bronze">🥉</span>';
                    } else {
                        rankBadge = `<span class="rank-badge other">${rank}</span>`;
                    }
                    
                    const lastActive = user.last_active ? 
                        new Date(user.last_active).toLocaleDateString() : 'Never';
                    
                    row.innerHTML = `
                        <td>${rankBadge}</td>
                        <td><strong>${user.username}</strong></td>
                        <td><span style="color: #667eea; font-weight: bold;">${user.total_points}</span></td>
                        <td>${user.contribution_count}</td>
                        <td>${lastActive}</td>
                    `;
                    
                    leaderboardBody.appendChild(row);
                });
            }
            
            loading.style.display = 'none';
            leaderboardTable.style.display = 'table';
        } else {
            loading.textContent = 'Error loading leaderboard';
        }
    } catch (error) {
        loading.textContent = 'Error: ' + error.message;
    }
}
