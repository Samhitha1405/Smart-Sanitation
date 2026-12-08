# utils/complaint_handler.py
import pandas as pd
import os
from datetime import datetime
import json

COMPLAINTS_FILE = "data/complaints.json"
COMMENTS_FILE = "data/comments.json"

def init_complaint_data():
    """Initialize complaint data structure"""
    if not os.path.exists(COMPLAINTS_FILE):
        os.makedirs(os.path.dirname(COMPLAINTS_FILE), exist_ok=True)
        with open(COMPLAINTS_FILE, 'w') as f:
            json.dump({}, f)
    
    if not os.path.exists(COMMENTS_FILE):
        os.makedirs(os.path.dirname(COMMENTS_FILE), exist_ok=True)
        with open(COMMENTS_FILE, 'w') as f:
            json.dump({}, f)

def add_comment(complaint_id, username, comment, user_role):
    """Add a comment to a complaint"""
    init_complaint_data()
    
    with open(COMMENTS_FILE, 'r') as f:
        comments = json.load(f)
    
    if str(complaint_id) not in comments:
        comments[str(complaint_id)] = []
    
    comments[str(complaint_id)].append({
        'user': username,
        'role': user_role,
        'comment': comment,
        'timestamp': datetime.now().isoformat()
    })
    
    with open(COMMENTS_FILE, 'w') as f:
        json.dump(comments, f, indent=2)
    
    return True

def get_comments(complaint_id):
    """Get all comments for a complaint"""
    if not os.path.exists(COMMENTS_FILE):
        return []
    
    with open(COMMENTS_FILE, 'r') as f:
        comments = json.load(f)
    
    return comments.get(str(complaint_id), [])

def get_complaint_history(df, complaint_id):
    """Get history/timeline of a complaint"""
    try:
        if df is None or df.empty:
            return None
        
        if 'id' not in df.columns:
            return None
        
        complaint = df[df['id'] == complaint_id]
        if complaint.empty:
            return None
        
        complaint = complaint.iloc[0]
        history = []
        
        # Initial report
        date_str = str(complaint.get('date', ''))
        time_str = str(complaint.get('time', ''))
        timestamp_str = f"{date_str} {time_str}".strip()
        
        history.append({
            'event': 'Complaint Registered',
            'timestamp': timestamp_str,
            'user': complaint.get('reported_by', 'Unknown'),
            'details': f"Reported: {complaint.get('issue_type', '')} in {complaint.get('area_name', '')}"
        })
        
        # Status changes (if we track them)
        current_status = complaint.get('status', 'Pending')
        if current_status and current_status != 'Pending':
            history.append({
                'event': f'Status Changed to {current_status}',
                'timestamp': timestamp_str,
                'user': 'System',
                'details': f"Status updated to {current_status}"
            })
    except Exception:
        return None
    
    # Add comments
    comments = get_comments(complaint_id)
    for comment in comments:
        if isinstance(comment, dict) and 'timestamp' in comment:
            history.append({
                'event': 'Comment Added',
                'timestamp': comment.get('timestamp', ''),
                'user': comment.get('user', 'Unknown'),
                'details': comment.get('comment', '')
            })
    
    # Sort by timestamp, handling different timestamp formats
    def parse_timestamp(ts):
        try:
            # Try to parse ISO format
            if 'T' in str(ts):
                return datetime.fromisoformat(str(ts).replace('Z', '+00:00'))
            # Try to parse date-time format
            elif ' ' in str(ts):
                parts = str(ts).split(' ')
                if len(parts) >= 2:
                    date_part = parts[0]
                    time_part = parts[1] if len(parts) > 1 else '00:00:00'
                    return datetime.strptime(f"{date_part} {time_part}", "%Y-%m-%d %H:%M:%S")
            # Try just date
            else:
                return datetime.strptime(str(ts), "%Y-%m-%d")
        except:
            # If parsing fails, return a very old date so it sorts last
            return datetime.min
    
    # Sort by parsed timestamp
    try:
        history.sort(key=lambda x: parse_timestamp(x.get('timestamp', '')), reverse=True)
    except:
        # If sorting fails, return as-is
        pass
    
    return history

def save_complaint_image(complaint_id, image_file):
    """Save uploaded image for a complaint"""
    images_dir = f"data/images/{complaint_id}"
    os.makedirs(images_dir, exist_ok=True)
    
    file_extension = image_file.name.split('.')[-1]
    image_path = os.path.join(images_dir, f"image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}")
    
    with open(image_path, 'wb') as f:
        f.write(image_file.getbuffer())
    
    return image_path

def get_complaint_images(complaint_id):
    """Get all images for a complaint"""
    images_dir = f"data/images/{complaint_id}"
    if not os.path.exists(images_dir):
        return []
    
    try:
        images = []
        for file in os.listdir(images_dir):
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                images.append(os.path.join(images_dir, file))
        return images
    except:
        return []

