"""
Authentication module for user login and profile management
Uses JSON file storage with bcrypt password hashing
"""

import json
import bcrypt
import os
from datetime import datetime
from typing import Dict, Optional, Tuple, Any
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Path to users JSON file
USERS_FILE = "users.json"


def init_users_file():
    """Initialize users.json file if it doesn't exist"""
    if not os.path.exists(USERS_FILE):
        data = {
            "users": []
        }
        with open(USERS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Created {USERS_FILE}")


def load_users() -> Dict[str, Any]:
    """Load users from JSON file"""
    init_users_file()
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logger.error(f"Error loading users: {e}")
        return {"users": []}


def save_users(data: Dict[str, Any]):
    """Save users to JSON file"""
    try:
        with open(USERS_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info("Users saved successfully")
    except Exception as e:
        logger.error(f"Error saving users: {e}")
        raise


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a hash"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        return False


def username_exists(username: str) -> bool:
    """Check if username already exists"""
    data = load_users()
    return any(user['username'] == username for user in data['users'])


def email_exists(email: str) -> bool:
    """Check if email already exists"""
    data = load_users()
    return any(user.get('email', '').lower() == email.lower() for user in data['users'])


def create_user(username: str, email: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Create a new user account
    
    Returns:
        (success: bool, message: str, user_data: Optional[Dict])
    """
    # Validate inputs
    if not username or not username.strip():
        return False, "Username cannot be empty", None
    
    if not email or not email.strip():
        return False, "Email cannot be empty", None
    
    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters", None
    
    # Check if username exists
    if username_exists(username):
        return False, "Username already exists", None
    
    # Check if email exists
    if email_exists(email):
        return False, "Email already registered", None
    
    # Create user object
    user_data = {
        "username": username.strip(),
        "email": email.strip().lower(),
        "password_hash": hash_password(password),
        "created_at": datetime.now().isoformat(),
        "last_login": None,
        "profile_complete": False,  # Track if onboarding is complete
        "profile": {
            "skills": [],
            "experience_level": "entry",
            "industry": "",
            "location": "United States",
            "job_type": "full-time",
            "career_goals": "",
            "salary_expectations": "",
            "interests": [],  # New field
            "locations": [],  # New field (can have multiple)
            "has_bachelors": False,  # New field
            "resume_path": None  # Path to uploaded resume
        }
    }
    
    # Save to file
    try:
        data = load_users()
        data['users'].append(user_data)
        save_users(data)
        logger.info(f"User created: {username}")
        return True, "Account created successfully!", user_data
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        return False, f"Error creating account: {str(e)}", None


def verify_credentials(username: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Verify user credentials
    
    Returns:
        (success: bool, message: str, user_data: Optional[Dict])
    """
    if not username or not password:
        return False, "Username and password are required", None
    
    data = load_users()
    
    # Find user by username
    for user in data['users']:
        if user['username'] == username:
            # Verify password
            if verify_password(password, user['password_hash']):
                # Update last login
                user['last_login'] = datetime.now().isoformat()
                save_users(data)
                logger.info(f"User logged in: {username}")
                # Return user data without password hash
                user_copy = user.copy()
                user_copy.pop('password_hash', None)
                return True, "Login successful!", user_copy
            else:
                return False, "Invalid password", None
    
    return False, "User not found", None


def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Get user data by username (without password hash)"""
    data = load_users()
    for user in data['users']:
        if user['username'] == username:
            user_copy = user.copy()
            user_copy.pop('password_hash', None)
            return user_copy
    return None


def update_user_profile(username: str, profile: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Update user profile data
    
    Returns:
        (success: bool, message: str)
    """
    try:
        data = load_users()
        
        for user in data['users']:
            if user['username'] == username:
                user['profile'] = profile
                save_users(data)
                logger.info(f"Profile updated for: {username}")
                return True, "Profile updated successfully!"
        
        return False, "User not found"
    except Exception as e:
        logger.error(f"Error updating profile: {e}")
        return False, f"Error updating profile: {str(e)}"


def save_user_api_key(username: str, api_key: str) -> Tuple[bool, str]:
    """
    Save user's OpenAI API key (in plain text for now, can be encrypted later)
    
    Returns:
        (success: bool, message: str)
    """
    try:
        data = load_users()
        
        for user in data['users']:
            if user['username'] == username:
                if 'api_keys' not in user:
                    user['api_keys'] = {}
                user['api_keys']['openai'] = api_key
                save_users(data)
                logger.info(f"API key saved for: {username}")
                return True, "API key saved successfully!"
        
        return False, "User not found"
    except Exception as e:
        logger.error(f"Error saving API key: {e}")
        return False, f"Error saving API key: {str(e)}"


def get_user_api_key(username: str) -> Optional[str]:
    """Get user's OpenAI API key"""
    user = get_user_by_username(username)
    if user and 'api_keys' in user and 'openai' in user['api_keys']:
        return user['api_keys']['openai']
    return None


def mark_profile_complete(username: str) -> Tuple[bool, str]:
    """Mark user profile as complete"""
    try:
        data = load_users()
        for user in data['users']:
            if user['username'] == username:
                user['profile_complete'] = True
                save_users(data)
                return True, "Profile marked as complete"
        return False, "User not found"
    except Exception as e:
        logger.error(f"Error marking profile complete: {e}")
        return False, f"Error: {str(e)}"


def save_resume_path(username: str, resume_path: str) -> Tuple[bool, str]:
    """Save resume file path to user profile"""
    try:
        data = load_users()
        for user in data['users']:
            if user['username'] == username:
                user['profile']['resume_path'] = resume_path
                save_users(data)
                return True, "Resume saved successfully"
        return False, "User not found"
    except Exception as e:
        logger.error(f"Error saving resume path: {e}")
        return False, f"Error: {str(e)}"


def logout_user():
    """Clear user session (helper function for Streamlit)"""
    # This is mainly for documentation - actual logout handled in Streamlit session state
    logger.info("User logged out")


# Initialize users file on import
init_users_file()

