# 🔐 Authentication System Guide

## Overview

The AI Job Scraper now includes a complete authentication system using JSON file storage. Users can create accounts, log in, and their profiles are saved persistently.

## How It Works

### 1. **User Storage**
- All user data is stored in `users.json` (auto-created on first run)
- Passwords are **hashed** using bcrypt (never stored in plain text)
- User profiles are saved with credentials

### 2. **Authentication Flow**

#### **Sign Up:**
1. User enters username, email, and password
2. System checks if username/email already exists
3. Password is hashed using bcrypt
4. User account is created in `users.json`
5. User is automatically logged in

#### **Login:**
1. User enters username and password
2. System loads `users.json` and finds user
3. Password is verified against stored hash
4. If valid, user session is created
5. User profile and saved API key are loaded

#### **Session:**
- User stays logged in during the Streamlit session
- Session clears when:
  - App restarts
  - Browser tab closes
  - User clicks "Logout"
- User must log in again after session ends

### 3. **Profile Management**
- User profiles are saved to `users.json`
- Profile includes: skills, experience, industry, location, goals, etc.
- Profiles persist across sessions
- Each user has their own profile

### 4. **API Key Storage**
- OpenAI API keys are saved per user
- Keys are stored in `users.json` (can be encrypted later)
- Keys are automatically loaded when user logs in
- Each user manages their own API key

## File Structure

```
users.json
{
  "users": [
    {
      "username": "jane_doe",
      "email": "jane@example.com",
      "password_hash": "$2b$12$...",  // Hashed password
      "created_at": "2024-01-15T10:30:00",
      "last_login": "2024-01-15T14:20:00",
      "profile": {
        "skills": ["Python", "JavaScript"],
        "experience_level": "entry",
        "industry": "Technology",
        "location": "United States",
        "job_type": "full-time",
        "career_goals": "Become a data scientist",
        "salary_expectations": "$50,000-$70,000"
      },
      "api_keys": {
        "openai": "sk-..."
      }
    }
  ]
}
```

## Security Features

✅ **Password Hashing**: All passwords are hashed with bcrypt  
✅ **No Plain Text**: Passwords never stored in readable format  
✅ **Input Validation**: Username, email, and password validation  
✅ **Unique Usernames**: Prevents duplicate accounts  
✅ **Session Management**: Secure session state handling  
✅ **File Protection**: `users.json` is in `.gitignore` (not committed)

## User Journey

1. **First Time User:**
   - Opens app → Sees login page
   - Clicks "Sign Up" tab
   - Enters username, email, password
   - Account created → Auto-logged in
   - Sets up profile and API key

2. **Returning User:**
   - Opens app → Sees login page
   - Enters username and password
   - Logs in → Profile and API key loaded
   - Can immediately use AI features

3. **During Session:**
   - User can update profile (saved to JSON)
   - User can update API key (saved to JSON)
   - User can search for jobs
   - All data persists in `users.json`

4. **After Session Ends:**
   - User must log in again
   - Profile and API key are loaded from `users.json`
   - No data is lost

## API Reference

### `auth.py` Functions

#### `create_user(username, email, password)`
Creates a new user account.
- Returns: `(success: bool, message: str, user_data: dict)`

#### `verify_credentials(username, password)`
Verifies login credentials.
- Returns: `(success: bool, message: str, user_data: dict)`

#### `get_user_by_username(username)`
Gets user data by username.
- Returns: `user_data: dict` or `None`

#### `update_user_profile(username, profile)`
Updates user profile data.
- Returns: `(success: bool, message: str)`

#### `save_user_api_key(username, api_key)`
Saves user's OpenAI API key.
- Returns: `(success: bool, message: str)`

#### `get_user_api_key(username)`
Gets user's saved API key.
- Returns: `api_key: str` or `None`

## Installation

1. **Install bcrypt:**
   ```bash
   pip install bcrypt==4.1.2
   ```

2. **Run the app:**
   ```bash
   streamlit run ai_app.py
   ```

3. **First run:**
   - `users.json` will be auto-created
   - Create your first account
   - Start using the app!

## Important Notes

⚠️ **Security:**
- `users.json` contains sensitive data
- It's automatically added to `.gitignore`
- Never commit `users.json` to version control
- For production, consider encrypting API keys

⚠️ **Limitations:**
- JSON file storage is simple but not for high concurrency
- For production with many users, consider upgrading to a database
- Session state is temporary (users log in each session)

⚠️ **Backup:**
- Regularly backup `users.json` if you have important user data
- File can be manually edited if needed (be careful!)

## Future Enhancements

Possible improvements:
- [ ] Encrypt API keys in storage
- [ ] Add password reset functionality
- [ ] Add email verification
- [ ] Migrate to SQLite/PostgreSQL for better scalability
- [ ] Add OAuth login (Google, GitHub)
- [ ] Add session tokens for longer sessions
- [ ] Add user preferences and settings

## Troubleshooting

**Problem:** Can't log in after creating account
- **Solution:** Check that `users.json` was created and contains your user

**Problem:** Profile not saving
- **Solution:** Check file permissions on `users.json`

**Problem:** API key not loading
- **Solution:** Make sure you saved the API key after entering it

**Problem:** Users.json not found
- **Solution:** It's auto-created on first run. Check current directory.

---

**Ready to use!** 🚀

The authentication system is fully functional. Users can now create accounts, log in, and their data persists across sessions!

