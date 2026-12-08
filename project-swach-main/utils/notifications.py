# utils/notifications.py
import pandas as pd
import os
from datetime import datetime

NOTIFICATIONS_FILE = "data/notifications.csv"

def init_notifications():
    """Initialize notifications file if it doesn't exist"""
    if not os.path.exists(NOTIFICATIONS_FILE):
        os.makedirs(os.path.dirname(NOTIFICATIONS_FILE), exist_ok=True)
        df = pd.DataFrame(columns=[
            "id", "report_id", "user", "message", "type", "timestamp", "read"
        ])
        df.to_csv(NOTIFICATIONS_FILE, index=False)

def create_notification(report_id, user, message, notification_type="complaint_registered"):
    """Create a new notification"""
    init_notifications()
    
    try:
        df = pd.read_csv(NOTIFICATIONS_FILE)
        if df.empty or 'id' not in df.columns or df['id'].notna().sum() == 0:
            next_id = 1
        else:
            next_id = int(df["id"].max() + 1)
    except Exception:
        next_id = 1
    
    new_notification = pd.DataFrame([{
        "id": next_id,
        "report_id": report_id,
        "user": user,
        "message": message,
        "type": notification_type,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "read": False
    }])
    
    df = pd.concat([df, new_notification], ignore_index=True)
    df.to_csv(NOTIFICATIONS_FILE, index=False)
    return next_id

def get_user_notifications(username, unread_only=False, user_role=None):
    """Get notifications for a user. Officers see all complaint notifications."""
    if not os.path.exists(NOTIFICATIONS_FILE):
        return pd.DataFrame()
    
    df = pd.read_csv(NOTIFICATIONS_FILE)
    # Officers see all complaint_registered notifications
    if user_role == 'officer':
        # Officers see notifications addressed to them OR all complaint_registered notifications
        user_notifications = df[(df["user"] == username) | (df["type"] == "complaint_registered")].copy()
    else:
        user_notifications = df[df["user"] == username].copy()
    
    if unread_only:
        user_notifications = user_notifications[user_notifications["read"] == False]
    
    return user_notifications.sort_values("timestamp", ascending=False)

def mark_notification_read(notification_id):
    """Mark a notification as read"""
    if not os.path.exists(NOTIFICATIONS_FILE):
        return
    
    df = pd.read_csv(NOTIFICATIONS_FILE)
    df.loc[df["id"] == notification_id, "read"] = True
    df.to_csv(NOTIFICATIONS_FILE, index=False)

def get_unread_count(username, user_role=None):
    """Get count of unread notifications for a user"""
    notifications = get_user_notifications(username, unread_only=True, user_role=user_role)
    return len(notifications)

def notify_complaint_registered(report_id, username, area_name, issue_type):
    """Create notification when complaint is registered"""
    message = f"Complaint #{report_id} registered: {issue_type} in {area_name}"
    create_notification(report_id, username, message, "complaint_registered")

def notify_status_update(report_id, username, old_status, new_status):
    """Create notification when complaint status is updated"""
    message = f"Complaint #{report_id} status updated: {old_status} → {new_status}"
    create_notification(report_id, username, message, "status_update")

