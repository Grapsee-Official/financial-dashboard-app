<template>
  <div id="app" class="app">
    <!-- HEADER -->
    <header>
      <div>
        <div class="logo">APEX<span>FINANCIAL ANALYTICS PLATFORM v3.1</span></div>
      </div>
      <div class="header-nav">
        <button 
          class="nav-btn" 
          :class="{ active: currentPage === 'markets' }" 
          @click="navigateTo('markets')"
        >
          MARKETS
        </button>
        <button 
          class="nav-btn" 
          :class="{ active: currentPage === 'architecture' }" 
          @click="navigateTo('architecture')"
        >
          ARCHITECTURE
        </button>
        <button 
          class="nav-btn" 
          :class="{ active: currentPage === 'reports' }" 
          @click="navigateTo('reports')"
        >
          REPORTS
        </button>
        <button 
          class="nav-btn" 
          :class="{ active: currentPage === 'alerts' }" 
          @click="navigateTo('alerts')"
        >
          ALERTS
        </button>
      </div>
      <div class="header-status">
        <div class="status-item">
          <div class="status-dot"></div>
          <span>WS LIVE</span>
        </div>
        <div class="status-item">LATENCY: <span id="latency" :style="{ color: 'var(--accent-green)' }">{{ latency }}ms</span></div>
        <div class="market-time" id="clock">{{ currentTime }}</div>
      </div>
    </header>

    <!-- TICKER TAPE (Always visible) -->
    <div class="ticker-tape">
      <div class="ticker-inner" ref="tickerInner">
        <div v-for="(item, index) in tickerSymbols" :key="index" class="ticker-item">
          <span class="ticker-symbol">{{ item.sym }}</span>
          <span class="ticker-price">{{ formatPrice(item.price) }}</span>
          <span :class="['ticker-change', item.change >= 0 ? 'up' : 'down']">{{ item.change >= 0 ? '▲' : '▼' }} {{ Math.abs(item.pct).toFixed(2) }}%</span>
        </div>
      </div>
    </div>

    <!-- MAIN CONTENT - Conditional Pages -->
    <main class="main-content">
      <!-- Markets Page -->
      <MarketsPage 
        v-if="currentPage === 'markets'"
        :symbols="symbols"
        :selected-sym="selectedSym"
        :price-data="priceData"
        :tf="tf"
        :portfolio-value="portfolioValue"
        :portfolio-change="portfolioChange"
        :portfolio-change-percent="portfolioChangePercent"
        :allocations="allocations"
        :alloc-colors="allocColors"
        :stats="stats"
        :stats-row="statsRow"
        :order-book="orderBook"
        :trades="trades"
        :tooltip="tooltip"
        :tooltip-style="tooltipStyle"
        @select-sym="selectSym"
        @set-tf="setTF"
        @chart-mounted="handleChartMounted"
        ref="marketsPageRef"
      />

      <!-- Architecture Page -->
      <ArchitecturePage 
        v-if="currentPage === 'architecture'"
      />

      <!-- Reports Page -->
      <ReportsPage 
        v-if="currentPage === 'reports'"
        :symbols="symbols"
        :price-data="priceData"
        :portfolio-data="portfolioData"
      />

      <!-- Alerts Page -->
      <AlertsPage 
        v-if="currentPage === 'alerts'"
      />
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, computed, nextTick } from 'vue'
import * as d3 from 'd3'

// Import page components
import MarketsPage from './components/MarketsPage.vue'
import ArchitecturePage from './components/ArchitecturePage.vue'
import ReportsPage from './components/ReportsPage.vue'
import AlertsPage from './components/AlertsPage.vue'

// ============= DATA =============
const SYMBOLS = [
  { sym: 'AAPL', name: 'Apple Inc.', price: 187.42, change: 2.84, pct: 1.54, vol: 72.3, sector: 'Tech' },
  { sym: 'MSFT', name: 'Microsoft Corp.', price: 412.87, change: 5.23, pct: 1.28, vol: 31.1, sector: 'Tech' },
  { sym: 'GOOGL', name: 'Alphabet Inc.', price: 174.33, change: -1.12, pct: -0.64, vol: 24.7, sector: 'Tech' },
  { sym: 'TSLA', name: 'Tesla Inc.', price: 248.91, change: 8.77, pct: 3.65, vol: 118.2, sector: 'EV' },
  { sym: 'NVDA', name: 'NVIDIA Corp.', price: 875.44, change: 22.18, pct: 2.60, vol: 58.9, sector: 'Semi' },
  { sym: 'META', name: 'Meta Platforms', price: 509.12, change: -3.44, pct: -0.67, vol: 19.8, sector: 'Social' },
  { sym: 'AMZN', name: 'Amazon.com Inc.', price: 192.77, change: 1.23, pct: 0.64, vol: 33.4, sector: 'E-Comm' },
  { sym: 'JPM', name: 'JPMorgan Chase', price: 202.34, change: -0.88, pct: -0.43, vol: 12.1, sector: 'Bank' },
  { sym: 'BRK.B', name: 'Berkshire Hathaway', price: 398.55, change: 0.45, pct: 0.11, vol: 5.8, sector: 'Inv' },
  { sym: 'SPY', name: 'SPDR S&P 500 ETF', price: 521.34, change: 3.12, pct: 0.60, vol: 89.4, sector: 'ETF' },
  { sym: 'GLD', name: 'SPDR Gold Trust', price: 218.77, change: 1.08, pct: 0.50, vol: 14.2, sector: 'Comm' },
  { sym: 'BTC-X', name: 'Bitcoin Index', price: 68421.33, change: 1847.22, pct: 2.77, vol: 38.1, sector: 'Crypto' },
]

// ============= STATE =============
const currentPage = ref('markets') // 'markets', 'architecture', 'reports', 'alerts'
const symbols = ref(SYMBOLS)
const selectedSym = ref('AAPL')
const priceData = ref({})
const tf = ref('1W')
const currentTime = ref('')
const latency = ref(4)
const trades = ref([])
const portfolioValue = ref(847234.16)
const portfolioChange = ref(12847.33)
const portfolioChangePercent = ref(1.54)
const marketsPageRef = ref(null)

// Portfolio data for reports
const portfolioData = ref([
  { symbol: 'AAPL', name: 'Apple Inc.', shares: 500, avgCost: 175.23, currentPrice: 187.42, value: 93710, pnl: 6095, return: 6.95 },
  { symbol: 'MSFT', name: 'Microsoft Corp.', shares: 200, avgCost: 380.45, currentPrice: 412.87, value: 82574, pnl: 6484, return: 8.52 },
  { symbol: 'GOOGL', name: 'Alphabet Inc.', shares: 400, avgCost: 168.90, currentPrice: 174.33, value: 69732, pnl: 2172, return: 3.21 },
  { symbol: 'TSLA', name: 'Tesla Inc.', shares: 300, avgCost: 235.67, currentPrice: 248.91, value: 74673, pnl: 3972, return: 5.62 },
  { symbol: 'NVDA', name: 'NVIDIA Corp.', shares: 100, avgCost: 820.34, currentPrice: 875.44, value: 87544, pnl: 5510, return: 6.72 }
])

const allocations = ref([
  { category: 'TECH', percentage: 38 },
  { category: 'GROWTH', percentage: 22 },
  { category: 'VALUE', percentage: 15 },
  { category: 'COMM', percentage: 11 },
  { category: 'ETF', percentage: 8 },
  { category: 'CRYPTO', percentage: 6 }
])

const allocColors = ['#00d4ff', '#00ff88', '#ff3d5a', '#ffb800', '#7c5cfc', '#ff6b6b']

// Tooltip state
const tooltip = reactive({
  date: '',
  price: 0,
  ma: 0,
  volume: '0'
})

const tooltipStyle = ref({
  left: '0px',
  top: '0px',
  opacity: 0
})

// Stats
const stats = ref({
  open: 184.58,
  high: 189.12,
  low: 183.77,
  ma: 185.93
})

// ============= COMPUTED =============
const selectedSymbol = computed(() => {
  return symbols.value.find(s => s.sym === selectedSym.value) || symbols.value[0]
})

const tickerSymbols = computed(() => {
  return [...symbols.value, ...symbols.value]
})

const statsRow = computed(() => {
  const s = selectedSymbol.value
  const data = priceData.value[selectedSym.value] || []
  const last = data[data.length - 1] || { close: s.price }
  
  return [
    { label: 'OPEN', value: '$' + (data[data.length - 2]?.close || s.price).toFixed(2) },
    { label: '52W HIGH', value: '$' + (s.price * 1.34).toFixed(2) },
    { label: '52W LOW', value: '$' + (s.price * 0.68).toFixed(2) },
    { label: 'AVG VOL', value: (s.vol * 0.92).toFixed(1) + 'M' },
    { label: 'MKT CAP', value: s.price > 500 ? '$' + (s.price * 8.1 / 1000).toFixed(1) + 'T' : '$' + (s.price * 15.3 / 1000).toFixed(1) + 'T' },
    { label: 'VWAP', value: '$' + (last.close * 0.997).toFixed(2) },
  ]
})

const orderBook = computed(() => {
  const base = selectedSymbol.value.price
  const asks = Array.from({ length: 8 }, (_, i) => ({
    price: base + (i + 1) * 0.01 * base / 100,
    size: (Math.random() * 500 + 50).toFixed(0),
    total: 0
  }))
  const bids = Array.from({ length: 8 }, (_, i) => ({
    price: base - (i + 1) * 0.01 * base / 100,
    size: (Math.random() * 500 + 50).toFixed(0),
    total: 0
  }))
  
  asks.forEach((a, i) => a.total = asks.slice(0, i + 1).reduce((s, r) => s + +r.size, 0))
  bids.forEach((b, i) => b.total = bids.slice(0, i + 1).reduce((s, r) => s + +r.size, 0))
  
  const maxTotal = Math.max(...asks.map(a => a.total), ...bids.map(b => b.total))
  const spread = (asks[0].price - bids[0].price).toFixed(2)
  const spreadPct = ((spread / base) * 100).toFixed(3)
  
  return { asks: asks.reverse(), bids, maxTotal, spread: `$${spread} (${spreadPct}%)` }
})

// ============= METHODS =============
function navigateTo(page) {
  currentPage.value = page
}

function genHistory(basePrice, days) {
  const data = []
  let p = basePrice * (0.85 + Math.random() * 0.1)
  const now = new Date()
  for (let i = days; i >= 0; i--) {
    const d = new Date(now)
    d.setDate(d.getDate() - i)
    const vol = Math.round((40 + Math.random() * 80) * 1e6)
    const o = p
    const h = p * (1 + Math.random() * 0.025)
    const l = p * (1 - Math.random() * 0.025)
    const c = l + Math.random() * (h - l)
    p = c * (1 + (Math.random() - 0.48) * 0.02)
    data.push({ date: d, open: o, high: h, low: l, close: c, volume: vol })
  }
  return data
}

function rollingAvg(data, window = 7) {
  return data.map((d, i) => {
    if (i < window - 1) return { ...d, ma: null }
    const slice = data.slice(i - window + 1, i + 1)
    const avg = slice.reduce((s, v) => s + v.close, 0) / window
    return { ...d, ma: avg }
  })
}

function initializePriceData() {
  symbols.value.forEach(s => {
    priceData.value[s.sym] = rollingAvg(genHistory(s.price, 90))
  })
}

function formatPrice(price) {
  if (!price && price !== 0) return '$0.00'
  return price < 1000 ? '$' + price.toFixed(2) : '$' + price.toFixed(0)
}

function formatCurrency(value) {
  return '$' + value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function getSparklinePoints(sym) {
  const data = priceData.value[sym]
  if (!data) return ''
  const pts = data.slice(-7).map(p => p.close)
  const mn = Math.min(...pts)
  const mx = Math.max(...pts)
  return pts.map((v, i) => `${(i / (pts.length - 1)) * 60},${10 - ((v - mn) / (mx - mn + 0.01)) * 10}`).join(' ')
}

function selectSym(sym) {
  selectedSym.value = sym
  if (currentPage.value === 'markets' && marketsPageRef.value) {
    marketsPageRef.value.updateCharts()
  }
}

function setTF(newTf) {
  tf.value = newTf
  if (currentPage.value === 'markets' && marketsPageRef.value) {
    marketsPageRef.value.updateCharts()
  }
}

function handleChartMounted() {
  // Chart is now managed in MarketsPage
}

function addTrade() {
  const s = selectedSymbol.value
  const isBuy = Math.random() > 0.45
  const price = s.price * (1 + (Math.random() - 0.5) * 0.002)
  const size = (Math.random() * 200 + 10).toFixed(2)
  const now = new Date().toLocaleTimeString('en-US', { hour12: false })

  trades.value.unshift({
    id: Date.now() + Math.random(),
    time: now,
    price,
    size,
    type: isBuy ? 'buy' : 'sell'
  })
  
  if (trades.value.length > 50) trades.value.pop()
}

function simulateTick() {
  symbols.value.forEach(s => {
    const drift = (Math.random() - 0.488) * s.price * 0.0008
    s.price = Math.max(s.price * 0.95, s.price + drift)
    s.change += drift
    s.pct = (s.change / (s.price - s.change)) * 100

    const last = priceData.value[s.sym][priceData.value[s.sym].length - 1]
    const newClose = last.close * (1 + (Math.random() - 0.488) * 0.002)
    priceData.value[s.sym].push({
      date: new Date(),
      open: last.close,
      high: Math.max(last.close, newClose),
      low: Math.min(last.close, newClose),
      close: newClose,
      volume: Math.round((40 + Math.random() * 80) * 1e6),
      ma: null
    })

    if (priceData.value[s.sym].length > 400) priceData.value[s.sym].shift()
    priceData.value[s.sym] = rollingAvg(priceData.value[s.sym])
  })

  const base = 847234.16
  const noise = (Math.random() - 0.47) * 200
  portfolioValue.value = base + noise * 5
  portfolioChange.value = portfolioValue.value - base
  portfolioChangePercent.value = (portfolioChange.value / base) * 100

  latency.value = Math.round(2 + Math.random() * 8)
}

// ============= LIFECYCLE =============
onMounted(() => {
  initializePriceData()
  
  // Clock
  const updateClock = () => {
    currentTime.value = new Date().toLocaleTimeString('en-US', { hour12: false })
  }
  updateClock()
  setInterval(updateClock, 1000)
  
  // Seed initial trades
  for (let i = 0; i < 20; i++) addTrade()
  
  // Intervals
  setInterval(addTrade, 800)
  setInterval(simulateTick, 1500)
})

// Expose methods to parent if needed
defineExpose({
  formatPrice,
  formatCurrency,
  getSparklinePoints
})
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=DM+Sans:wght@300;400;500;600&family=Bebas+Neue&display=swap');

:root {
  --bg-base: #080b0f;
  --bg-panel: #0d1117;
  --bg-card: #111820;
  --bg-hover: #161e28;
  --border: #1e2d3d;
  --border-bright: #243447;
  --text-primary: #e8f4f8;
  --text-secondary: #7a9bb5;
  --text-muted: #3d5a6e;
  --accent-cyan: #00d4ff;
  --accent-green: #00ff88;
  --accent-red: #ff3d5a;
  --accent-amber: #ffb800;
  --accent-purple: #7c5cfc;
  --glow-cyan: 0 0 20px rgba(0,212,255,0.15);
  --glow-green: 0 0 20px rgba(0,255,136,0.15);
  --font-mono: 'Space Mono', monospace;
  --font-ui: 'DM Sans', sans-serif;
  --font-display: 'Bebas Neue', sans-serif;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  background: var(--bg-base);
  color: var(--text-primary);
  font-family: var(--font-ui);
  min-height: 100vh;
  overflow-x: hidden;
}

body::before {
  content: '';
  position: fixed;
  inset: 0;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 2px,
    rgba(0,0,0,0.03) 2px,
    rgba(0,0,0,0.03) 4px
  );
  pointer-events: none;
  z-index: 1000;
}

#app {
  min-height: 100vh;
}

/* HEADER */
header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  height: 52px;
  background: var(--bg-panel);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 100;
}

.logo {
  font-family: var(--font-display);
  font-size: 26px;
  letter-spacing: 3px;
  color: var(--accent-cyan);
  text-shadow: 0 0 30px rgba(0,212,255,0.4);
  cursor: pointer;
}

.logo span { color: var(--text-secondary); font-size: 12px; font-family: var(--font-mono); letter-spacing: 1px; display: block; margin-top: -6px; }

.header-status {
  display: flex;
  align-items: center;
  gap: 24px;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-secondary);
}

.status-dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  background: var(--accent-green);
  box-shadow: 0 0 8px var(--accent-green);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.market-time {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--accent-cyan);
  letter-spacing: 1px;
}

.header-nav {
  display: flex;
  gap: 2px;
}

.nav-btn {
  padding: 6px 14px;
  background: none;
  border: 1px solid transparent;
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 11px;
  cursor: pointer;
  border-radius: 3px;
  letter-spacing: 1px;
  transition: all 0.15s;
}

.nav-btn.active, .nav-btn:hover {
  background: rgba(0,212,255,0.08);
  border-color: rgba(0,212,255,0.3);
  color: var(--accent-cyan);
}

/* TICKER TAPE */
.ticker-tape {
  background: var(--bg-panel);
  border-bottom: 1px solid var(--border);
  height: 32px;
  overflow: hidden;
  position: relative;
}

.ticker-inner {
  display: flex;
  animation: scroll-left 40s linear infinite;
  white-space: nowrap;
  height: 100%;
  align-items: center;
}

.ticker-inner:hover {
  animation-play-state: paused;
}

@keyframes scroll-left {
  0% { transform: translateX(0); }
  100% { transform: translateX(-50%); }
}

.ticker-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 0 24px;
  font-family: var(--font-mono);
  font-size: 11px;
  border-right: 1px solid var(--border);
  height: 100%;
  cursor: pointer;
  transition: background 0.2s;
}

.ticker-item:hover {
  background: var(--bg-hover);
}

.ticker-symbol { color: var(--text-primary); font-weight: 700; }
.ticker-price { color: var(--accent-cyan); }
.ticker-change.up { color: var(--accent-green); }
.ticker-change.down { color: var(--accent-red); }

/* MAIN CONTENT */
.main-content {
  min-height: calc(100vh - 84px);
  background: var(--bg-base);
}

/* SCROLLBAR */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: var(--border-bright); }
</style>