// CleanVision - Admin/Officials Dashboard JavaScript

let currentStatus = 'pending';

document.addEventListener('DOMContentLoaded', function() {
    loadReports('pending');
    updatePendingCount();
    // Refresh every 30 seconds
    setInterval(() => {
        if (currentStatus === 'pending') {
            loadReports('pending');
            updatePendingCount();
        }
    }, 30000);
});

function updatePendingCount() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const count = data.stats.pending_official_reports || 0;
                document.getElementById('pendingCount').textContent = 
                    `${count} Pending Report${count !== 1 ? 's' : ''}`;
            }
        })
        .catch(error => console.error('Error fetching stats:', error));
}

function loadReports(status) {
    currentStatus = status;
    
    // Update active tab
    document.querySelectorAll('.filter-tab').forEach(tab => {
        if (tab.dataset.status === status) {
            tab.classList.add('active');
        } else {
            tab.classList.remove('active');
        }
    });
    
    const container = document.getElementById('reportsContainer');
    container.innerHTML = '<div class="loading">Loading reports...</div>';
    
    fetch(`/api/admin/reports?status=${status}&limit=100`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                displayReports(data.reports);
                updatePendingCount();
            } else {
                container.innerHTML = `<div class="error-message">Error: ${data.error}</div>`;
            }
        })
        .catch(error => {
            container.innerHTML = `<div class="error-message">Error loading reports: ${error.message}</div>`;
        });
}

function displayReports(reports) {
    const container = document.getElementById('reportsContainer');
    
    if (reports.length === 0) {
        container.innerHTML = '<div class="loading">No reports found. All clear! 🎉</div>';
        return;
    }
    
    container.innerHTML = '';
    
    reports.forEach(report => {
        const reportCard = createReportCard(report);
        container.appendChild(reportCard);
    });
}

function createReportCard(report) {
    const card = document.createElement('div');
    const statusClass = report.review_status || 'pending';
    card.className = `report-card ${statusClass}`;
    
    const timestamp = new Date(report.timestamp).toLocaleString();
    const imageUrl = `/uploads/${report.image_path.split('/').pop()}`;
    
    card.innerHTML = `
        <div class="report-header">
            <div>
                <h3>Report #${report.report_id}</h3>
                <p style="color: #666; margin: 0.25rem 0;">
                    <strong>Reported by:</strong> ${report.username || 'Unknown'}<br>
                    <strong>Date:</strong> ${timestamp}<br>
                    ${report.location ? `<strong>Location:</strong> ${report.location}<br>` : ''}
                    <strong>Confidence:</strong> ${(report.points_awarded === 10 ? 'High (Unclean)' : 'Low (Clean)')}
                </p>
            </div>
            <div>
                <span class="status-badge status-${statusClass}">
                    ${statusClass.charAt(0).toUpperCase() + statusClass.slice(1).replace('_', ' ')}
                </span>
            </div>
        </div>
        
        <div>
            <img src="${imageUrl}" alt="Report Image" class="report-image" 
                 onerror="this.src='data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'200\' height=\'200\'%3E%3Crect fill=\'%23ddd\' width=\'200\' height=\'200\'/%3E%3Ctext x=\'50%25\' y=\'50%25\' text-anchor=\'middle\' dy=\'.3em\' fill=\'%23999\'%3EImage not found%3C/text%3E%3C/svg%3E'">
        </div>
        
        ${report.review_notes ? `
            <div style="margin-top: 1rem; padding: 0.75rem; background: #f8f9fa; border-radius: 5px;">
                <strong>Review Notes:</strong> ${report.review_notes}
            </div>
        ` : ''}
        
        ${statusClass === 'pending' ? `
            <div class="review-form">
                <h4>Update Report Status:</h4>
                <div style="display: flex; gap: 1rem; margin-top: 1rem; flex-wrap: wrap;">
                    <button class="btn btn-primary" onclick="updateReportStatus(${report.report_id}, 'in_progress')">
                        🔄 Mark as In Progress
                    </button>
                    <button class="btn btn-primary" style="background: #28a745;" 
                            onclick="updateReportStatus(${report.report_id}, 'resolved')">
                        ✅ Mark as Resolved
                    </button>
                    <button class="btn btn-primary" style="background: #6c757d;" 
                            onclick="updateReportStatus(${report.report_id}, 'dismissed')">
                        ❌ Dismiss
                    </button>
                </div>
                <div style="margin-top: 1rem;">
                    <textarea id="notes_${report.report_id}" 
                              placeholder="Add review notes (optional)" 
                              style="width: 100%; padding: 0.5rem; border: 1px solid #ddd; border-radius: 5px; min-height: 60px;"></textarea>
                </div>
            </div>
        ` : ''}
    `;
    
    return card;
}

function updateReportStatus(reportId, status) {
    const notesElement = document.getElementById(`notes_${reportId}`);
    const reviewNotes = notesElement ? notesElement.value : '';
    
    fetch('/api/admin/review', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            report_id: reportId,
            review_status: status,
            review_notes: reviewNotes
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`Report #${reportId} marked as ${status.replace('_', ' ')}`);
            loadReports(currentStatus); // Reload reports
            updatePendingCount();
        } else {
            alert('Error: ' + data.error);
        }
    })
    .catch(error => {
        alert('Error updating report: ' + error.message);
    });
}
