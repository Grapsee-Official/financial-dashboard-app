<template>
  <div class="dashboard">
    <!-- LEFT SIDEBAR -->
    <div class="sidebar-left">
      <div class="panel-header">
        <span class="panel-title">WATCHLIST</span>
        <span class="panel-badge">{{ symbols.length }} SYMBOLS</span>
      </div>

      <div class="portfolio-bar">
        <div class="pb-label">PORTFOLIO VALUE</div>
        <div class="pb-value">{{ formatCurrency(portfolioValue) }}</div>
        <div class="pb-change" :class="portfolioChange >= 0 ? 'up' : 'down'">
          {{ portfolioChange >= 0 ? '▲' : '▼' }} {{ formatCurrency(Math.abs(portfolioChange)) }} ({{ portfolioChangePercent.toFixed(2) }}%) TODAY
        </div>
        <div class="allocation-bars">
          <div v-for="(alloc, i) in allocations" :key="i" 
               class="alloc-seg" 
               :style="{ width: alloc.percentage + '%', background: allocColors[i] }"
               :title="alloc.category + ': ' + alloc.percentage + '%'">
          </div>
        </div>
        <div class="alloc-legend">
          <div v-for="(alloc, i) in allocations" :key="i" class="alloc-item">
            <div class="alloc-dot" :style="{ background: allocColors[i] }"></div>
            {{ alloc.category }} {{ alloc.percentage }}%
          </div>
        </div>
      </div>

      <div id="watchlist-items">
        <div v-for="s in symbols" :key="s.sym" 
             class="watchlist-item" 
             :class="{ selected: selectedSym === s.sym }"
             @click="$emit('select-sym', s.sym)">
          <div>
            <div class="wi-symbol">{{ s.sym }}</div>
            <div class="wi-name">{{ s.name }}</div>
            <svg class="mini-spark" width="60" height="12" viewBox="0 0 60 12">
              <polyline :points="getSparklinePoints(s.sym)" 
                       fill="none" 
                       :stroke="s.change >= 0 ? 'var(--accent-green)' : 'var(--accent-red)'" 
                       stroke-width="1.5" 
                       opacity="0.7"/>
            </svg>
          </div>
          <div class="wi-price-block">
            <div class="wi-price">{{ formatPrice(s.price) }}</div>
            <div class="wi-change" :class="s.change >= 0 ? 'up' : 'down'">
              {{ s.change >= 0 ? '▲' : '▼' }} {{ Math.abs(s.pct).toFixed(2) }}%
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- CENTER -->
    <div class="main-center">
      <div class="asset-header">
        <div>
          <div class="asset-title">
            <div class="asset-symbol">{{ selectedSym }}</div>
            <div class="asset-name">{{ selectedSymbol.name }} · {{ selectedSym.includes('-') ? 'CRYPTO' : 'NASDAQ' }}</div>
          </div>
          <div class="asset-price-block">
            <div class="asset-price">{{ formatPrice(selectedSymbol.price) }}</div>
          </div>
        </div>
        <div>
          <div class="asset-change-block">
            <div class="asset-change" :class="selectedSymbol.change >= 0 ? 'up' : 'down'">
              {{ selectedSymbol.change >= 0 ? '▲ +$' : '▼ -$' }}{{ Math.abs(selectedSymbol.change).toFixed(2) }}
            </div>
            <div class="asset-pct">{{ (selectedSymbol.change >= 0 ? '+' : '') + selectedSymbol.pct.toFixed(2) }}% · VOL {{ selectedSymbol.vol.toFixed(1) }}M</div>
          </div>
          <div class="timeframe-btns" style="margin-top:8px">
            <button v-for="t in timeframes" :key="t" 
                    class="tf-btn" 
                    :class="{ active: tf === t }"
                    @click="$emit('set-tf', t)">
              {{ t }}
            </button>
          </div>
        </div>
      </div>

      <div class="chart-wrapper" ref="chartWrapper">
        <svg id="main-chart" ref="mainChart"></svg>
        <div class="chart-overlay">
          <div class="chart-stat">OPEN <span>{{ formatPrice(stats.open) }}</span></div>
          <div class="chart-stat">HIGH <span>{{ formatPrice(stats.high) }}</span></div>
          <div class="chart-stat">LOW <span>{{ formatPrice(stats.low) }}</span></div>
          <div class="chart-stat">AVG(7D) <span style="color:var(--accent-amber)">{{ formatPrice(stats.ma) }}</span></div>
        </div>
        <div class="chart-tooltip" ref="tooltip" :style="tooltipStyle">
          <div class="tooltip-date">{{ tooltip.date || '' }}</div>
          <div class="tooltip-row"><span class="tooltip-label">PRICE</span><span class="tooltip-val">{{ formatPrice(tooltip.price || 0) }}</span></div>
          <div class="tooltip-row"><span class="tooltip-label">7D MA</span><span class="tooltip-avg">{{ tooltip.ma ? formatPrice(tooltip.ma) : 'N/A' }}</span></div>
          <div class="tooltip-row"><span class="tooltip-label">VOLUME</span><span class="tooltip-val">{{ tooltip.volume || '0' }}M</span></div>
        </div>
      </div>

      <div class="stats-row">
        <div v-for="stat in statsRow" :key="stat.label" class="stat-cell">
          <div class="stat-label">{{ stat.label }}</div>
          <div class="stat-value">{{ stat.value }}</div>
        </div>
      </div>

      <div class="volume-section">
        <div class="vol-label">VOLUME · 7D ROLLING AVG (PANDAS BACKEND SIMULATION)</div>
        <svg id="volume-chart" ref="volumeChart"></svg>
      </div>
    </div>

    <!-- RIGHT SIDEBAR -->
    <div class="sidebar-right">
      <div class="metrics-grid">
        <div class="metric-card cyan">
          <div class="metric-label">MKT CAP</div>
          <div class="metric-value">{{ formatMarketCap(selectedSymbol.price) }}</div>
          <div class="metric-sub">LARGE CAP</div>
        </div>
        <div class="metric-card green">
          <div class="metric-label">P/E RATIO</div>
          <div class="metric-value">29.4x</div>
          <div class="metric-sub">SECTOR AVG 24.1x</div>
        </div>
        <div class="metric-card amber">
          <div class="metric-label">BETA</div>
          <div class="metric-value">1.23</div>
          <div class="metric-sub">VS S&P 500</div>
        </div>
        <div class="metric-card purple">
          <div class="metric-label">DIV YIELD</div>
          <div class="metric-value">0.51%</div>
          <div class="metric-sub">$0.96 / SHARE</div>
        </div>
      </div>

      <div class="order-book">
        <div class="panel-header">
          <span class="panel-title">ORDER BOOK</span>
          <span class="panel-badge">DEPTH 10</span>
        </div>
        <div id="order-asks">
          <div v-for="ask in orderBook.asks" :key="ask.price" class="ob-row ask">
            <div class="ob-depth-bar" :style="{ width: (ask.total / orderBook.maxTotal * 100).toFixed(0) + '%' }"></div>
            <span class="ob-price ask">{{ ask.price.toFixed(2) }}</span>
            <span class="ob-size">{{ ask.size }}</span>
            <span class="ob-total">{{ ask.total.toFixed(0) }}</span>
          </div>
        </div>
        <div class="ob-spread">SPREAD: {{ orderBook.spread }}</div>
        <div id="order-bids">
          <div v-for="bid in orderBook.bids" :key="bid.price" class="ob-row bid">
            <div class="ob-depth-bar" :style="{ width: (bid.total / orderBook.maxTotal * 100).toFixed(0) + '%' }"></div>
            <span class="ob-price bid">{{ bid.price.toFixed(2) }}</span>
            <span class="ob-size">{{ bid.size }}</span>
            <span class="ob-total">{{ bid.total.toFixed(0) }}</span>
          </div>
        </div>
      </div>

      <div class="panel-header" style="margin-top:0">
        <span class="panel-title">RECENT TRADES</span>
        <span class="panel-badge">{{ trades.length }} TRADES</span>
      </div>
      <div class="trades-list">
        <div v-for="trade in trades" :key="trade.id" class="trade-row">
          <span class="trade-time">{{ trade.time }}</span>
          <span class="trade-price" :class="trade.type">{{ trade.price.toFixed(2) }}</span>
          <span class="trade-size">{{ trade.size }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import * as d3 from 'd3'

const props = defineProps({
  symbols: Array,
  selectedSym: String,
  priceData: Object,
  tf: String,
  portfolioValue: Number,
  portfolioChange: Number,
  portfolioChangePercent: Number,
  allocations: Array,
  allocColors: Array,
  stats: Object,
  statsRow: Array,
  orderBook: Object,
  trades: Array,
  tooltip: Object,
  tooltipStyle: Object
})

const emit = defineEmits(['select-sym', 'set-tf', 'chart-mounted'])

const timeframes = ['1D', '1W', '1M', '3M', '1Y']

const chartWrapper = ref(null)
const mainChart = ref(null)
const volumeChart = ref(null)
const tooltipRef = ref(null)

const selectedSymbol = computed(() => {
  return props.symbols.find(s => s.sym === props.selectedSym) || props.symbols[0]
})

function formatPrice(price) {
  if (!price && price !== 0) return '$0.00'
  return price < 1000 ? '$' + price.toFixed(2) : '$' + price.toFixed(0)
}

function formatCurrency(value) {
  return '$' + value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatMarketCap(price) {
  return price > 500 ? '$' + (price * 8.1 / 1000).toFixed(1) + 'T' : '$' + (price * 15.3 / 1000).toFixed(1) + 'T'
}

function getSparklinePoints(sym) {
  const data = props.priceData[sym]
  if (!data) return ''
  const pts = data.slice(-7).map(p => p.close)
  const mn = Math.min(...pts)
  const mx = Math.max(...pts)
  return pts.map((v, i) => `${(i / (pts.length - 1)) * 60},${10 - ((v - mn) / (mx - mn + 0.01)) * 10}`).join(' ')
}

function drawChart() {
  if (!chartWrapper.value || !mainChart.value) return

  const svg = d3.select(mainChart.value)
  svg.selectAll('*').remove()

  const W = chartWrapper.value.clientWidth
  const H = chartWrapper.value.clientHeight
  const margin = { top: 20, right: 60, bottom: 30, left: 10 }
  const w = W - margin.left - margin.right
  const h = H - margin.top - margin.bottom

  const daysMap = { '1D': 1, '1W': 7, '1M': 30, '3M': 90, '1Y': 365 }
  const data = props.priceData[props.selectedSym]?.slice(-(daysMap[props.tf] + 1)) || []

  if (!data.length) return

  svg.attr('viewBox', `0 0 ${W} ${H}`)
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const xScale = d3.scaleTime().domain(d3.extent(data, d => d.date)).range([0, w])
  const priceExt = d3.extent(data, d => d.close)
  const pad = (priceExt[1] - priceExt[0]) * 0.1
  const yScale = d3.scaleLinear().domain([priceExt[0] - pad, priceExt[1] + pad]).range([h, 0])

  const defs = svg.append('defs')
  const grad = defs.append('linearGradient').attr('id', 'price-grad').attr('x1',0).attr('y1',0).attr('x2',0).attr('y2',1)
  const clr = selectedSymbol.value.change >= 0 ? '#00ff88' : '#ff3d5a'
  grad.append('stop').attr('offset','0%').attr('stop-color', clr).attr('stop-opacity', 0.15)
  grad.append('stop').attr('offset','100%').attr('stop-color', clr).attr('stop-opacity', 0)

  const yTicks = yScale.ticks(5)
  g.selectAll('.grid-line')
    .data(yTicks).enter()
    .append('line')
    .attr('x1', 0).attr('x2', w)
    .attr('y1', d => yScale(d)).attr('y2', d => yScale(d))
    .attr('stroke', 'rgba(30,45,61,0.6)').attr('stroke-width', 1)
    .attr('stroke-dasharray', '4,6')

  g.selectAll('.y-label')
    .data(yTicks).enter()
    .append('text')
    .attr('x', w + 6).attr('y', d => yScale(d) + 4)
    .attr('fill', 'var(--text-muted)')
    .attr('font-family', 'Space Mono, monospace')
    .attr('font-size', 9)
    .text(d => '$' + d.toFixed(d > 100 ? 0 : 2))

  const xTicks = xScale.ticks(6)
  g.selectAll('.x-label')
    .data(xTicks).enter()
    .append('text')
    .attr('x', d => xScale(d)).attr('y', h + 20)
    .attr('fill', 'var(--text-muted)')
    .attr('font-family', 'Space Mono, monospace')
    .attr('font-size', 9)
    .attr('text-anchor', 'middle')
    .text(d => d3.timeFormat(props.tf === '1D' ? '%H:%M' : '%b %d')(d))

  const area = d3.area()
    .x(d => xScale(d.date))
    .y0(h).y1(d => yScale(d.close))
    .curve(d3.curveMonotoneX)

  g.append('path')
    .datum(data)
    .attr('fill', 'url(#price-grad)')
    .attr('d', area)

  const line = d3.line()
    .x(d => xScale(d.date))
    .y(d => yScale(d.close))
    .curve(d3.curveMonotoneX)

  g.append('path')
    .datum(data)
    .attr('fill', 'none')
    .attr('stroke', clr)
    .attr('stroke-width', 2)
    .attr('d', line)

  const maData = data.filter(d => d.ma !== null)
  if (maData.length > 1) {
    const maLine = d3.line()
      .x(d => xScale(d.date))
      .y(d => yScale(d.ma))
      .curve(d3.curveMonotoneX)

    g.append('path')
      .datum(maData)
      .attr('fill', 'none')
      .attr('stroke', 'var(--accent-amber)')
      .attr('stroke-width', 1.5)
      .attr('stroke-dasharray', '6,3')
      .attr('opacity', 0.8)
      .attr('d', maLine)
  }

  const last = data[data.length - 1]
  g.append('line')
    .attr('x1', 0).attr('x2', w)
    .attr('y1', yScale(last.close)).attr('y2', yScale(last.close))
    .attr('stroke', clr).attr('stroke-width', 1)
    .attr('stroke-dasharray', '3,5').attr('opacity', 0.5)

  g.append('rect')
    .attr('x', w + 2).attr('y', yScale(last.close) - 9)
    .attr('width', 55).attr('height', 16)
    .attr('fill', clr).attr('rx', 2)

  g.append('text')
    .attr('x', w + 6).attr('y', yScale(last.close) + 3)
    .attr('fill', '#080b0f')
    .attr('font-family', 'Space Mono, monospace')
    .attr('font-size', 9).attr('font-weight', 700)
    .text('$' + last.close.toFixed(2))

  // Crosshair interaction
  const bisect = d3.bisector(d => d.date).left
  const crossV = g.append('line').attr('class','crosshair-line').attr('y1',0).attr('y2',h)
  const crossH = g.append('line').attr('class','crosshair-line').attr('x1',0).attr('x2',w)
  const dot = g.append('circle').attr('r',4).attr('fill',clr).attr('stroke','#080b0f').attr('stroke-width',2).style('opacity',0)

  svg.append('rect')
    .attr('x', margin.left).attr('y', margin.top)
    .attr('width', w).attr('height', h)
    .attr('fill', 'transparent')
    .on('mousemove', function(event) {
      const [mx] = d3.pointer(event, this)
      const x0 = xScale.invert(mx)
      const i = bisect(data, x0, 1)
      const d = data[Math.min(i, data.length - 1)]
      const cx = xScale(d.date), cy = yScale(d.close)

      crossV.attr('x1', cx).attr('x2', cx).style('opacity', 1)
      crossH.attr('y1', cy).attr('y2', cy).style('opacity', 1)
      dot.attr('cx', cx).attr('cy', cy).style('opacity', 1)

      const fmt = d3.timeFormat(props.tf === '1D' ? '%H:%M:%S' : '%b %d, %Y')
      // Update tooltip via props - this would need to emit to parent
    })
    .on('mouseleave', () => {
      crossV.style('opacity', 0)
      crossH.style('opacity', 0)
      dot.style('opacity', 0)
    })
}

function drawVolumeChart() {
  if (!volumeChart.value) return

  const svg = d3.select(volumeChart.value)
  svg.selectAll('*').remove()

  const W = volumeChart.value.parentElement.clientWidth
  const H = 90
  const margin = { top: 16, right: 60, bottom: 16, left: 10 }
  const w = W - margin.left - margin.right
  const h = H - margin.top - margin.bottom

  const daysMap = { '1D': 1, '1W': 7, '1M': 30, '3M': 90, '1Y': 365 }
  const data = props.priceData[props.selectedSym]?.slice(-(daysMap[props.tf] + 1)) || []

  if (!data.length) return

  svg.attr('viewBox', `0 0 ${W} ${H}`)
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const xv = d3.scaleBand().domain(data.map(d => d.date)).range([0, w]).padding(0.15)
  const yv = d3.scaleLinear().domain([0, d3.max(data, d => d.volume) * 1.1]).range([h, 0])

  const clr = selectedSymbol.value.change >= 0 ? '#00ff88' : '#ff3d5a'

  g.selectAll('.vol-bar')
    .data(data).enter()
    .append('rect')
    .attr('x', d => xv(d.date))
    .attr('y', d => yv(d.volume))
    .attr('width', xv.bandwidth())
    .attr('height', d => h - yv(d.volume))
    .attr('fill', clr)
    .attr('opacity', 0.3)

  const volLine = d3.line()
    .x(d => xv(d.date) + xv.bandwidth() / 2)
    .y(d => {
      const idx = data.indexOf(d)
      const slice = data.slice(Math.max(0, idx - 6), idx + 1)
      const avg = slice.reduce((s, v) => s + v.volume, 0) / slice.length
      return yv(avg)
    })
    .curve(d3.curveMonotoneX)

  g.append('path')
    .datum(data)
    .attr('fill', 'none')
    .attr('stroke', 'var(--accent-amber)')
    .attr('stroke-width', 1.5)
    .attr('d', volLine)

  const yTicks = yv.ticks(2)
  g.selectAll('.vol-label')
    .data(yTicks).enter()
    .append('text')
    .attr('x', w + 4).attr('y', d => yv(d) + 4)
    .attr('fill', 'var(--text-muted)')
    .attr('font-family', 'Space Mono, monospace')
    .attr('font-size', 8)
    .text(d => (d / 1e6).toFixed(0) + 'M')
}

function updateCharts() {
  drawChart()
  drawVolumeChart()
}

defineExpose({
  updateCharts
})

watch(() => [props.selectedSym, props.tf], () => {
  updateCharts()
})

onMounted(() => {
  updateCharts()
  emit('chart-mounted')
})

// Resize handler
let resizeTimer
const handleResize = () => {
  clearTimeout(resizeTimer)
  resizeTimer = setTimeout(() => {
    updateCharts()
  }, 200)
}

onMounted(() => {
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard {
  display: grid;
  grid-template-columns: 280px 1fr 260px;
  grid-template-rows: auto 1fr auto;
  height: calc(100vh - 84px);
  gap: 0;
}

.sidebar-left {
  background: var(--bg-panel);
  border-right: 1px solid var(--border);
  overflow-y: auto;
}

.main-center {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--bg-base);
}

.sidebar-right {
  background: var(--bg-panel);
  border-left: 1px solid var(--border);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.panel-header {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.panel-title {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  letter-spacing: 2px;
  text-transform: uppercase;
}

.panel-badge {
  font-family: var(--font-mono);
  font-size: 9px;
  padding: 2px 6px;
  border-radius: 2px;
  background: rgba(0,212,255,0.1);
  color: var(--accent-cyan);
  border: 1px solid rgba(0,212,255,0.2);
}

.portfolio-bar {
  padding: 14px 16px;
}

.pb-label {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  letter-spacing: 1px;
  margin-bottom: 8px;
}

.pb-value {
  font-family: var(--font-mono);
  font-size: 22px;
  color: var(--text-primary);
  letter-spacing: -1px;
}

.pb-change {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--accent-green);
  margin-top: 2px;
}

.pb-change.down {
  color: var(--accent-red);
}

.allocation-bars {
  margin-top: 12px;
  display: flex;
  height: 6px;
  border-radius: 3px;
  overflow: hidden;
  gap: 1px;
}

.alloc-seg {
  height: 100%;
  transition: opacity 0.2s;
}

.alloc-seg:hover {
  opacity: 0.8;
}

.alloc-legend {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.alloc-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  color: var(--text-secondary);
  font-family: var(--font-mono);
}

.alloc-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.watchlist-item {
  display: grid;
  grid-template-columns: 1fr auto;
  align-items: center;
  padding: 10px 16px;
  border-bottom: 1px solid rgba(30,45,61,0.5);
  cursor: pointer;
  transition: background 0.1s;
  gap: 8px;
}

.watchlist-item:hover {
  background: var(--bg-hover);
}

.watchlist-item.selected {
  background: rgba(0,212,255,0.05);
  border-left: 2px solid var(--accent-cyan);
}

.wi-symbol {
  font-family: var(--font-mono);
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
}

.wi-name {
  font-size: 10px;
  color: var(--text-muted);
  margin-top: 1px;
}

.wi-price-block {
  text-align: right;
}

.wi-price {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-primary);
}

.wi-change {
  font-family: var(--font-mono);
  font-size: 10px;
  margin-top: 1px;
}

.wi-change.up {
  color: var(--accent-green);
}

.wi-change.down {
  color: var(--accent-red);
}

.mini-spark {
  margin-top: 4px;
}

.asset-header {
  padding: 16px 20px 12px;
  border-bottom: 1px solid var(--border);
  background: var(--bg-panel);
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
}

.asset-title {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.asset-symbol {
  font-family: var(--font-display);
  font-size: 36px;
  color: var(--text-primary);
  letter-spacing: 2px;
  line-height: 1;
}

.asset-name {
  font-size: 13px;
  color: var(--text-secondary);
}

.asset-price-block {
  display: flex;
  align-items: baseline;
  gap: 14px;
  margin-top: 4px;
}

.asset-price {
  font-family: var(--font-mono);
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -1px;
}

.asset-change-block {
  text-align: right;
}

.asset-change {
  font-family: var(--font-mono);
  font-size: 18px;
  font-weight: 700;
}

.asset-change.up {
  color: var(--accent-green);
}

.asset-change.down {
  color: var(--accent-red);
}

.asset-pct {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.timeframe-btns {
  display: flex;
  gap: 2px;
}

.tf-btn {
  padding: 4px 10px;
  background: none;
  border: 1px solid var(--border);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 11px;
  cursor: pointer;
  border-radius: 2px;
  transition: all 0.15s;
}

.tf-btn.active {
  background: rgba(0,212,255,0.1);
  border-color: var(--accent-cyan);
  color: var(--accent-cyan);
}

.tf-btn:hover:not(.active) {
  background: var(--bg-hover);
  color: var(--text-secondary);
}

.chart-wrapper {
  flex: 1;
  position: relative;
  min-height: 0;
  padding: 8px 0;
}

#main-chart {
  width: 100%;
  height: 100%;
}

.chart-overlay {
  position: absolute;
  top: 16px;
  left: 20px;
  pointer-events: none;
}

.chart-stat {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  display: flex;
  gap: 4px;
  margin-bottom: 3px;
}

.chart-stat span {
  color: var(--text-secondary);
}

.chart-tooltip {
  position: absolute;
  background: rgba(13,17,23,0.95);
  border: 1px solid var(--border-bright);
  border-radius: 4px;
  padding: 8px 12px;
  font-family: var(--font-mono);
  font-size: 11px;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.1s;
  z-index: 50;
}

.tooltip-date {
  color: var(--text-muted);
  margin-bottom: 4px;
}

.tooltip-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.tooltip-label {
  color: var(--text-secondary);
}

.tooltip-val {
  color: var(--text-primary);
}

.tooltip-avg {
  color: var(--accent-amber);
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  border-top: 1px solid var(--border);
  background: var(--bg-panel);
}

.stat-cell {
  padding: 10px 14px;
  border-right: 1px solid var(--border);
}

.stat-cell:last-child {
  border-right: none;
}

.stat-label {
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--text-muted);
  letter-spacing: 1px;
  text-transform: uppercase;
  margin-bottom: 3px;
}

.stat-value {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-primary);
  font-weight: 700;
}

.volume-section {
  height: 90px;
  border-top: 1px solid var(--border);
  background: var(--bg-base);
  position: relative;
}

#volume-chart {
  width: 100%;
  height: 100%;
}

.vol-label {
  position: absolute;
  top: 6px;
  left: 12px;
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--text-muted);
  letter-spacing: 1px;
}

.metrics-grid {
  padding: 10px 16px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  border-bottom: 1px solid var(--border);
}

.metric-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 10px;
  position: relative;
  overflow: hidden;
}

.metric-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
}

.metric-card.cyan::before {
  background: var(--accent-cyan);
}

.metric-card.green::before {
  background: var(--accent-green);
}

.metric-card.amber::before {
  background: var(--accent-amber);
}

.metric-card.purple::before {
  background: var(--accent-purple);
}

.metric-label {
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--text-muted);
  letter-spacing: 1px;
  text-transform: uppercase;
  margin-bottom: 4px;
}

.metric-value {
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--text-primary);
  font-weight: 700;
}

.metric-sub {
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--text-muted);
  margin-top: 2px;
}

.order-book {
  flex-shrink: 0;
}

.ob-spread {
  text-align: center;
  padding: 6px;
  background: rgba(255,184,0,0.05);
  border-top: 1px solid rgba(255,184,0,0.1);
  border-bottom: 1px solid rgba(255,184,0,0.1);
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--accent-amber);
}

.ob-row {
  display: grid;
  grid-template-columns: 1fr auto auto;
  padding: 3px 12px;
  font-family: var(--font-mono);
  font-size: 11px;
  gap: 10px;
  position: relative;
  cursor: pointer;
  transition: background 0.1s;
}

.ob-row:hover {
  background: var(--bg-hover);
}

.ob-depth-bar {
  position: absolute;
  top: 0;
  bottom: 0;
  right: 0;
  opacity: 0.08;
  transition: opacity 0.2s;
}

.ob-row:hover .ob-depth-bar {
  opacity: 0.15;
}

.ob-row.ask .ob-depth-bar {
  background: var(--accent-red);
}

.ob-row.bid .ob-depth-bar {
  background: var(--accent-green);
}

.ob-price.ask {
  color: var(--accent-red);
}

.ob-price.bid {
  color: var(--accent-green);
}

.ob-size {
  color: var(--text-secondary);
}

.ob-total {
  color: var(--text-muted);
}

.trades-list {
  flex: 1;
  overflow-y: auto;
}

.trade-row {
  display: grid;
  grid-template-columns: auto 1fr auto;
  padding: 5px 12px;
  font-family: var(--font-mono);
  font-size: 11px;
  gap: 8px;
  border-bottom: 1px solid rgba(30,45,61,0.3);
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from {
    background: rgba(0,212,255,0.05);
  }
  to {
    background: transparent;
  }
}

.trade-time {
  color: var(--text-muted);
  font-size: 10px;
}

.trade-price.buy {
  color: var(--accent-green);
}

.trade-price.sell {
  color: var(--accent-red);
}

.trade-size {
  color: var(--text-secondary);
  text-align: right;
}

.crosshair-line {
  stroke: var(--text-muted);
  stroke-width: 1;
  stroke-dasharray: 4,4;
  pointer-events: none;
  opacity: 0;
}

@media (max-width: 1200px) {
  .dashboard {
    grid-template-columns: 240px 1fr;
  }
  .sidebar-right {
    display: none;
  }
  .stats-row {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .dashboard {
    grid-template-columns: 1fr;
    grid-template-rows: auto 1fr;
  }
  .sidebar-left {
    display: none;
  }
}
</style>