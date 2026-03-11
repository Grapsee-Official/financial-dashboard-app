<template>
  <div class="reports-page">
    <div class="reports-header">
      <h1 class="reports-title">FINANCIAL REPORTS</h1>
      <div class="reports-actions">
        <button class="report-btn primary" @click="generateReport">
          <span class="btn-icon">📊</span>
          GENERATE NEW REPORT
        </button>
        <button class="report-btn" @click="exportAll">
          <span class="btn-icon">📥</span>
          EXPORT ALL
        </button>
      </div>
    </div>

    <!-- Report Filters -->
    <div class="report-filters">
      <div class="filter-group">
        <label class="filter-label">Report Type</label>
        <select v-model="reportType" class="filter-select">
          <option value="portfolio">Portfolio Summary</option>
          <option value="performance">Performance Report</option>
          <option value="tax">Tax Report</option>
          <option value="risk">Risk Analysis</option>
          <option value="custom">Custom Report</option>
        </select>
      </div>
      <div class="filter-group">
        <label class="filter-label">Time Period</label>
        <select v-model="timePeriod" class="filter-select">
          <option value="1D">Last 24 Hours</option>
          <option value="1W">Last Week</option>
          <option value="1M">Last Month</option>
          <option value="3M">Last Quarter</option>
          <option value="1Y">Last Year</option>
          <option value="YTD">Year to Date</option>
          <option value="ALL">All Time</option>
        </select>
      </div>
      <div class="filter-group">
        <label class="filter-label">Format</label>
        <select v-model="exportFormat" class="filter-select">
          <option value="pdf">PDF</option>
          <option value="csv">CSV</option>
          <option value="excel">Excel</option>
          <option value="json">JSON</option>
        </select>
      </div>
      <button class="filter-apply" @click="applyFilters">APPLY FILTERS</button>
    </div>

    <!-- Reports Grid -->
    <div class="reports-grid">
      <!-- Portfolio Summary Card -->
      <div class="report-card" @click="viewReport('portfolio')">
        <div class="report-card-header">
          <span class="report-card-icon">📈</span>
          <span class="report-card-badge">UPDATED</span>
        </div>
        <h3 class="report-card-title">Portfolio Summary</h3>
        <p class="report-card-desc">Complete overview of your holdings, allocations, and performance metrics.</p>
        <div class="report-card-meta">
          <span>Last run: Today 09:30</span>
          <span>Size: 2.4 MB</span>
        </div>
        <div class="report-card-footer">
          <span class="report-card-tag">PDF</span>
          <span class="report-card-tag">CSV</span>
          <span class="report-card-tag">JSON</span>
        </div>
      </div>

      <!-- Performance Report Card -->
      <div class="report-card" @click="viewReport('performance')">
        <div class="report-card-header">
          <span class="report-card-icon">📊</span>
          <span class="report-card-badge">DAILY</span>
        </div>
        <h3 class="report-card-title">Performance Report</h3>
        <p class="report-card-desc">Detailed performance analysis with returns, benchmarks, and attribution.</p>
        <div class="report-card-meta">
          <span>Last run: Yesterday 16:45</span>
          <span>Size: 3.8 MB</span>
        </div>
        <div class="report-card-footer">
          <span class="report-card-tag">PDF</span>
          <span class="report-card-tag">EXCEL</span>
        </div>
      </div>

      <!-- Tax Report Card -->
      <div class="report-card" @click="viewReport('tax')">
        <div class="report-card-header">
          <span class="report-card-icon">💰</span>
          <span class="report-card-badge">QUARTERLY</span>
        </div>
        <h3 class="report-card-title">Tax Report</h3>
        <p class="report-card-desc">Capital gains, losses, and tax liability calculations for filing.</p>
        <div class="report-card-meta">
          <span>Last run: Mar 31, 2024</span>
          <span>Size: 1.2 MB</span>
        </div>
        <div class="report-card-footer">
          <span class="report-card-tag">PDF</span>
          <span class="report-card-tag">CSV</span>
        </div>
      </div>

      <!-- Risk Analysis Card -->
      <div class="report-card" @click="viewReport('risk')">
        <div class="report-card-header">
          <span class="report-card-icon">⚠️</span>
          <span class="report-card-badge">REAL-TIME</span>
        </div>
        <h3 class="report-card-title">Risk Analysis</h3>
        <p class="report-card-desc">VaR, CVaR, beta, volatility, and other risk metrics.</p>
        <div class="report-card-meta">
          <span>Last run: Today 10:15</span>
          <span>Size: 4.1 MB</span>
        </div>
        <div class="report-card-footer">
          <span class="report-card-tag">PDF</span>
          <span class="report-card-tag">JSON</span>
        </div>
      </div>

      <!-- Custom Report Card -->
      <div class="report-card" @click="viewReport('custom')">
        <div class="report-card-header">
          <span class="report-card-icon">🔧</span>
          <span class="report-card-badge">CUSTOM</span>
        </div>
        <h3 class="report-card-title">Custom Report</h3>
        <p class="report-card-desc">Build your own report with selected metrics and timeframes.</p>
        <div class="report-card-meta">
          <span>Last run: Never</span>
          <span>Size: -</span>
        </div>
        <div class="report-card-footer">
          <span class="report-card-tag">CONFIGURE</span>
        </div>
      </div>

      <!-- Scheduled Reports Card -->
      <div class="report-card" @click="viewReport('scheduled')">
        <div class="report-card-header">
          <span class="report-card-icon">⏰</span>
          <span class="report-card-badge">AUTOMATED</span>
        </div>
        <h3 class="report-card-title">Scheduled Reports</h3>
        <p class="report-card-desc">Manage automated report delivery via email and API.</p>
        <div class="report-card-meta">
          <span>Next run: Tomorrow 08:00</span>
          <span>3 schedules</span>
        </div>
        <div class="report-card-footer">
          <span class="report-card-tag">MANAGE</span>
        </div>
      </div>
    </div>

    <!-- Recent Reports Table -->
    <div class="recent-reports">
      <h2 class="recent-reports-title">RECENT REPORTS</h2>
      <table class="reports-table">
        <thead>
          <tr>
            <th>Report Name</th>
            <th>Type</th>
            <th>Date Generated</th>
            <th>Format</th>
            <th>Size</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="report in recentReports" :key="report.id">
            <td>{{ report.name }}</td>
            <td><span class="report-type" :class="report.type">{{ report.type }}</span></td>
            <td>{{ report.date }}</td>
            <td>{{ report.format.toUpperCase() }}</td>
            <td>{{ report.size }}</td>
            <td>
              <button class="action-btn" @click="downloadReport(report)">📥</button>
              <button class="action-btn" @click="shareReport(report)">📤</button>
              <button class="action-btn" @click="deleteReport(report)">🗑️</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Report Preview Modal -->
    <div v-if="showPreview" class="modal-overlay" @click.self="showPreview = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ selectedReport }} Report Preview</h3>
          <button class="modal-close" @click="showPreview = false">×</button>
        </div>
        <div class="modal-body">
          <div class="preview-placeholder">
            <div class="preview-icon">📄</div>
            <p>Report preview would be generated here with actual data</p>
            <p class="preview-note">In production, this would display a PDF preview or data table</p>
          </div>
        </div>
        <div class="modal-footer">
          <button class="modal-btn" @click="downloadPreview">Download</button>
          <button class="modal-btn primary" @click="sharePreview">Share</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const props = defineProps({
  symbols: Array,
  priceData: Object,
  portfolioData: Array
})

const reportType = ref('portfolio')
const timePeriod = ref('1M')
const exportFormat = ref('pdf')
const showPreview = ref(false)
const selectedReport = ref('')

const recentReports = ref([
  { id: 1, name: 'Portfolio Summary - Q1 2024', type: 'portfolio', date: '2024-03-31 16:30', format: 'pdf', size: '2.4 MB' },
  { id: 2, name: 'Performance Report - March', type: 'performance', date: '2024-03-31 16:30', format: 'excel', size: '3.8 MB' },
  { id: 3, name: 'Tax Report - FY 2023', type: 'tax', date: '2024-01-15 09:45', format: 'pdf', size: '1.2 MB' },
  { id: 4, name: 'Risk Analysis - Weekly', type: 'risk', date: '2024-03-30 10:15', format: 'json', size: '4.1 MB' },
  { id: 5, name: 'Custom Report - Tech Sector', type: 'custom', date: '2024-03-28 14:20', format: 'csv', size: '0.8 MB' }
])

function generateReport() {
  showPreview.value = true
  selectedReport.value = reportType.value
}

function viewReport(type) {
  selectedReport.value = type
  showPreview.value = true
}

function downloadReport(report) {
  console.log('Downloading report:', report)
  // Implementation would trigger actual download
}

function shareReport(report) {
  console.log('Sharing report:', report)
  // Implementation would open share dialog
}

function deleteReport(report) {
  const index = recentReports.value.findIndex(r => r.id === report.id)
  if (index !== -1) {
    recentReports.value.splice(index, 1)
  }
}

function downloadPreview() {
  console.log('Downloading preview')
  showPreview.value = false
}

function sharePreview() {
  console.log('Sharing preview')
  showPreview.value = false
}

function applyFilters() {
  console.log('Applying filters:', { reportType: reportType.value, timePeriod: timePeriod.value, exportFormat: exportFormat.value })
}

function exportAll() {
  console.log('Exporting all reports')
}
</script>

<style scoped>
.reports-page {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.reports-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.reports-title {
  font-family: var(--font-display);
  font-size: 36px;
  color: var(--accent-cyan);
  letter-spacing: 2px;
}

.reports-actions {
  display: flex;
  gap: 12px;
}

.report-btn {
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

.report-btn:hover {
  background: var(--bg-hover);
  border-color: var(--border-bright);
  color: var(--text-primary);
}

.report-btn.primary {
  background: rgba(0,212,255,0.1);
  border-color: var(--accent-cyan);
  color: var(--accent-cyan);
}

.report-btn.primary:hover {
  background: rgba(0,212,255,0.2);
}

.btn-icon {
  font-size: 14px;
}

.report-filters {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 32px;
  display: flex;
  gap: 16px;
  align-items: flex-end;
}

.filter-group {
  flex: 1;
}

.filter-label {
  display: block;
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  text-transform: uppercase;
  margin-bottom: 4px;
}

.filter-select {
  width: 100%;
  padding: 8px 12px;
  background: var(--bg-panel);
  border: 1px solid var(--border);
  color: var(--text-primary);
  font-family: var(--font-mono);
  font-size: 12px;
  border-radius: 4px;
  cursor: pointer;
}

.filter-select:focus {
  outline: none;
  border-color: var(--accent-cyan);
}

.filter-apply {
  padding: 8px 24px;
  background: var(--accent-cyan);
  border: none;
  color: #000;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  border-radius: 4px;
  cursor: pointer;
  transition: opacity 0.2s;
}

.filter-apply:hover {
  opacity: 0.8;
}

.reports-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.report-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s;
}

.report-card:hover {
  transform: translateY(-2px);
  border-color: var(--accent-cyan);
  box-shadow: var(--glow-cyan);
}

.report-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.report-card-icon {
  font-size: 32px;
}

.report-card-badge {
  font-family: var(--font-mono);
  font-size: 9px;
  padding: 2px 6px;
  background: rgba(0,212,255,0.1);
  color: var(--accent-cyan);
  border: 1px solid rgba(0,212,255,0.2);
  border-radius: 2px;
}

.report-card-title {
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.report-card-desc {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin-bottom: 16px;
}

.report-card-meta {
  display: flex;
  justify-content: space-between;
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  margin-bottom: 16px;
}

.report-card-footer {
  display: flex;
  gap: 8px;
}

.report-card-tag {
  font-family: var(--font-mono);
  font-size: 9px;
  padding: 2px 6px;
  background: var(--bg-panel);
  border: 1px solid var(--border);
  color: var(--text-secondary);
  border-radius: 2px;
}

.recent-reports {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 20px;
}

.recent-reports-title {
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--accent-cyan);
  margin-bottom: 16px;
}

.reports-table {
  width: 100%;
  border-collapse: collapse;
  font-family: var(--font-mono);
  font-size: 11px;
}

.reports-table th {
  text-align: left;
  padding: 12px 8px;
  color: var(--text-muted);
  font-weight: 500;
  border-bottom: 1px solid var(--border);
}

.reports-table td {
  padding: 12px 8px;
  border-bottom: 1px solid rgba(30,45,61,0.5);
  color: var(--text-secondary);
}

.reports-table tr:hover td {
  background: var(--bg-hover);
}

.report-type {
  display: inline-block;
  padding: 2px 6px;
  border-radius: 2px;
  font-size: 9px;
  text-transform: uppercase;
}

.report-type.portfolio { background: rgba(0,212,255,0.1); color: var(--accent-cyan); }
.report-type.performance { background: rgba(0,255,136,0.1); color: var(--accent-green); }
.report-type.tax { background: rgba(255,61,90,0.1); color: var(--accent-red); }
.report-type.risk { background: rgba(255,184,0,0.1); color: var(--accent-amber); }
.report-type.custom { background: rgba(124,92,252,0.1); color: var(--accent-purple); }

.action-btn {
  background: none;
  border: none;
  font-size: 14px;
  cursor: pointer;
  padding: 4px;
  margin: 0 2px;
  opacity: 0.6;
  transition: opacity 0.2s;
}

.action-btn:hover {
  opacity: 1;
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
  width: 600px;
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
  min-height: 300px;
}

.preview-placeholder {
  text-align: center;
  padding: 40px;
}

.preview-icon {
  font-size: 64px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.preview-note {
  font-family: var(--font-mono);
  font-size: 10px;
  color: var(--text-muted);
  margin-top: 8px;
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

@media (max-width: 1200px) {
  .reports-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .reports-grid {
    grid-template-columns: 1fr;
  }
  
  .reports-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .report-filters {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>