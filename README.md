# MarketAI

AI-powered stock market analysis dashboard with real-time data and intelligent insights.

![MarketAI Dashboard](static/screenshot.jpg)

## Features

### Core Functionality
- **Real-time Stock Data** - Live prices, volume, market cap, and key metrics via yfinance
- **Price History Charts** - Interactive line charts with multiple timeframe options (1D, 5D, 1M, 3M, 6M, 1Y)
- **Stock Comparison** - Compare up to 10 stocks side-by-side
- **AI-Powered Analysis** - Comprehensive analysis using Groq's llama3-8b-8192 model
- **Market Sentiment** - AI-generated sentiment analysis from news sources

### AI Analysis Features
- Recommendation (Buy/Hold/Sell) with confidence score
- Key factors affecting the stock
- Risks and opportunities analysis
- Technical analysis (trend, support/resistance levels, momentum)
- Short-term and long-term outlook
- Price target estimation

### User Interface
- Dark trading terminal aesthetic
- Responsive design (mobile-friendly)
- Watchlist with localStorage persistence
- Auto-refresh prices every 60 seconds
- Loading states and error handling

## Tech Stack

### Backend
- **Flask** - Web framework
- **Groq** - AI/LLM API (llama3-8b-8192)
- **yfinance** - Stock market data
- **duckduckgo-search** - News search

### Frontend
- **Vanilla JavaScript** - No framework
- **Chart.js** - Interactive charts
- **CSS3** - Custom dark theme

### Configuration
- **python-dotenv** - Environment variable management

## Getting Started

### Prerequisites
- Python 3.10+
- API keys (see below)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/marketai.git
cd marketai
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
```

5. Edit `.env` with your API keys:
```
# Required - Get from https://console.groq.com
GROQ_API_KEY=your-groq-api-key-here

# Optional - Generate a secure secret key
SECRET_KEY=your-production-secret-key
```

6. Run the application:
```bash
python app.py
```

7. Open browser:
```
http://localhost:5000
```

### API Keys Required

| Service | Key | Source |
|---------|-----|--------|
| Groq API | `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) |

## API Documentation

### Endpoints

#### Stock Data
```
GET /api/v1/stock/<symbol>
GET /api/v1/stock/<symbol>/history?period=1mo
GET /api/v1/stock/compare?symbols=AAPL,GOOGL,MSFT
```

#### Analysis
```
POST /api/v1/analyze
Body: { "symbol": "AAPL" }

GET /api/v1/analyze/health
```

### Example Usage

```bash
# Get stock data
curl http://localhost:5000/api/v1/stock/AAPL

# Get price history
curl "http://localhost:5000/api/v1/stock/AAPL/history?period=1mo"

# Compare stocks
curl "http://localhost:5000/api/v1/stock/compare?symbols=AAPL,GOOGL,MSFT"

# Run AI analysis
curl -X POST http://localhost:5000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL"}'

# Check health
curl http://localhost:5000/api/v1/analyze/health
```

## Project Structure

```
marketai/
├── app.py                 # Application entry point
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── .gitignore            # Git ignore rules
├── backend/
│   ├── app.py            # Flask factory
│   ├── services/
│   │   ├── ai_service.py         # Groq API integration
│   │   ├── market_service.py   # Stock data (yfinance)
│   │   ├── news_service.py     # News search (DDG)
│   │   └── analysis_service.py # AI analysis orchestration
│   ├── routes/
│   │   ├── stock.py            # Stock endpoints
│   │   └── analyze.py         # Analysis endpoints
│   └── utils/
│       ├── responses.py       # API response helpers
│       ├── validators.py     # Input validation
│       └── logger.py          # Logging setup
├── templates/
│   └── index.html         # Dashboard template
└── static/
    ├── css/
    │   └── style.css     # Dashboard styles
    └── js/
        └── app.js       # Dashboard JavaScript
```

## Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | Environment (development/production) |
| `SECRET_KEY` | - | Flask secret key |
| `PORT` | `5000` | Server port |
| `GROQ_API_KEY` | - | Groq API key (required) |
| `GROQ_MODEL` | `llama3-8b-8192` | AI model |
| `GROQ_MAX_TOKENS` | `1024` | Max response tokens |
| `YFINANCE_ENABLED` | `true` | Enable stock data |
| `DDG_SEARCH_ENABLED` | `true` | Enable news search |
| `LOG_LEVEL` | `INFO` | Logging level |

## Caching

MarketAI includes a built-in cache for improved performance:

- **Stock data**: 5 minutes
- **Price history**: 5 minutes
- **News**: 5 minutes

Cache is automatically cleared when restarting the application.

## Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-cov

# Run tests
pytest
```

### Code Quality
```bash
# Type checking
pip install mypy
mypy marketai/

# Linting
pip install ruff
ruff check marketai/
```

## Production Deployment

### Security Checklist
- [ ] Set `SECRET_KEY` to a secure random value
- [ ] Set `FLASK_ENV=production`
- [ ] Set `LOG_LEVEL=WARNING`
- [ ] Configure `CORS_ORIGINS` to specific domains
- [ ] Enable HTTPS/SSL
- [ ] Set up rate limiting

### Example Production Config
```bash
FLASK_ENV=production
SECRET_KEY=<generate-secure-random-key>
LOG_LEVEL=WARNING
CORS_ORIGINS=https://yourdomain.com
```

### Docker (Optional)
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV FLASK_ENV=production
EXPOSE 5000
CMD ["python", "app.py"]
```

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "AI service not available" | Check `GROQ_API_KEY` in `.env` |
| "Stock not found" | Verify symbol is valid (e.g., AAPL, GOOGL) |
| "No historical data" | yfinance may be rate limited; try later |
| "CORS errors" | Check `CORS_ORIGINS` in config |

### Logging
Logs are written to stdout. Check console output for debugging:
```bash
python app.py  # Development mode with debug logging
```

## License

MIT License - See [LICENSE](LICENSE) for details.

## Disclaimer

**NOT FINANCIAL ADVICE**

The information provided by MarketAI is for educational and informational purposes only. It does not constitute:

- Financial advice
- Investment recommendations
- Trading signals
- Legal or tax advice

Stock trading involves substantial risk. Past performance does not guarantee future results. Always:

- Do your own research
- Consult with qualified financial professionals
- Only invest what you can afford to lose
- Understand the risks involved

The AI analysis is generated by machine learning models and should be used as one of many inputs in your decision-making process, not as the sole basis for investment decisions.

---

Built with ❤️ using Flask, Groq, and yfinance