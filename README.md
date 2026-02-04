# AI-Powered Web Testing Tool

An intelligent testing framework that converts natural language test cases into automated browser interactions with visual feedback.

## 🌟 Features

- **Natural Language Processing**: Describe tests in plain English
- **AI-Powered Test Generation**: Automatically generates test steps from descriptions
- **Visual Testing**: Watch tests execute with a virtual cursor
- **Detailed Reporting**: Screenshots, logs, and performance metrics
- **Modern Web UI**: Clean, responsive interface for managing tests
- **RESTful API**: Programmatic access to test execution and results

## 🛠️ Prerequisites

- Python 3.8+
- Node.js 16+ (for Playwright)
- Chrome/Firefox/WebKit browsers (for testing)

## 🚀 Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-web-testing-tool.git
   cd ai-web-testing-tool
   ```

2. **Set up a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install
   ```

4. **Configure environment variables**
   Create a `.env` file:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   TEST_BASE_URL=https://your-test-environment.com
   ```

5. **Run the application**
   ```bash
   uvicorn main:app --reload
   ```

6. **Open in browser**
   Visit `http://localhost:8000` to access the web interface

## 🧪 Example Test Cases

Try these test cases to get started:

```
Test login with valid credentials on the admin dashboard
```

```
Navigate to the products page, filter by category 'Electronics', and verify results
```

```
Complete the checkout process with a new user registration
```

## 🏗️ Project Structure

```
.
├── app/
│   ├── core/
│   │   ├── test_runner.py    # Core test execution logic
│   │   └── virtual_cursor.py  # Virtual cursor visualization
│   └── __init__.py
├── static/                   # Static files (CSS, JS, images)
├── templates/               # HTML templates
│   └── index.html           # Main application UI
├── test_results/            # Test execution outputs
├── .env.example             # Example environment variables
├── main.py                  # FastAPI application entry point
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🛠️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `TEST_BASE_URL` | Base URL for tests | `http://localhost:8000` |
| `HEADLESS` | Run browser in headless mode | `false` |
| `SLOW_MO` | Slow down execution by X ms | `100` |

## 🤝 Contributing

1. Fork the repository
2. Create a new branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Powered by [OpenAI](https://openai.com/)
- Browser automation with [Playwright](https://playwright.dev/)
- Beautiful UI with [Tailwind CSS](https://tailwindcss.com/)
- `tests/`: Test cases
