from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import asyncio
import json
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Financial Analytics API",
    description="Real-time financial data processing and analytics",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database connection
def get_db_connection():
    """Create and return a database connection"""
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            database=os.getenv("DB_NAME", "financial_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "password"),
            cursor_factory=RealDictCursor
        )
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {e}")
        raise HTTPException(status_code=500, detail="Database connection failed")

# Pydantic models
class MarketData(BaseModel):
    symbol: str
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: int

class PortfolioAsset(BaseModel):
    symbol: str
    name: str
    sector: str
    shares: int
    current_price: float
    value: float
    change: float
    change_percent: float

class TimeRangeRequest(BaseModel):
    symbol: str
    start_date: str
    end_date: str
    interval: str = "1min"

class MovingAverageRequest(BaseModel):
    symbol: str
    days: int = 7
    window: int = 7

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all connected clients"""
        if not self.active_connections:
            return
            
        message_json = json.dumps(message)
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message_json)
            except Exception as e:
                logger.error(f"Error sending message to client: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.active_connections.remove(connection)

manager = ConnectionManager()

# Database initialization
def init_database():
    """Initialize database tables if they don't exist"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Create market_data table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS market_data (
                id SERIAL PRIMARY KEY,
                symbol VARCHAR(10) NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                open_price DECIMAL(10,2) NOT NULL,
                high_price DECIMAL(10,2) NOT NULL,
                low_price DECIMAL(10,2) NOT NULL,
                close_price DECIMAL(10,2) NOT NULL,
                volume BIGINT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, timestamp)
            )
        """)
        
        # Create portfolio table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS portfolio (
                id SERIAL PRIMARY KEY,
                symbol VARCHAR(10) UNIQUE NOT NULL,
                name VARCHAR(100) NOT NULL,
                sector VARCHAR(50) NOT NULL,
                shares INTEGER NOT NULL,
                current_price DECIMAL(10,2) NOT NULL,
                value DECIMAL(15,2) NOT NULL,
                change DECIMAL(10,2) NOT NULL,
                change_percent DECIMAL(8,4) NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_market_data_symbol_timestamp ON market_data(symbol, timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_market_data_timestamp ON market_data(timestamp)")
        
        conn.commit()
        logger.info("Database initialized successfully")
        
    except Exception as e:
        conn.rollback()
        logger.error(f"Error initializing database: {e}")
        raise HTTPException(status_code=500, detail="Database initialization failed")
    finally:
        cursor.close()
        conn.close()

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_database()

# API Endpoints

@app.get("/")
async def root():
    return {"message": "Financial Analytics API", "status": "running"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/symbols")
async def get_symbols():
    """Get list of available trading symbols"""
    symbols = [
        {"symbol": "AAPL", "name": "Apple Inc."},
        {"symbol": "GOOGL", "name": "Alphabet Inc."},
        {"symbol": "MSFT", "name": "Microsoft Corporation"},
        {"symbol": "AMZN", "name": "Amazon.com Inc."},
        {"symbol": "TSLA", "name": "Tesla Inc."},
        {"symbol": "META", "name": "Meta Platforms Inc."},
        {"symbol": "NVDA", "name": "NVIDIA Corporation"},
        {"symbol": "NFLX", "name": "Netflix Inc."}
    ]
    return {"symbols": symbols}

@app.get("/api/market-data/{symbol}")
async def get_market_data(
    symbol: str,
    limit: int = 100,
    interval: str = "1min"
):
    """Get historical market data for a symbol"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Query recent market data
        cursor.execute("""
            SELECT symbol, timestamp, open_price as open, high_price as high, 
                   low_price as low, close_price as close, volume
            FROM market_data 
            WHERE symbol = %s 
            ORDER BY timestamp DESC 
            LIMIT %s
        """, (symbol, limit))
        
        rows = cursor.fetchall()
        
        # Convert to list of dictionaries
        data = []
        for row in rows:
            data.append({
                "symbol": row['symbol'],
                "timestamp": row['timestamp'].isoformat(),
                "open": float(row['open']),
                "high": float(row['high']),
                "low": float(row['low']),
                "close": float(row['close']),
                "volume": int(row['volume'])
            })
        
        # Sort by timestamp ascending for charting
        data.sort(key=lambda x: x['timestamp'])
        
        return {"symbol": symbol, "data": data, "count": len(data)}
        
    except Exception as e:
        logger.error(f"Error fetching market data: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch market data")
    finally:
        cursor.close()
        conn.close()

@app.get("/api/portfolio")
async def get_portfolio():
    """Get current portfolio data"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT symbol, name, sector, shares, current_price, value, 
                   change, change_percent, updated_at
            FROM portfolio 
            ORDER BY value DESC
        """)
        
        rows = cursor.fetchall()
        
        portfolio = []
        for row in rows:
            portfolio.append({
                "symbol": row['symbol'],
                "name": row['name'],
                "sector": row['sector'],
                "shares": int(row['shares']),
                "currentPrice": float(row['current_price']),
                "value": float(row['value']),
                "change": float(row['change']),
                "changePercent": float(row['change_percent'])
            })
        
        return {"portfolio": portfolio, "totalValue": sum(p['value'] for p in portfolio)}
        
    except Exception as e:
        logger.error(f"Error fetching portfolio: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch portfolio data")
    finally:
        cursor.close()
        conn.close()

@app.post("/api/moving-average")
async def calculate_moving_average(request: MovingAverageRequest):
    """
    Calculate moving average using Pandas for on-the-fly data processing
    
    This endpoint demonstrates Python's advantage over Node.js for data processing:
    - Pandas provides optimized, vectorized operations
    - Built-in statistical functions and rolling calculations
    - Memory-efficient data handling for large datasets
    - Rich ecosystem for financial analysis
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get historical data from database
        end_date = datetime.now()
        start_date = end_date - timedelta(days=request.days * 2)  # Get extra data for rolling average
        
        cursor.execute("""
            SELECT timestamp, close_price as close
            FROM market_data 
            WHERE symbol = %s AND timestamp >= %s
            ORDER BY timestamp ASC
        """, (request.symbol, start_date))
        
        rows = cursor.fetchall()
        
        if not rows:
            raise HTTPException(status_code=404, detail="No data found for symbol")
        
        # Convert to pandas DataFrame for efficient processing
        df = pd.DataFrame(rows)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        # Calculate rolling moving average using Pandas
        # This is where Python's Pandas library shines over Node.js:
        # - Vectorized operations are much faster than JavaScript loops
        # - Built-in rolling window functions handle edge cases automatically
        # - Memory efficient for large datasets
        df['ma'] = df['close'].rolling(window=request.window).mean()
        
        # Get recent data with moving averages
        recent_data = df.tail(100).copy()
        recent_data['ma7'] = df['ma']
        
        # Convert back to list of dictionaries
        result = []
        for timestamp, row in recent_data.iterrows():
            if pd.notna(row['ma7']):
                result.append({
                    "timestamp": timestamp.isoformat(),
                    "close": float(row['close']),
                    "ma7": float(row['ma7'])
                })
        
        return {
            "symbol": request.symbol,
            "window": request.window,
            "data": result,
            "count": len(result)
        }
        
    except Exception as e:
        logger.error(f"Error calculating moving average: {e}")
        raise HTTPException(status_code=500, detail="Failed to calculate moving average")
    finally:
        cursor.close()
        conn.close()

@app.get("/api/ytd-performance/{symbol}")
async def get_ytd_performance(symbol: str):
    """
    Calculate Year-to-Date performance using Pandas
    
    Python's advantage for this calculation:
    - Pandas handles date ranges and financial calculations elegantly
    - Built-in resampling and aggregation functions
    - Efficient handling of time series data
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get YTD data (current year)
        current_year = datetime.now().year
        start_of_year = datetime(current_year, 1, 1)
        
        cursor.execute("""
            SELECT timestamp, close_price as close
            FROM market_data 
            WHERE symbol = %s AND timestamp >= %s
            ORDER BY timestamp ASC
        """, (symbol, start_of_year))
        
        rows = cursor.fetchall()
        
        if not rows:
            raise HTTPException(status_code=404, detail="No YTD data found for symbol")
        
        # Convert to pandas DataFrame
        df = pd.DataFrame(rows)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        # Calculate YTD performance
        start_price = df['close'].iloc[0]
        end_price = df['close'].iloc[-1]
        ytd_return = ((end_price - start_price) / start_price) * 100
        
        # Calculate monthly performance
        monthly_data = df.resample('M')['close'].agg(['first', 'last'])
        monthly_performance = []
        
        for date, row in monthly_data.iterrows():
            if pd.notna(row['first']) and pd.notna(row['last']):
                monthly_return = ((row['last'] - row['first']) / row['first']) * 100
                monthly_performance.append({
                    "month": date.strftime('%B %Y'),
                    "startPrice": float(row['first']),
                    "endPrice": float(row['last']),
                    "return": float(monthly_return)
                })
        
        return {
            "symbol": symbol,
            "ytdReturn": float(ytd_return),
            "startPrice": float(start_price),
            "currentPrice": float(end_price),
            "monthlyPerformance": monthly_performance,
            "dataPoints": len(df)
        }
        
    except Exception as e:
        logger.error(f"Error calculating YTD performance: {e}")
        raise HTTPException(status_code=500, detail="Failed to calculate YTD performance")
    finally:
        cursor.close()
        conn.close()

@app.get("/api/volume-analysis/{symbol}")
async def get_volume_analysis(symbol: str, days: int = 30):
    """
    Analyze trading volume patterns using Pandas
    
    Python's data analysis capabilities:
    - Advanced statistical functions
    - Time series analysis tools
    - Efficient data aggregation and grouping
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        cursor.execute("""
            SELECT timestamp, volume, close_price as close
            FROM market_data 
            WHERE symbol = %s AND timestamp >= %s
            ORDER BY timestamp ASC
        """, (symbol, start_date))
        
        rows = cursor.fetchall()
        
        if not rows:
            raise HTTPException(status_code=404, detail="No volume data found for symbol")
        
        # Convert to pandas DataFrame
        df = pd.DataFrame(rows)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        
        # Volume analysis using Pandas
        avg_volume = df['volume'].mean()
        volume_std = df['volume'].std()
        max_volume = df['volume'].max()
        min_volume = df['volume'].min()
        
        # Volume-weighted average price (VWAP)
        df['volume_price'] = df['volume'] * df['close']
        vwap = df['volume_price'].sum() / df['volume'].sum()
        
        # Volume spikes (days with volume > 2 standard deviations above average)
        volume_threshold = avg_volume + (2 * volume_std)
        spike_days = df[df['volume'] > volume_threshold]
        
        return {
            "symbol": symbol,
            "analysisPeriod": f"{days} days",
            "averageVolume": int(avg_volume),
            "volumeStdDev": int(volume_std),
            "maxVolume": int(max_volume),
            "minVolume": int(min_volume),
            "vwap": float(vwap),
            "volumeSpikes": len(spike_days),
            "highVolumeDays": [
                {
                    "date": idx.strftime('%Y-%m-%d'),
                    "volume": int(row['volume']),
                    "price": float(row['close'])
                }
                for idx, row in spike_days.iterrows()
            ]
        }
        
    except Exception as e:
        logger.error(f"Error analyzing volume: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze volume data")
    finally:
        cursor.close()
        conn.close()

# WebSocket endpoint for real-time data streaming
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time financial data streaming"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# Background task for data simulation
@app.on_event("startup")
async def startup_background_tasks():
    """Start background task for simulating real-time data"""
    asyncio.create_task(simulate_real_time_data())

async def simulate_real_time_data():
    """Simulate real-time market data updates"""
    symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA", "NFLX"]
    
    while True:
        try:
            # Generate random market data
            current_time = datetime.now()
            
            for symbol in symbols:
                # Simulate price movement
                base_price = 150 if symbol != "GOOGL" else 2800
                price_change = (np.random.random() - 0.5) * 10
                current_price = base_price + price_change
                
                market_data = {
                    "symbol": symbol,
                    "timestamp": current_time.isoformat(),
                    "open": current_price - np.random.random() * 2,
                    "high": current_price + np.random.random() * 5,
                    "low": current_price - np.random.random() * 5,
                    "close": current_price,
                    "volume": int(np.random.random() * 1000000) + 100000
                }
                
                # Store in database
                await store_market_data(market_data)
                
                # Broadcast to connected clients
                await manager.broadcast({
                    "type": "market_update",
                    "payload": market_data
                })
            
            # Update portfolio values
            await update_portfolio_values()
            
            # Wait 5 seconds before next update
            await asyncio.sleep(5)
            
        except Exception as e:
            logger.error(f"Error in simulation: {e}")
            await asyncio.sleep(5)

async def store_market_data(data: Dict[str, Any]):
    """Store market data in database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO market_data (symbol, timestamp, open_price, high_price, low_price, close_price, volume)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (symbol, timestamp) DO UPDATE SET
                open_price = EXCLUDED.open_price,
                high_price = EXCLUDED.high_price,
                low_price = EXCLUDED.low_price,
                close_price = EXCLUDED.close_price,
                volume = EXCLUDED.volume
        """, (
            data['symbol'],
            data['timestamp'],
            data['open'],
            data['high'],
            data['low'],
            data['close'],
            data['volume']
        ))
        
        conn.commit()
        
    except Exception as e:
        logger.error(f"Error storing market data: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

async def update_portfolio_values():
    """Update portfolio values based on latest market data"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get latest prices for all symbols
        cursor.execute("""
            SELECT symbol, close_price as close
            FROM market_data md
            INNER JOIN (
                SELECT symbol, MAX(timestamp) as max_time
                FROM market_data
                GROUP BY symbol
            ) latest ON md.symbol = latest.symbol AND md.timestamp = latest.max_time
        """)
        
        latest_prices = {row['symbol']: float(row['close']) for row in cursor.fetchall()}
        
        # Update portfolio values
        for symbol, price in latest_prices.items():
            # Get current portfolio data
            cursor.execute("""
                SELECT shares, value, current_price
                FROM portfolio 
                WHERE symbol = %s
            """, (symbol,))
            
            row = cursor.fetchone()
            if row:
                shares = int(row['shares'])
                old_price = float(row['current_price'])
                new_value = shares * price
                change = price - old_price
                change_percent = (change / old_price) * 100 if old_price > 0 else 0
                
                # Update portfolio
                cursor.execute("""
                    UPDATE portfolio 
                    SET current_price = %s, value = %s, change = %s, change_percent = %s, updated_at = NOW()
                    WHERE symbol = %s
                """, (price, new_value, change, change_percent, symbol))
        
        conn.commit()
        
        # Broadcast portfolio updates
        cursor.execute("""
            SELECT symbol, name, sector, shares, current_price, value, change, change_percent
            FROM portfolio 
            ORDER BY value DESC
        """)
        
        portfolio_data = []
        for row in cursor.fetchall():
            portfolio_data.append({
                "symbol": row['symbol'],
                "name": row['name'],
                "sector": row['sector'],
                "shares": int(row['shares']),
                "currentPrice": float(row['current_price']),
                "value": float(row['value']),
                "change": float(row['change']),
                "changePercent": float(row['change_percent'])
            })
        
        await manager.broadcast({
            "type": "portfolio_update",
            "payload": portfolio_data
        })
        
    except Exception as e:
        logger.error(f"Error updating portfolio: {e}")
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )