#!/usr/bin/env python3
"""
Setup script for AI-Powered Job Scraper
"""

import os
import sys

def setup_environment():
    """Setup environment for the AI job scraper"""
    print("🚀 Setting up AI-Powered Job Scraper...")
    print("=" * 50)
    
    # Check if .env file exists
    if not os.path.exists('.env'):
        print("📝 Creating .env file from template...")
        try:
            with open('env_template.txt', 'r') as template:
                content = template.read()
            
            with open('.env', 'w') as env_file:
                env_file.write(content)
            
            print("✅ .env file created!")
            print()
            print("⚠️  IMPORTANT: Please edit .env file and add your OpenAI API key!")
            print("   OPENAI_API_KEY=your-api-key-here")
            print()
            print("💡 Get your API key from: https://platform.openai.com/api-keys")
            print()
            
            # Ask if user wants to edit now
            edit_now = input("Would you like to edit the .env file now? (y/n): ").lower().strip()
            if edit_now == 'y':
                print("📝 Opening .env file for editing...")
                if sys.platform == "win32":
                    os.system("notepad .env")
                elif sys.platform == "darwin":
                    os.system("open -e .env")
                else:
                    os.system("nano .env")
        except FileNotFoundError:
            print("❌ env_template.txt not found!")
            return False
    else:
        print("✅ .env file already exists!")
    
    # Check if API key is set
    print()
    print("🔍 Checking API key configuration...")
    
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your-openai-api-key-here":
            print("✅ OpenAI API key is configured!")
            return True
        else:
            print("⚠️  OpenAI API key not properly configured!")
            print("💡 Please edit .env file and set your actual API key")
            return False
    except ImportError:
        print("❌ python-dotenv not installed!")
        print("💡 Run: pip install python-dotenv")
        return False

def install_dependencies():
    """Install required dependencies"""
    print()
    print("📦 Installing dependencies...")
    try:
        import subprocess
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Dependencies installed successfully!")
            return True
        else:
            print("❌ Error installing dependencies:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def main():
    """Main setup function"""
    print("🤖 AI-Powered Job Scraper Setup")
    print("=" * 50)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation!")
        return
    
    # Setup environment
    if not setup_environment():
        print("❌ Setup failed at environment configuration!")
        return
    
    print()
    print("🎉 Setup completed successfully!")
    print()
    print("🚀 You can now run the application:")
    print("   Traditional version: streamlit run app.py")
    print("   AI-enhanced version: streamlit run ai_app.py")
    print()
    print("💡 Or use the run scripts:")
    print("   Windows: run_app.bat")
    print("   Unix/Linux/Mac: ./run_app.sh")
    print()
    print("🌐 The app will open at: http://localhost:8501")

if __name__ == "__main__":
    main()
