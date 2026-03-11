<template>
  <div class="alerts-page">
    <div class="alerts-header">
      <h1 class="alerts-title">ALERTS & NOTIFICATIONS</h1>
      <div class="alerts-actions">
        <button class="alert-btn primary" @click="showCreateAlert = true">
          <span class="btn-icon">➕</span>
          CREATE ALERT
        </button>
        <button class="alert-btn" @click="markAllRead">
          <span class="btn-icon">✓</span>
          MARK ALL READ
        </button>
      </div>
    </div>

    <!-- Alert Stats -->
    <div class="alert-stats">
      <div class="stat-card">
        <div class="stat-value">{{ unreadCount }}</div>
        <div class="stat-label">Unread Alerts</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ activeAlerts.length }}</div>
        <div class="stat-label">Active Alerts</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ triggeredToday }}</div>
        <div class="stat-label">Triggered Today</div>
      </div>
      <div class="stat-card">
        <div class="stat-value">{{ avgResponseTime }}s</div>
        <div class="stat-label">Avg Response</div>
      </div>
    </div>

    <!-- Alert Tabs -->
    <div class="alert-tabs">
      <button 
        v-for="tab in tabs" 
        :key="tab.id"
        class="tab-btn" 
        :class="{ active: currentTab === tab.id }"
        @click="currentTab = tab.id"
      >
        {{ tab.name }}
        <span v-if="tab.count" class="tab-count">{{ tab.count }}</span>
      </button>
    </div>

    <!-- Alerts List -->
    <div class="alerts-list">
      <div v-for="alert in filteredAlerts" :key="alert.id" 
           class="alert-item" 
           :class="{ unread: !alert.read, [alert.severity]: true }">
        <div class="alert-icon">
          {{ getAlertIcon(alert.type) }}
        </div>
        <div class="alert-content">
          <div class="alert-header">
            <span class="alert-title">{{ alert.title }}</span>
            <span class="alert-time">{{ alert.time }}</span>
          </div>
          <div class="alert-message">{{ alert.message }}</div>
          <div v-if="alert.symbol" class="alert-symbol">
            <span class="symbol-tag">{{ alert.symbol }}</span>
            <span :class="['price-change', alert.change >= 0 ? 'up' : 'down']">
              {{ alert.change >= 0 ? '▲' : '▼' }} {{ Math.abs(alert.change) }}%
            </span>
          </div>
          <div class="alert-actions">
            <button class="alert-action" @click="acknowledgeAlert(alert)">✓ Acknowledge</button>
            <button class="alert-action" @click="snoozeAlert(alert)">⏰ Snooze</button>
            <button class="alert-action" @click="deleteAlert(alert)">🗑️ Delete</button>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-if="filteredAlerts.length === 0" class="alerts-empty">
        <div class="empty-icon">🔔</div>
        <h3>No Alerts</h3>
        <p>You're all caught up! No alerts to display.</p>
        <button class="empty-btn" @click="showCreateAlert = true">Create your first alert</button>
      </div>
    </div>

    <!-- Create Alert Modal -->
    <div v-if="showCreateAlert" class="modal-overlay" @click.self="showCreateAlert = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Create New Alert</h3>
          <button class="modal-close" @click="showCreateAlert = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label class="form-label">Alert Type</label>
            <select v-model="newAlert.type" class="form-input">
              <option value="price">Price Alert</option>
              <option value="volume">Volume Alert</option>
              <option value="technical">Technical Indicator</option>
              <option value="news">News Alert</option>
              <option value="portfolio">Portfolio Alert</option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Symbol</label>
            <select v-model="newAlert.symbol" class="form-input">
              <option v-for="s in symbols" :key="s.sym" :value="s.sym">
                {{ s.sym }} - {{ s.name }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label class="form-label">Condition</label>
            <div class="condition-row">
              <select v-model="newAlert.operator" class="form-input small">
                <option value="above">Above</option>
                <option value="below">Below</option>
                <option value="crosses">Crosses</option>
                <option value="equals">Equals</option>
              </select>
              <input type="number" v-model="newAlert.value" class="form-input" placeholder="Value">
              <select v-model="newAlert.unit" class="form-input small">
                <option value="price">Price ($)</option>
                <option value="percent">Percent (%)</option>
                <option value="volume">Volume</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Severity</label>
            <div class="severity-options">
              <label class="severity-option">
                <input type="radio" v-model="newAlert.severity" value="info">
                <span class="severity-dot info"></span>
                Info
              </label>
              <label class="severity-option">
                <input type="radio" v-model="newAlert.severity" value="warning">
                <span class="severity-dot warning"></span>
                Warning
              </label>
              <label class="severity-option">
                <input type="radio" v-model="newAlert.severity" value="critical">
                <span class="severity-dot critical"></span>
                Critical
              </label>
            </div>
          </div>

          <div class="form-group">
            <label class="form-label">Notification Method</label>
            <div class="checkbox-group">
              <label>
                <input type="checkbox" v-model="newAlert.notifications.push"> Push
              </label>
              <label>
                <input type="checkbox" v-model="newAlert.notifications.email"> Email
              </label>
              <label>
                <input type="checkbox" v-model="newAlert.notifications.sms"> SMS
              </label>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="modal-btn" @click="showCreateAlert = false">Cancel</button>
          <button class="modal-btn primary" @click="createAlert">Create Alert</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  symbols: Array
})

// State
const currentTab = ref('all')
const showCreateAlert = ref(false)
const unreadCount = ref(24)
const triggeredToday = ref(47)
const avgResponseTime = ref(2.4)

const tabs = [
  { id: 'all', name: 'All Alerts', count: 156 },
  { id: 'unread', name: 'Unread', count: unreadCount.value },
  { id: 'price', name: 'Price Alerts' },
  { id: 'volume', name: 'Volume Alerts' },
  { id: 'system', name: 'System' }
]

// Sample alerts data
const alerts = ref([
  {
    id: 1,
    type: 'price',
    severity: 'critical',
    title: 'AAPL Price Spike',
    message: 'AAPL has increased by 5.2% in the last 15 minutes',
    symbol: 'AAPL',
    change: 5.2,
    time: '2 minutes ago',
    read: false
  },
  {
    id: 2,
    type: 'volume',
    severity: 'warning',
    title: 'Unusual Volume Detected',
    message: 'NVDA trading volume is 3.5x above 30-day average',
    symbol: 'NVDA',
    change: 250,
    time: '15 minutes ago',
    read: false
  },
  {
    id: 3,
    type: 'technical',
    severity: 'info',
    title: 'RSI Oversold',
    message: 'TSLA RSI(14) has dropped below 30, indicating oversold conditions',
    symbol: 'TSLA',
    change: -8.3,
    time: '32 minutes ago',
    read: true
  },
  {
    id: 4,
    type: 'price',
    severity: 'warning',
    title: 'BTC Support Level',
    message: 'BTC approaching support level at $65,000',
    symbol: 'BTC-X',
    change: -2.1,
    time: '1 hour ago',
    read: true
  },
  {
    id: 5,
    type: 'portfolio',
    severity: 'info',
    title: 'Portfolio Rebalance',
    message: 'Portfolio allocation has drifted by 2.5% from target',
    time: '2 hours ago',
    read: true
  },
  {
    id: 6,
    type: 'system',
    severity: 'critical',
    title: 'WebSocket Disconnected',
    message: 'Real-time data feed disconnected, reconnecting...',
    time: '3 hours ago',
    read: true
  }
])

const activeAlerts = computed(() => {
  return alerts.value.filter(a => !a.read)
})

const filteredAlerts = computed(() => {
  if (currentTab.value === 'all') return alerts.value
  if (currentTab.value === 'unread') return alerts.value.filter(a => !a.read)
  return alerts.value.filter(a => a.type === currentTab.value)
})

// New alert form
const newAlert = ref({
  type: 'price',
  symbol: 'AAPL',
  operator: 'above',
  value: null,
  unit: 'price',
  severity: 'info',
  notifications: {
    push: true,
    email: false,
    sms: false
  }
})

function getAlertIcon(type) {
  const icons = {
    price: '💰',
    volume: '📊',
    technical: '📈',
    news: '📰',
    portfolio: '💼',
    system: '⚙️'
  }
  return icons[type] || '🔔'
}

function acknowledgeAlert(alert) {
  alert.read = true
  unreadCount.value--
}

function snoozeAlert(alert) {
  console.log('Snoozing alert:', alert)
  // Implementation would snooze for 1 hour
}

function deleteAlert(alert) {
  const index = alerts.value.findIndex(a => a.id === alert.id)
  if (index !== -1) {
    if (!alert.read) unreadCount.value--
    alerts.value.splice(index, 1)
  }
}

function markAllRead() {
  alerts.value.forEach(a => a.read = true)
  unreadCount.value = 0
}

function createAlert() {
  const alert = {
    id: alerts.value.length + 1,
    ...newAlert.value,
    title: `${newAlert.value.symbol} ${newAlert.value.type} Alert`,
    message: `Alert created for ${newAlert.value.symbol} when price ${newAlert.value.operator} ${newAlert.value.value}`,
    time: 'Just now',
    read: false
  }
  alerts.value.unshift(alert)
  unreadCount.value++
  showCreateAlert.value = false
  
  // Reset form
  newAlert.value = {
    type: 'price',
    symbol: 'AAPL',
    operator: 'above',
    value: null,
    unit: 'price',
    severity: 'info',
    notifications: {
      push: true,
      email: false,
      sms: false
    }
  }
}
</script>

<style scoped>
.alerts-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}

.alerts-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.alerts-title {
  font-family: var(--font-display);
  font-size: 36px;
  color: var(--accent-cyan);
  letter-spacing: 2px;
}

.alerts-actions {
  display: flex;
  gap: 12px;
}

.alert-btn {
  padding: 8px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 11px;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s;
}

.alert-btn:hover {
  background: var(--bg-hover);
  border-color: var(--border-bright);
  color: var(--text-primary);
}

.alert-btn.primary {
  background: rgba(0,212,255,0.1);
  border-color: var(--accent-cyan);
  color: var(--accent-cyan);
}

.alert-btn.primary:hover {
  background: rgba(0,212,255,0.2);
}

.btn-icon {
  font-size: 14px;
}

.alert-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px;
  text-align: center;
}

.stat-value {
  font-family: var(--font-mono);
  font-size: 32px;
  font-weight: 700;
  color: var(--accent-cyan);
  line-height: 1.2;
  margin-bottom: 4px;
}

.stat-label {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 1px;
}

.alert-tabs {
  display: flex;
  gap: 2px;
  margin-bottom: 20px;
  border-bottom: 1px solid var(--border);
}

.tab-btn {
  padding: 10px 20px;
  background: none;
  border: none;
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 11px;
  cursor: pointer;
  position: relative;
  transition: all 0.2s;
}

.tab-btn:hover {
  color: var(--text-primary);
}

.tab-btn.active {
  color: var(--accent-cyan);
}

.tab-btn.active::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 0;
  right: 0;
  height: 2px;
  background: var(--accent-cyan);
}

.tab-count {
  margin-left: 6px;
  padding: 2px 6px;
  background: rgba(0,212,255,0.1);
  border-radius: 10px;
  font-size: 9px;
}

.alerts-list {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
}

.alert-item {
  display: flex;
  padding: 16px;
  border-bottom: 1px solid var(--border);
  transition: background 0.2s;
  position: relative;
}

.alert-item:last-child {
  border-bottom: none;
}

.alert-item:hover {
  background: var(--bg-hover);
}

.alert-item.unread {
  background: rgba(0,212,255,0.02);
}

.alert-item.unread::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: var(--accent-cyan);
}

.alert-item.critical.unread::before {
  background: var(--accent-red);
}

.alert-item.warning.unread::before {
  background: var(--accent-amber);
}

.alert-item.info.unread::before {
  background: var(--accent-cyan);
}

.alert-icon {
  font-size: 24px;
  margin-right: 16px;
  min-width: 40px;
  text-align: center;
}

.alert-content {
  flex: 1;
}

.alert-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.alert-title {
  font-family: var(--font-mono);
  font-size: 14px;
  font-weight: 700;
  color: var(--text-primary);
}

.alert-time {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
}

.alert-message {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.alert-symbol {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.symbol-tag {
  font-family: var(--font-mono);
  font-size: 10px;
  padding: 2px 6px;
  background: rgba(0,212,255,0.1);
  border: 1px solid rgba(0,212,255,0.2);
  color: var(--accent-cyan);
  border-radius: 2px;
}

.price-change {
  font-family: var(--font-mono);
  font-size: 10px;
}

.price-change.up {
  color: var(--accent-green);
}

.price-change.down {
  color: var(--accent-red);
}

.alert-actions {
  display: flex;
  gap: 8px;
}

.alert-action {
  padding: 4px 8px;
  background: none;
  border: 1px solid var(--border);
  color: var(--text-muted);
  font-family: var(--font-mono);
  font-size: 9px;
  border-radius: 2px;
  cursor: pointer;
  transition: all 0.2s;
}

.alert-action:hover {
  background: var(--bg-panel);
  border-color: var(--border-bright);
  color: var(--text-secondary);
}

.alerts-empty {
  text-align: center;
  padding: 60px 20px;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.alerts-empty h3 {
  font-family: var(--font-mono);
  font-size: 18px;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.alerts-empty p {
  color: var(--text-secondary);
  margin-bottom: 20px;
}

.empty-btn {
  padding: 8px 16px;
  background: rgba(0,212,255,0.1);
  border: 1px solid var(--accent-cyan);
  color: var(--accent-cyan);
  font-family: var(--font-mono);
  font-size: 11px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.empty-btn:hover {
  background: rgba(0,212,255,0.2);
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: 8px;
  width: 500px;
  max-width: 90%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--text-primary);
}

.modal-close {
  background: none;
  border: none;
  color: var(--text-muted);
  font-size: 24px;
  cursor: pointer;
  transition: color 0.2s;
}

.modal-close:hover {
  color: var(--text-primary);
}

.modal-body {
  padding: 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  text-transform: uppercase;
  margin-bottom: 4px;
}

.form-input {
  width: 100%;
  padding: 8px 12px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: 12px;
  border-radius: 4px;
}

.form-input.small {
  width: auto;
  min-width: 100px;
}

.form-input:focus {
  outline: none;
  border-color: var(--accent-cyan);
}

.condition-row {
  display: flex;
  gap: 8px;
  align-items: center;
}

.severity-options {
  display: flex;
  gap: 16px;
}

.severity-option {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
}

.severity-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.severity-dot.info {
  background: var(--accent-cyan);
}

.severity-dot.warning {
  background: var(--accent-amber);
}

.severity-dot.critical {
  background: var(--accent-red);
}

.checkbox-group {
  display: flex;
  gap: 16px;
}

.checkbox-group label {
  display: flex;
  align-items: center;
  gap: 4px;
  color: var(--text-secondary);
  font-size: 12px;
  cursor: pointer;
}

.modal-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.modal-btn {
  padding: 8px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border);
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 11px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.modal-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.modal-btn.primary {
  background: rgba(0,212,255,0.1);
  border-color: var(--accent-cyan);
  color: var(--accent-cyan);
}

.modal-btn.primary:hover {
  background: rgba(0,212,255,0.2);
}

@media (max-width: 768px) {
  .alert-stats {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .alerts-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .alert-tabs {
    overflow-x: auto;
    padding-bottom: 4px;
  }
}
</style>