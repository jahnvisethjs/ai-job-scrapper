#!/usr/bin/env python3
"""Script to create Gemini version of ai_app.py"""

import os
# Get the directory where this script is located
script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)

# Read the original file
with open(os.path.join(parent_dir, 'ai_app.py'), 'r', encoding='utf-8') as f:
    content = f.read()

# Remove duplicate code at the end (lines 920-1089 are duplicates)
# Keep only up to line 920 (end of main function)
lines = content.split('\n')
# Find where the duplicate starts (around line 920)
clean_content = '\n'.join(lines[:920])

# Make replacements
replacements = [
    ('from ai_job_agent import AIJobAgent, JobMatch', 'from ai_job_agent_gemini import AIJobAgentGemini as AIJobAgent, JobMatch'),
    ('OPENAI_API_KEY', 'GEMINI_API_KEY'),
    ('OpenAI API key', 'Gemini API key'),
    ('openai.com/api-keys', 'makersuite.google.com/app/apikey'),
    ('sk-...', 'your-gemini-api-key'),
    ('get_user_api_key(username)', 'get_user_api_key(username, "gemini")'),
    ('save_user_api_key(username, st.session_state.api_key)', 'save_user_api_key(username, st.session_state.api_key, "gemini")'),
    ('Enter your OpenAI API key', 'Enter your Gemini API key'),
    ('Next: Enter your OpenAI API key', 'Next: Enter your Gemini API key'),
    ('Please enter your OpenAI API key', 'Please enter your Gemini API key'),
    ('Or set OPENAI_API_KEY in your .env file', 'Or set GEMINI_API_KEY in your .env file'),
]

for old, new in replacements:
    clean_content = clean_content.replace(old, new)

# Write the new file to the script directory
output_path = os.path.join(script_dir, 'ai_app_gemini.py')
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(clean_content)

print("Created ai_app_gemini.py successfully!")

