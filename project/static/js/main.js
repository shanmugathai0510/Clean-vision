// CleanVision - Main JavaScript for Image Upload and Prediction

document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('uploadForm');
    const imageInput = document.getElementById('image');
    const fileName = document.getElementById('fileName');
    const previewContainer = document.getElementById('previewContainer');
    const imagePreview = document.getElementById('imagePreview');
    const submitBtn = document.getElementById('submitBtn');
    const submitText = document.getElementById('submitText');
    const submitLoader = document.getElementById('submitLoader');
    const resultSection = document.getElementById('resultSection');
    const errorSection = document.getElementById('errorSection');
    const errorMessage = document.getElementById('errorMessage');

    // Map/location elements
    const locationInput = document.getElementById('location');
    const mapContainer = document.getElementById('map');
    const useMyLocationBtn = document.getElementById('useMyLocationBtn');
    const selectedLocationDisplay = document.getElementById('selectedLocationDisplay');

    let map = null;
    let marker = null;

    // Initialize Leaflet map if container is present
    if (mapContainer && typeof L !== 'undefined') {
        // Default center (e.g., India)
        const defaultCenter = [20.5937, 78.9629];
        const defaultZoom = 5;

        map = L.map('map').setView(defaultCenter, defaultZoom);

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            attribution: '&copy; OpenStreetMap contributors'
        }).addTo(map);

        function setLocation(lat, lng) {
            if (marker) {
                marker.setLatLng([lat, lng]);
            } else {
                marker = L.marker([lat, lng]).addTo(map);
            }

            // Store as "lat,lng" in hidden input so backend still works
            const value = `${lat.toFixed(6)},${lng.toFixed(6)}`;
            locationInput.value = value;

            if (selectedLocationDisplay) {
                selectedLocationDisplay.textContent = `Selected location: ${value}`;
            }
        }

        // Click on map to set location
        map.on('click', function (e) {
            const { lat, lng } = e.latlng;
            setLocation(lat, lng);
        });

        // "Use My Location" button (browser geolocation)
        if (useMyLocationBtn && navigator.geolocation) {
            useMyLocationBtn.addEventListener('click', function () {
                useMyLocationBtn.disabled = true;
                useMyLocationBtn.textContent = 'Getting location...';

                navigator.geolocation.getCurrentPosition(
                    (position) => {
                        const { latitude, longitude } = position.coords;
                        setLocation(latitude, longitude);
                        map.setView([latitude, longitude], 16);
                    },
                    (err) => {
                        showError('Could not get your location: ' + err.message);
                    },
                    {
                        enableHighAccuracy: true,
                        timeout: 10000,
                        maximumAge: 0
                    }
                ).finally(() => {
                    useMyLocationBtn.disabled = false;
                    useMyLocationBtn.textContent = 'Use My Location';
                });
            });
        } else if (useMyLocationBtn && !navigator.geolocation) {
            useMyLocationBtn.style.display = 'none';
        }
    }

    // Preview image when selected
    imageInput.addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            fileName.textContent = file.name;
            
            // Show preview
            const reader = new FileReader();
            reader.onload = function(e) {
                imagePreview.src = e.target.result;
                previewContainer.style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else {
            fileName.textContent = 'No file chosen';
            previewContainer.style.display = 'none';
        }
    });

    // Handle form submission
    uploadForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        // Hide previous results/errors
        resultSection.style.display = 'none';
        errorSection.style.display = 'none';
        
        // Validate form
        const username = document.getElementById('username').value.trim();
        if (!username) {
            showError('Please enter a username');
            return;
        }
        
        if (!imageInput.files[0]) {
            showError('Please select an image file');
            return;
        }
        
        // Show loading state
        submitBtn.disabled = true;
        submitText.style.display = 'none';
        submitLoader.style.display = 'inline-block';
        
        // Prepare form data
        const formData = new FormData();
        formData.append('image', imageInput.files[0]);
        formData.append('username', username);
        
        const location = document.getElementById('location').value.trim();
        if (location) {
            formData.append('location', location);
        }
        
        try {
            // Send request to API
            const response = await fetch('/api/predict', {
                method: 'POST',
                body: formData
            });
            
            const data = await response.json();
            
            if (response.ok && data.success) {
                displayResult(data);
            } else {
                showError(data.error || 'An error occurred while processing the image');
            }
        } catch (error) {
            showError('Network error: ' + error.message);
        } finally {
            // Reset button state
            submitBtn.disabled = false;
            submitText.style.display = 'inline';
            submitLoader.style.display = 'none';
        }
    });

    function displayResult(data) {
        const prediction = data.prediction;
        const metadata = data.metadata;
        const rewards = data.rewards;
        const notification = data.notification || {};
        
        // Update result status
        const resultStatus = document.getElementById('resultStatus');
        resultStatus.textContent = prediction.status.toUpperCase();
        resultStatus.className = 'result-status ' + prediction.status;
        
        // Update details
        document.getElementById('confidence').textContent = (prediction.confidence * 100).toFixed(2) + '%';
        document.getElementById('cleanProb').textContent = (prediction.clean_probability * 100).toFixed(2) + '%';
        document.getElementById('uncleanProb').textContent = (prediction.unclean_probability * 100).toFixed(2) + '%';
        document.getElementById('timestamp').textContent = new Date(metadata.timestamp).toLocaleString();
        
        // Update location if provided
        const locationItem = document.getElementById('locationItem');
        const locationValue = document.getElementById('locationValue');
        if (metadata.location) {
            locationValue.textContent = metadata.location;
            locationItem.style.display = 'flex';
        } else {
            locationItem.style.display = 'none';
        }
        
        // Update rewards
        document.getElementById('pointsAwarded').textContent = '+' + rewards.points_awarded;
        document.getElementById('totalPoints').textContent = rewards.total_points;
        document.getElementById('contributions').textContent = rewards.contribution_count;
        
        // Show official notification if unclean area detected
        if (notification.reported_to_officials) {
            const notificationDiv = document.createElement('div');
            notificationDiv.className = 'rewards-card';
            notificationDiv.style.background = 'linear-gradient(135deg, #dc3545 0%, #c82333 100%)';
            notificationDiv.style.marginTop = '1rem';
            notificationDiv.innerHTML = `
                <h4 style="margin: 0 0 0.5rem 0;">🚨 Official Notification</h4>
                <p style="margin: 0; font-size: 1rem;">
                    This unclean area has been automatically reported to officials for review and action.
                    Officials will be notified and can view this report in the Officials Dashboard.
                </p>
            `;
            resultSection.appendChild(notificationDiv);
        }
        
        // Show result section
        resultSection.style.display = 'block';
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorSection.style.display = 'block';
        errorSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
});
