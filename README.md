# 💼 Entry-Level Job Scraper

A powerful Streamlit application that scrapes multiple job websites to find entry-level positions and displays them with direct application links.

## 🚀 Features

- **Multi-source scraping**: Scrapes jobs from Indeed, LinkedIn, Glassdoor, and SimplyHired
- **Smart filtering**: Automatically filters for entry-level positions
- **Real-time results**: Gets the latest job postings
- **Interactive interface**: Beautiful, responsive web interface
- **Advanced filtering**: Filter by company, location, source, and keywords
- **Analytics**: Visual charts showing job distribution
- **CSV export**: Download results for offline use
- **Direct application links**: One-click access to job applications

## 📋 Requirements

- Python 3.8+
- Chrome browser (for Selenium)
- Internet connection
- OpenAI API key (for AI features)

## 🛠️ Installation

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd job-scraper
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (for AI features)**
   ```bash
   # Copy the template
   cp env_template.txt .env
   
   # Edit .env file and add your OpenAI API key
   OPENAI_API_KEY=your-openai-api-key-here
   ```

4. **Run the application**
   ```bash
   # Traditional version
   streamlit run app.py
   
   # AI-enhanced version (requires OpenAI API key)
   streamlit run ai_app.py
   ```

5. **Open your browser**
   - The app will automatically open at `http://localhost:8501`
   - If not, manually navigate to the URL shown in the terminal

## 🎯 How to Use

1. **Set search parameters**:
   - Enter keywords (e.g., "entry level software engineer")
   - Specify location (e.g., "United States", "New York")

2. **Select job sources**:
   - Choose which websites to scrape from
   - You can select multiple sources

3. **Start scraping**:
   - Click "Scrape Jobs" button
   - Wait for the process to complete

4. **Browse results**:
   - View job listings with company, location, and salary info
   - Use filters to narrow down results
   - Click "Apply Now" to go directly to the job posting

5. **Export data**:
   - Download results as CSV for offline use

## 📊 Supported Job Sources

| Source | Description | Features |
|--------|-------------|----------|
| **Indeed** | Popular job search engine | Job title, company, location, salary, description |
| **LinkedIn** | Professional networking platform | Job title, company, location, description |
| **Glassdoor** | Company reviews and jobs | Job title, company, location, salary |
| **SimplyHired** | Simple job search platform | Job title, company, location, salary |

## 🔧 Configuration

### Customizing Search Keywords
The app automatically searches for entry-level positions using keywords like:
- "entry level"
- "junior"
- "graduate"
- "intern"
- "trainee"
- "associate"
- "assistant"
- "coordinator"
- "analyst"

### Modifying Scraping Behavior
You can modify the `job_scraper.py` file to:
- Add more job sources
- Change scraping parameters
- Modify filtering criteria
- Adjust scraping limits

## 🚨 Important Notes

- **Rate limiting**: The scraper includes delays to be respectful to websites
- **Legal compliance**: Ensure you comply with websites' terms of service
- **Chrome driver**: The app automatically downloads ChromeDriver
- **Headless mode**: Scraping runs in headless mode for better performance

## 🐛 Troubleshooting

### Common Issues

1. **ChromeDriver issues**:
   - Ensure Chrome browser is installed
   - The app will automatically download the correct ChromeDriver version

2. **Scraping fails**:
   - Check your internet connection
   - Some websites may block automated requests
   - Try running the app again after a few minutes

3. **No results found**:
   - Try different keywords
   - Check if the selected sources have jobs
   - Verify your location setting

4. **Slow performance**:
   - Reduce the number of selected sources
   - The scraping process takes time to be respectful to websites

## 📈 Performance Tips

- **Selective scraping**: Choose only the sources you need
- **Specific keywords**: Use more specific search terms
- **Location filtering**: Specify your preferred location
- **Regular updates**: Run the scraper regularly for fresh results

## 🔒 Privacy and Ethics

- The scraper respects robots.txt files
- Includes appropriate delays between requests
- Uses standard user agents
- Only scrapes publicly available job listings

## 📝 License

This project is for educational and personal use. Please respect the terms of service of the websites being scraped.

## 🤝 Contributing

Feel free to contribute by:
- Adding new job sources
- Improving the UI/UX
- Adding new filtering options
- Optimizing scraping performance
- Adding new analytics features

## 📞 Support

If you encounter any issues:
1. Check the troubleshooting section
2. Ensure all dependencies are installed correctly
3. Verify your internet connection
4. Check if the target websites are accessible

---

**Happy job hunting! 🎯**
