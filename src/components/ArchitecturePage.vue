<template>
  <div class="arch-page">
    <div class="arch-header">
      <h1 class="arch-main-title">SYSTEM ARCHITECTURE</h1>
      <p class="arch-subtitle">FastAPI · Pandas · Vue 3 · D3.js · TimescaleDB</p>
    </div>

    <div class="arch-grid">
      <!-- WebSocket Layer -->
      <div class="arch-card">
        <div class="arch-card-title">
          <span class="arch-icon">WS</span> 
          WEBSOCKET LAYER
          <span class="arch-badge">LIVE</span>
        </div>
        <div class="arch-body">
          FastAPI manages WebSocket connections via <strong>ConnectionManager</strong>.
          Each tick pushes a Pandas-processed payload to all connected clients over a persistent socket,
          avoiding HTTP polling overhead and keeping latency under 5ms.
        </div>
        <div class="arch-stats">
          <div class="arch-stat">
            <span class="arch-stat-label">Active Connections</span>
            <span class="arch-stat-value">{{ connectionCount }}</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Msg/sec</span>
            <span class="arch-stat-value">1,247</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Avg Latency</span>
            <span class="arch-stat-value">{{ latency }}ms</span>
          </div>
        </div>
        <div class="arch-code">
<span class="code-comment"># FastAPI WebSocket endpoint</span>
<span class="code-key">@app</span>.websocket(<span class="code-str">"/ws/{client_id}"</span>)
<span class="code-key">async def</span> <span class="code-fn">websocket_endpoint</span>(ws):
  <span class="code-key">await</span> manager.connect(ws)
  <span class="code-key">while True</span>:
    data = <span class="code-key">await</span> <span class="code-fn">fetch_tick</span>()
    payload = df.<span class="code-fn">rolling</span>(7).<span class="code-fn">mean</span>()
    <span class="code-key">await</span> ws.<span class="code-fn">send_json</span>(payload)
        </div>
      </div>

      <!-- Pandas Processing -->
      <div class="arch-card">
        <div class="arch-card-title">
          <span class="arch-icon">PD</span> 
          PANDAS PROCESSING
          <span class="arch-badge">NUMPY</span>
        </div>
        <div class="arch-body">
          Python's Pandas computes rolling averages, YTD performance, and VWAP <em>server-side</em> before
          transmission. This offloads heavy math from the browser and is the primary reason Python beats Node.js
          for FinTech: vectorized NumPy ops on 10M rows run ~40× faster than JS equivalents.
        </div>
        <div class="arch-stats">
          <div class="arch-stat">
            <span class="arch-stat-label">Rows/sec</span>
            <span class="arch-stat-value">10.2M</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Memory</span>
            <span class="arch-stat-value">256MB</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Speedup</span>
            <span class="arch-stat-value">40x</span>
          </div>
        </div>
        <div class="arch-code">
<span class="code-comment"># 7-day rolling average endpoint</span>
<span class="code-key">@router</span>.get(<span class="code-str">"/analytics/rolling"</span>)
<span class="code-key">async def</span> <span class="code-fn">rolling_avg</span>(symbol: str):
  df = <span class="code-key">await</span> <span class="code-fn">pg_query</span>(symbol)
  df[<span class="code-str">'ma7'</span>] = (df[<span class="code-str">'volume'</span>]
    .<span class="code-fn">rolling</span>(window=7).<span class="code-fn">mean</span>())
  <span class="code-key">return</span> df.<span class="code-fn">to_dict</span>(<span class="code-str">'records'</span>)
        </div>
      </div>

      <!-- Vue 3 + Pinia -->
      <div class="arch-card">
        <div class="arch-card-title">
          <span class="arch-icon">VU</span> 
          VUE 3 + PINIA
          <span class="arch-badge">REACTIVE</span>
        </div>
        <div class="arch-body">
          The Pinia store holds <strong>globalMarketState</strong> and patches
          only the changed ticker values on each socket tick — no full re-renders. D3 uses a keyed update pattern
          (<code>selection.join()</code>) to mutate only the DOM nodes that changed.
        </div>
        <div class="arch-stats">
          <div class="arch-stat">
            <span class="arch-stat-label">Components</span>
            <span class="arch-stat-value">24</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Store Size</span>
            <span class="arch-stat-value">2.4KB</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Render Time</span>
            <span class="arch-stat-value">8ms</span>
          </div>
        </div>
        <div class="arch-code">
<span class="code-comment">// Pinia store (Vue 3)</span>
<span class="code-key">export const</span> useMarketStore = <span class="code-fn">defineStore</span>(<span class="code-str">'market'</span>, {
  state: () => ({ tickers: {}, socket: <span class="code-key">null</span> }),
  actions: {
    <span class="code-fn">patchTick</span>(payload) {
      <span class="code-key">this</span>.tickers[payload.sym] = payload
    }
  }
})
        </div>
      </div>

      <!-- PostgreSQL + TimescaleDB -->
      <div class="arch-card">
        <div class="arch-card-title">
          <span class="arch-icon">DB</span> 
          POSTGRESQL + TIMESCALEDB
          <span class="arch-badge">HYPERTABLE</span>
        </div>
        <div class="arch-body">
          Historical OHLCV data is stored in TimescaleDB (PostgreSQL extension). Hypertable partitioning
          by time makes range queries 10–100× faster. PDF exports use <strong>ReportLab</strong>;
          CSV exports stream directly via Pandas <code>.to_csv()</code> with StreamingResponse.
        </div>
        <div class="arch-stats">
          <div class="arch-stat">
            <span class="arch-stat-label">Rows Stored</span>
            <span class="arch-stat-value">47.2M</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Query Time</span>
            <span class="arch-stat-value">127ms</span>
          </div>
          <div class="arch-stat">
            <span class="arch-stat-label">Compression</span>
            <span class="arch-stat-value">92%</span>
          </div>
        </div>
        <div class="arch-code">
<span class="code-comment"># CSV streaming export</span>
<span class="code-key">@router</span>.get(<span class="code-str">"/export/csv"</span>)
<span class="code-key">async def</span> <span class="code-fn">export_csv</span>(symbol: str):
  df = <span class="code-key">await</span> <span class="code-fn">get_ohlcv</span>(symbol)
  stream = df.<span class="code-fn">to_csv</span>(index=<span class="code-key">False</span>)
  <span class="code-key">return</span> <span class="code-fn">StreamingResponse</span>(
    iter([stream]), media_type=<span class="code-str">"text/csv"</span>)
        </div>
      </div>
    </div>

    <!-- Architecture Diagram -->
    <div class="arch-diagram">
      <h2 class="arch-diagram-title">DATA FLOW</h2>
      <div class="diagram-container">
        <div class="diagram-node" style="grid-area: source;">
          <div class="node-icon">📡</div>
          <div class="node-label">Data Sources</div>
          <div class="node-desc">Bloomberg · Reuters · Crypto Exchanges</div>
        </div>
        <div class="diagram-arrow">→</div>
        <div class="diagram-node" style="grid-area: ingest;">
          <div class="node-icon">⚡</div>
          <div class="node-label">FastAPI Ingest</div>
          <div class="node-desc">WebSocket · REST · 50k msg/sec</div>
        </div>
        <div class="diagram-arrow">→</div>
        <div class="diagram-node" style="grid-area: pandas;">
          <div class="node-icon">🐼</div>
          <div class="node-label">Pandas Processing</div>
          <div class="node-desc">Rolling Windows · VWAP · Indicators</div>
        </div>
        <div class="diagram-arrow">→</div>
        <div class="diagram-node" style="grid-area: timescale;">
          <div class="node-icon">🗄️</div>
          <div class="node-label">TimescaleDB</div>
          <div class="node-desc">Hypertables · Compression</div>
        </div>
        <div class="diagram-arrow down">↓</div>
        <div class="diagram-node" style="grid-area: ws;">
          <div class="node-icon">🔌</div>
          <div class="node-label">WebSocket Broadcast</div>
          <div class="node-desc">ConnectionManager · Pub/Sub</div>
        </div>
        <div class="diagram-arrow">→</div>
        <div class="diagram-node" style="grid-area: vue;">
          <div class="node-icon">🖥️</div>
          <div class="node-label">Vue 3 Frontend</div>
          <div class="node-desc">Pinia · D3.js · Real-time Updates</div>
        </div>
      </div>
    </div>

    <!-- Performance Metrics -->
    <div class="arch-metrics">
      <h2 class="arch-metrics-title">SYSTEM PERFORMANCE</h2>
      <div class="metrics-grid">
        <div class="metric-item">
          <div class="metric-item-label">End-to-end Latency</div>
          <div class="metric-item-value">4.2ms</div>
          <div class="metric-item-bar"><div class="bar-fill" style="width: 4%"></div></div>
        </div>
        <div class="metric-item">
          <div class="metric-item-label">Throughput</div>
          <div class="metric-item-value">47k msg/s</div>
          <div class="metric-item-bar"><div class="bar-fill" style="width: 94%"></div></div>
        </div>
        <div class="metric-item">
          <div class="metric-item-label">Uptime</div>
          <div class="metric-item-value">99.99%</div>
          <div class="metric-item-bar"><div class="bar-fill" style="width: 99%"></div></div>
        </div>
        <div class="metric-item">
          <div class="metric-item-label">Data Freshness</div>
          <div class="metric-item-value">250ms</div>
          <div class="metric-item-bar"><div class="bar-fill" style="width: 25%"></div></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const connectionCount = ref(1247)
const latency = ref(4)

// Simulate real-time updates
let interval
onMounted(() => {
  interval = setInterval(() => {
    connectionCount.value = 1247 + Math.floor(Math.random() * 50)
    latency.value = 3 + Math.floor(Math.random() * 4)
  }, 3000)
})

onUnmounted(() => {
  clearInterval(interval)
})
</script>

<style scoped>
.arch-page {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.arch-header {
  margin-bottom: 32px;
  text-align: center;
}

.arch-main-title {
  font-family: var(--font-display);
  font-size: 48px;
  color: var(--accent-cyan);
  letter-spacing: 4px;
  text-shadow: var(--glow-cyan);
  margin-bottom: 8px;
}

.arch-subtitle {
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--text-secondary);
}

.arch-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.arch-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 20px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.arch-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--glow-cyan);
}

.arch-card-title {
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--accent-cyan);
  letter-spacing: 1px;
  text-transform: uppercase;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.arch-icon {
  width: 24px;
  height: 24px;
  background: rgba(0,212,255,0.1);
  border: 1px solid rgba(0,212,255,0.3);
  border-radius: 4px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

.arch-badge {
  margin-left: auto;
  font-size: 9px;
  padding: 2px 6px;
  background: rgba(0,255,136,0.1);
  color: var(--accent-green);
  border: 1px solid rgba(0,255,136,0.2);
  border-radius: 2px;
}

.arch-body {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 16px;
}

.arch-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
  padding: 12px;
  background: rgba(0,0,0,0.2);
  border-radius: 4px;
}

.arch-stat {
  text-align: center;
}

.arch-stat-label {
  display: block;
  font-family: var(--font-mono);
  font-size: 9px;
  color: var(--text-muted);
  text-transform: uppercase;
  margin-bottom: 4px;
}

.arch-stat-value {
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--accent-green);
  font-weight: 700;
}

.arch-code {
  background: rgba(0,0,0,0.4);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 12px;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--accent-green);
  line-height: 1.6;
  overflow-x: auto;
}

.code-comment { color: var(--text-muted); }
.code-key { color: var(--accent-cyan); }
.code-str { color: var(--accent-amber); }
.code-fn { color: var(--accent-purple); }

.arch-diagram {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 24px;
  margin-bottom: 32px;
}

.arch-diagram-title {
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--accent-cyan);
  margin-bottom: 24px;
}

.diagram-container {
  display: grid;
  grid-template-areas: 
    "source arrow1 ingest arrow2 pandas arrow3 timescale"
    ". . . . . . ."
    ". . . ws arrow4 vue .";
  grid-template-columns: repeat(7, 1fr);
  align-items: center;
  justify-items: center;
  gap: 16px;
}

.diagram-node {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px;
  text-align: center;
  width: 100%;
  transition: all 0.2s;
}

.diagram-node:hover {
  border-color: var(--accent-cyan);
  box-shadow: var(--glow-cyan);
}

.node-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.node-label {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--text-primary);
  font-weight: 700;
  margin-bottom: 4px;
}

.node-desc {
  font-size: 9px;
  color: var(--text-muted);
}

.diagram-arrow {
  font-size: 24px;
  color: var(--accent-cyan);
  animation: pulse 2s infinite;
}

.diagram-arrow.down {
  transform: rotate(90deg);
}

.arch-metrics {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 24px;
}

.arch-metrics-title {
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--accent-cyan);
  margin-bottom: 24px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.metric-item {
  padding: 12px;
  background: var(--bg-panel);
  border-radius: 4px;
}

.metric-item-label {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  text-transform: uppercase;
  margin-bottom: 4px;
}

.metric-item-value {
  font-family: var(--font-mono);
  font-size: 24px;
  color: var(--accent-green);
  font-weight: 700;
  margin-bottom: 8px;
}

.metric-item-bar {
  height: 4px;
  background: var(--border);
  border-radius: 2px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  background: var(--accent-cyan);
  border-radius: 2px;
}

@media (max-width: 1200px) {
  .arch-grid {
    grid-template-columns: 1fr;
  }
  
  .diagram-container {
    grid-template-areas: 
      "source"
      "arrow1"
      "ingest"
      "arrow2"
      "pandas"
      "arrow3"
      "timescale"
      "down"
      "ws"
      "arrow4"
      "vue";
    grid-template-columns: 1fr;
  }
  
  .diagram-arrow.down {
    transform: rotate(0deg);
  }
}
</style>