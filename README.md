# Financial Analytics & Reporting Platform

A professional Real-Time Financial Analytics & Reporting Platform built with Vue.js (Composition API), FastAPI, PostgreSQL, and D3.js.

## 🚀 Features

### Real-Time Data Processing
- **WebSocket Streaming**: Live financial data updates with automatic reconnection
- **High-Frequency Data**: Simulated real-time transaction/ticker data
- **Data Persistence**: PostgreSQL database with optimized indexing

### Advanced Data Visualization
- **D3.js Candlestick Charts**: Interactive price history with technical indicators
- **Treemap Portfolio Visualization**: Hierarchical portfolio allocation view
- **Real-Time Updates**: Smooth animations and reactive data binding

### Professional Analytics
- **Pandas Integration**: On-the-fly data processing and aggregations
- **Moving Averages**: 7-day rolling calculations with customizable windows
- **YTD Performance**: Year-to-date analysis with monthly breakdowns
- **Volume Analysis**: Trading volume patterns and VWAP calculations

### Export & Reporting
- **CSV/JSON Export**: Download chart data, portfolio summaries, and metrics
- **PDF Reports**: Generate professional financial reports
- **Multiple Formats**: Support for various export options

### Bloomberg Terminal UI
- **Dark Theme**: Professional terminal-style interface
- **High Data Density**: Information-rich layout optimized for finance
- **Responsive Design**: Works on desktop and tablet devices

## 🛠️ Tech Stack

### Frontend
- **Vue.js 3** with Composition API
- **Pinia** for state management
- **D3.js** for data visualization
- **Tailwind CSS** for styling
- **Vite** for build tooling

### Backend
- **FastAPI** for high-performance API
- **Python** with Pandas for data processing
- **PostgreSQL** for data storage
- **WebSockets** for real-time communication
- **Uvicorn** for ASGI server

### Key Libraries
- **D3.js**: Professional data visualization
- **Pandas**: Advanced data analysis and manipulation
- **Psycopg2**: PostgreSQL adapter for Python
- **NumPy**: Numerical computing

## 📦 Installation

### Prerequisites
- Node.js 16+ 
- Python 3.8+
- PostgreSQL 12+

### Frontend Setup
```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

### Backend Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r backend/requirements.txt

# Set up environment variables
cp backend/.env.example backend/.env
# Edit backend/.env with your database credentials

# Set up database
# 1. Create database: CREATE DATABASE financial_db;
# 2. Run SQL script: psql -d financial_db -f backend/database.sql

# Start backend server
cd backend
python main.py
```

## 🏗️ Architecture

### System Architecture Overview

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Vue.js App    │    │   FastAPI        │    │   PostgreSQL    │
│                 │    │   Backend        │    │   Database      │
│  ┌───────────┐  │    │  ┌─────────────┐ │    │  ┌───────────┐  │
│  │ D3 Charts │  │◄──►│  │ WebSocket   │ │◄──►│  │ Market    │  │
│  └───────────┘  │    │  │ Endpoints   │ │    │  │ Data      │  │
│  ┌───────────┐  │    │  └─────────────┘ │    │  └───────────┘  │
│  │ Pinia     │  │    │  ┌─────────────┐ │    │  ┌───────────┐  │
│  │ Store     │  │◄──►│  │ Pandas      │ │◄──►│  │ Portfolio │  │
│  └───────────┘  │    │  │ Processing  │ │    │  └───────────┘  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Why Python over Node.js for Financial Analytics?

1. **Data Processing Performance**: Pandas provides vectorized operations that are significantly faster than JavaScript loops for large datasets
2. **Rich Ecosystem**: Mature libraries for financial analysis, statistical computing, and scientific computing
3. **Memory Efficiency**: Better handling of large time series datasets
4. **Built-in Functions**: Advanced statistical functions and rolling calculations out of the box
5. **Financial Libraries**: Extensive ecosystem (NumPy, SciPy, scikit-learn) for quantitative analysis

### WebSocket Management

The Python backend efficiently manages WebSocket connections:
- **Connection Pooling**: Handles multiple concurrent clients
- **Data Broadcasting**: Real-time updates to all connected clients
- **Automatic Reconnection**: Built-in retry logic with exponential backoff
- **Data Persistence**: All real-time data is stored in PostgreSQL for historical analysis

## 📊 D3.js Components

### Candlestick Chart Features
- **Real-time Updates**: Smooth animations for new data points
- **Technical Indicators**: Moving averages, volume bars
- **Interactive Elements**: Hover tooltips, zoom, pan
- **Performance Optimized**: Efficient DOM updates using D3's data binding
- **Responsive Design**: Adapts to container size changes

### Treemap Portfolio Visualization
- **Hierarchical Data**: Sector-based portfolio allocation
- **Color Coding**: Visual distinction by asset class
- **Interactive Tooltips**: Detailed asset information on hover
- **Real-time Updates**: Live portfolio value changes
- **Text Wrapping**: Automatic label fitting within tiles

## 📈 Performance Optimizations

### Frontend Optimizations
- **Virtualization**: Only render visible chart elements
- **Debounced Updates**: Prevent excessive re-renders
- **Efficient D3 Updates**: Use D3's enter/update/exit pattern
- **Memory Management**: Clean up event listeners and timers

### Backend Optimizations
- **Database Indexing**: Optimized queries with proper indexes
- **Connection Pooling**: Efficient database connection management
- **Async Processing**: Non-blocking I/O operations
- **Caching Strategy**: Cache frequently accessed data

### Data Processing Optimizations
- **Pandas Vectorization**: Use vectorized operations instead of loops
- **Memory Efficient**: Process data in chunks for large datasets
- **Parallel Processing**: Utilize multiple CPU cores when possible
- **Query Optimization**: Use database-native functions when available

## 🔧 API Endpoints

### Market Data Endpoints
```http
GET /api/market-data/{symbol}?limit=100
GET /api/moving-average
POST /api/moving-average
GET /api/ytd-performance/{symbol}
GET /api/volume-analysis/{symbol}?days=30
```

### Portfolio Endpoints
```http
GET /api/portfolio
GET /api/symbols
```

### WebSocket Endpoint
```http
WebSocket /ws
```

## 📋 Usage Examples

### Starting the Application
```bash
# Terminal 1: Start frontend
npm run dev

# Terminal 2: Start backend
cd backend && python main.py
```

### Accessing the Dashboard
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### Sample API Calls

#### Get Moving Average
```bash
curl -X POST "http://localhost:8000/api/moving-average" \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "window": 7}'
```

#### Get YTD Performance
```bash
curl "http://localhost:8000/api/ytd-performance/AAPL"
```

#### WebSocket Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Real-time update:', data);
};
```

## 🎨 UI Components

### Market Overview Widget
- Current price and change indicators
- 24h volume and market cap
- Key metrics (open, high, low, prev close)
- Symbol selector with popular assets

### Chart Components
- Interactive candlestick charts with technical indicators
- Real-time portfolio treemap visualization
- Responsive design with smooth animations

### Export Controls
- CSV/JSON export for different data types
- PDF report generation
- Multiple report formats and time ranges

## 🔒 Security Considerations

- **CORS Configuration**: Properly configured cross-origin resource sharing
- **Input Validation**: Pydantic models for API request validation
- **Database Security**: Parameterized queries to prevent SQL injection
- **Environment Variables**: Sensitive configuration stored securely

## 🚀 Deployment

### Production Setup
1. **Database**: Set up PostgreSQL with proper backups
2. **Backend**: Use production WSGI server (Gunicorn)
3. **Frontend**: Build for production with `npm run build`
4. **Reverse Proxy**: Configure Nginx for SSL and load balancing
5. **Monitoring**: Set up logging and performance monitoring

### Docker Deployment (Optional)
```bash
# Build and run with Docker Compose
docker-compose up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **D3.js Team**: For the powerful data visualization library
- **FastAPI Team**: For the excellent async web framework
- **Pandas Community**: For the incredible data analysis capabilities
- **Vue.js Team**: For the reactive frontend framework

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the API documentation at `/docs`
- Review the code comments for implementation details

---

**Built with ❤️ for financial professionals and developers**