"""
Database module for CleanVision
Handles SQLite database operations for users and reports
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple

DB_PATH = 'database/cleanvision.db'

def get_db_connection():
    """Create and return a database connection"""
    # Ensure database directory exists
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

def init_db():
    """Initialize database with users and reports tables"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            total_points INTEGER DEFAULT 0,
            contribution_count INTEGER DEFAULT 0,
            last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create reports table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            image_path TEXT NOT NULL,
            status TEXT NOT NULL,
            points_awarded INTEGER NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            location TEXT,
            reported_to_officials INTEGER DEFAULT 0,
            reviewed_by_official INTEGER DEFAULT 0,
            review_status TEXT DEFAULT 'pending',
            review_notes TEXT,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # Add new columns to existing reports table if they don't exist (for migration)
    try:
        cursor.execute('ALTER TABLE reports ADD COLUMN reported_to_officials INTEGER DEFAULT 0')
    except sqlite3.OperationalError:
        pass  # Column already exists
    
    try:
        cursor.execute('ALTER TABLE reports ADD COLUMN reviewed_by_official INTEGER DEFAULT 0')
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute('ALTER TABLE reports ADD COLUMN review_status TEXT DEFAULT "pending"')
    except sqlite3.OperationalError:
        pass
    
    try:
        cursor.execute('ALTER TABLE reports ADD COLUMN review_notes TEXT')
    except sqlite3.OperationalError:
        pass
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

def get_or_create_user(username: str) -> int:
    """Get user_id for username, create if doesn't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if user exists
    cursor.execute('SELECT user_id FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    
    if user:
        user_id = user['user_id']
        # Update last_active
        cursor.execute(
            'UPDATE users SET last_active = ? WHERE user_id = ?',
            (datetime.now(), user_id)
        )
    else:
        # Create new user
        cursor.execute(
            'INSERT INTO users (username, total_points, contribution_count) VALUES (?, 0, 0)',
            (username,)
        )
        user_id = cursor.lastrowid
    
    conn.commit()
    conn.close()
    return user_id

def insert_report(user_id: int, image_path: str, status: str, points_awarded: int, location: Optional[str] = None) -> int:
    """Insert a new report and return report_id"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO reports (user_id, image_path, status, points_awarded, location)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, image_path, status, points_awarded, location))
    
    report_id = cursor.lastrowid
    
    # Update user's total points and contribution count
    cursor.execute('''
        UPDATE users 
        SET total_points = total_points + ?,
            contribution_count = contribution_count + 1,
            last_active = ?
        WHERE user_id = ?
    ''', (points_awarded, datetime.now(), user_id))
    
    conn.commit()
    conn.close()
    return report_id

def get_user_profile(user_id: int) -> Optional[Dict]:
    """Get user profile with total points and contribution count"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    
    conn.close()
    
    if user:
        return dict(user)
    return None

def get_user_reports(user_id: int, limit: int = 20) -> List[Dict]:
    """Get recent reports for a user"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM reports 
        WHERE user_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (user_id, limit))
    
    reports = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return reports

def get_leaderboard(limit: int = 10) -> List[Dict]:
    """Get top users by total points"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_id, username, total_points, contribution_count, last_active
        FROM users
        ORDER BY total_points DESC, contribution_count DESC
        LIMIT ?
    ''', (limit,))
    
    leaderboard = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return leaderboard

def get_total_users() -> int:
    """Get total number of users"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as count FROM users')
    count = cursor.fetchone()['count']
    conn.close()
    return count

def get_total_reports() -> int:
    """Get total number of reports"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) as count FROM reports')
    count = cursor.fetchone()['count']
    conn.close()
    return count

def mark_report_for_officials(report_id: int):
    """Mark a report as reported to officials (for unclean areas)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE reports 
        SET reported_to_officials = 1, review_status = 'pending'
        WHERE report_id = ?
    ''', (report_id,))
    conn.commit()
    conn.close()

def get_pending_official_reports(limit: int = 50) -> List[Dict]:
    """Get reports that need official attention (unclean areas)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.*, u.username
        FROM reports r
        JOIN users u ON r.user_id = u.user_id
        WHERE r.reported_to_officials = 1 
        AND r.review_status = 'pending'
        AND r.status = 'unclean'
        ORDER BY r.timestamp DESC
        LIMIT ?
    ''', (limit,))
    reports = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return reports

def get_all_official_reports(limit: int = 100) -> List[Dict]:
    """Get all reports that were reported to officials"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.*, u.username
        FROM reports r
        JOIN users u ON r.user_id = u.user_id
        WHERE r.reported_to_officials = 1
        ORDER BY r.timestamp DESC
        LIMIT ?
    ''', (limit,))
    reports = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return reports

def update_report_review(report_id: int, review_status: str, review_notes: Optional[str] = None):
    """Update report review status by an official"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE reports 
        SET review_status = ?, 
            review_notes = ?,
            reviewed_by_official = 1
        WHERE report_id = ?
    ''', (review_status, review_notes, report_id))
    conn.commit()
    conn.close()

def get_unclean_reports_count() -> int:
    """Get count of unclean reports that need attention"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) as count 
        FROM reports 
        WHERE status = 'unclean' 
        AND reported_to_officials = 1 
        AND review_status = 'pending'
    ''')
    count = cursor.fetchone()['count']
    conn.close()
    return count
