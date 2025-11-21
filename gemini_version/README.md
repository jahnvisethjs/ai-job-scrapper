# 🤖 AI Job Scraper - Gemini Version

This is a **testing version** of the AI Job Scraper using **Google Gemini 2.0 Flash** instead of OpenAI.

## 🚀 Features

- **Gemini 2.0 Flash Model** - Fast and efficient AI-powered job matching
- Same features as OpenAI version:
  - Arizona city government job scraping (15 cities)
  - AI-powered job matching with match scores
  - Personalized recommendations
  - User authentication and profiles
  - Resume upload and storage

## 📋 Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Get your Gemini API key:**
   - Go to https://makersuite.google.com/app/apikey
   - Create a new API key
   - Copy the key

3. **Run the app:**
   ```bash
   streamlit run ai_app_gemini.py
   ```

## 🔑 API Key Setup

When you run the app, you'll be prompted to enter your Gemini API key in the UI. The key will be saved to your user profile.

Alternatively, you can set it as an environment variable:
```bash
export GEMINI_API_KEY=your-api-key-here
```

## 📁 Files

- `ai_job_agent_gemini.py` - Gemini-powered AI agent
- `ai_app_gemini.py` - Main Streamlit application
- `job_scraper.py` - Web scraping functionality
- `auth.py` - User authentication
- `requirements.txt` - Python dependencies

## 🔄 Differences from OpenAI Version

1. **API**: Uses Google Gemini API instead of OpenAI
2. **Model**: Uses `gemini-2.5-flash` model (Gemini 2.5 Flash)
3. **API Key**: Uses `GEMINI_API_KEY` instead of `OPENAI_API_KEY`
4. **Response Parsing**: Handles Gemini's response format (may include markdown)

## ⚠️ Testing Only

This version is for **testing purposes only**. The main production version uses OpenAI.

## 📝 Notes

- Gemini responses may include markdown formatting, which is automatically stripped
- The model used is `gemini-2.0-flash-exp` (experimental)
- All other functionality remains the same as the OpenAI version

