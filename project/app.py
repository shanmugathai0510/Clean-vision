"""
CleanVision - AI-Powered Detection of Unclean Areas from Images
Flask Backend Application
"""
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import json

# Import custom modules
from database.db import (
    init_db, get_or_create_user, insert_report,
    get_user_profile, get_user_reports, get_leaderboard,
    get_total_users, get_total_reports,
    mark_report_for_officials, get_pending_official_reports,
    get_all_official_reports, update_report_review,
    get_unclean_reports_count
)
from ml.predict import predict_image

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Ensure uploads directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def calculate_reward_points(status: str) -> int:
    """
    Calculate reward points based on prediction status
    
    Args:
        status: 'clean' or 'unclean'
        
    Returns:
        Points awarded (10 for unclean, 2 for clean)
    """
    if status == 'unclean':
        return 10
    else:
        return 2

@app.route('/')
def index():
    """Main page - image upload interface"""
    return render_template('index.html')

@app.route('/leaderboard')
def leaderboard_page():
    """Leaderboard page"""
    return render_template('leaderboard.html')

@app.route('/rewards')
def rewards_page():
    """Rewards/profile page"""
    return render_template('rewards.html')

@app.route('/admin')
def admin_page():
    """Admin/Officials dashboard page"""
    return render_template('admin.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    API endpoint to upload image and get prediction
    
    Expected JSON:
    {
        "username": "user123",
        "location": "optional GPS location"
    }
    
    Expected file: image file in 'image' field
    """
    try:
        # Check if file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: PNG, JPG, JPEG, GIF, WEBP'}), 400
        
        # Get username and location from form data
        username = request.form.get('username', 'anonymous')
        location = request.form.get('location', None)
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Make prediction
        prediction_result = predict_image(image_path=filepath)
        status = prediction_result['status']
        confidence = prediction_result['confidence']
        
        # Calculate reward points
        points_awarded = calculate_reward_points(status)
        
        # Get or create user
        user_id = get_or_create_user(username)
        
        # Insert report into database
        report_id = insert_report(
            user_id=user_id,
            image_path=filepath,
            status=status,
            points_awarded=points_awarded,
            location=location
        )
        
        # If unclean area detected, report to officials
        if status == 'unclean':
            mark_report_for_officials(report_id)
            print(f"[OFFICIAL NOTIFICATION] Unclean area detected! Report ID: {report_id}, Location: {location or 'Not provided'}")
        
        # Get updated user profile
        user_profile = get_user_profile(user_id)
        
        # Prepare response
        reported_to_officials = (status == 'unclean')
        response = {
            'success': True,
            'prediction': {
                'status': status,
                'confidence': round(confidence, 4),
                'clean_probability': round(prediction_result['clean_probability'], 4),
                'unclean_probability': round(prediction_result['unclean_probability'], 4)
            },
            'metadata': {
                'image_name': filename,
                'timestamp': datetime.now().isoformat(),
                'location': location,
                'report_id': report_id,
                'reported_to_officials': reported_to_officials
            },
            'rewards': {
                'points_awarded': points_awarded,
                'total_points': user_profile['total_points'],
                'contribution_count': user_profile['contribution_count']
            },
            'notification': {
                'reported_to_officials': reported_to_officials,
                'message': 'Reported to officials for action' if reported_to_officials else None
            }
        }
        
        return jsonify(response), 200
        
    except FileNotFoundError as e:
        return jsonify({'error': 'Model not found. Please train the model first.'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leaderboard', methods=['GET'])
def leaderboard_api():
    """
    API endpoint to get leaderboard data
    
    Query params:
    - limit: Number of top users to return (default: 10)
    """
    try:
        limit = int(request.args.get('limit', 10))
        leaderboard = get_leaderboard(limit)
        
        # Convert datetime objects to strings for JSON serialization
        for entry in leaderboard:
            if entry['last_active']:
                if isinstance(entry['last_active'], str):
                    pass  # Already a string
                else:
                    entry['last_active'] = entry['last_active'].isoformat() if hasattr(entry['last_active'], 'isoformat') else str(entry['last_active'])
        
        return jsonify({
            'success': True,
            'leaderboard': leaderboard,
            'total_users': get_total_users(),
            'total_reports': get_total_reports()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/user/<username>', methods=['GET'])
def get_user_api(username):
    """
    API endpoint to get user profile and reports
    
    Returns:
    - User profile (points, contributions)
    - Recent reports history
    """
    try:
        user_id = get_or_create_user(username)
        user_profile = get_user_profile(user_id)
        user_reports = get_user_reports(user_id, limit=20)
        
        # Convert datetime objects to strings
        for report in user_reports:
            if report['timestamp']:
                if isinstance(report['timestamp'], str):
                    pass  # Already a string
                else:
                    report['timestamp'] = report['timestamp'].isoformat() if hasattr(report['timestamp'], 'isoformat') else str(report['timestamp'])
        
        # Also convert user profile datetime if present
        if user_profile and user_profile.get('last_active'):
            if not isinstance(user_profile['last_active'], str):
                user_profile['last_active'] = user_profile['last_active'].isoformat() if hasattr(user_profile['last_active'], 'isoformat') else str(user_profile['last_active'])
        
        return jsonify({
            'success': True,
            'user': user_profile,
            'reports': user_reports
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def stats_api():
    """API endpoint to get overall statistics"""
    try:
        return jsonify({
            'success': True,
            'stats': {
                'total_users': get_total_users(),
                'total_reports': get_total_reports(),
                'pending_official_reports': get_unclean_reports_count()
            }
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/reports', methods=['GET'])
def admin_reports_api():
    """
    API endpoint for officials to get reports
    Query params:
    - status: 'pending' (default) or 'all'
    - limit: Number of reports (default: 50)
    """
    try:
        status = request.args.get('status', 'pending')
        limit = int(request.args.get('limit', 50))
        
        if status == 'all':
            reports = get_all_official_reports(limit)
        else:
            reports = get_pending_official_reports(limit)
        
        # Convert datetime objects to strings
        for report in reports:
            if report.get('timestamp'):
                if not isinstance(report['timestamp'], str):
                    report['timestamp'] = report['timestamp'].isoformat() if hasattr(report['timestamp'], 'isoformat') else str(report['timestamp'])
        
        return jsonify({
            'success': True,
            'reports': reports,
            'count': len(reports),
            'pending_count': get_unclean_reports_count()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/admin/review', methods=['POST'])
def admin_review_api():
    """
    API endpoint for officials to review and update report status
    Expected JSON:
    {
        "report_id": 1,
        "review_status": "resolved" | "in_progress" | "dismissed",
        "review_notes": "Optional notes"
    }
    """
    try:
        data = request.get_json()
        report_id = data.get('report_id')
        review_status = data.get('review_status')
        review_notes = data.get('review_notes', '')
        
        if not report_id or not review_status:
            return jsonify({'error': 'report_id and review_status are required'}), 400
        
        if review_status not in ['resolved', 'in_progress', 'dismissed']:
            return jsonify({'error': 'Invalid review_status. Must be: resolved, in_progress, or dismissed'}), 400
        
        update_report_review(report_id, review_status, review_notes)
        
        return jsonify({
            'success': True,
            'message': 'Report review updated successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded images"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    # Initialize database on startup
    print("Initializing database...")
    init_db()
    
    print("Starting CleanVision Flask application...")
    print("Access the application at http://127.0.0.1:5000")
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
