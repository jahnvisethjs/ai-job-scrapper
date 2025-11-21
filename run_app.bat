@echo off
echo Starting AI-Powered Job Scraper...
echo.
echo Installing dependencies...
pip install -r requirements.txt
echo.
echo Checking for environment variables...
if not exist .env (
    echo Creating .env file from template...
    copy env_template.txt .env
    echo.
    echo ⚠️  Please edit .env file and add your OpenAI API key!
    echo    OPENAI_API_KEY=your-api-key-here
    echo.
    pause
)
echo.
echo Starting Streamlit app...
echo The app will open in your browser automatically.
echo If it doesn't, go to: http://localhost:8501
echo.
echo Choose your version:
echo 1. Traditional Job Scraper (app.py)
echo 2. AI-Enhanced Job Scraper (ai_app.py)
set /p choice="Enter choice (1 or 2): "
if "%choice%"=="1" (
    streamlit run app.py
) else if "%choice%"=="2" (
    streamlit run ai_app.py
) else (
    echo Invalid choice. Starting traditional version...
    streamlit run app.py
)
pause
