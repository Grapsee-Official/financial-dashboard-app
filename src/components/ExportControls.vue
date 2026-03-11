<template>
  <div class="bg-terminal-dark border border-terminal-gray rounded-lg p-4">
    <div class="flex justify-between items-center mb-4">
      <h2 class="font-mono text-terminal-green text-sm">EXPORT DATA</h2>
      <span class="font-mono text-terminal-gray text-xs">CSV · PDF</span>
    </div>
    
    <div class="grid grid-cols-2 gap-3">
      <!-- CV Download Card -->
      <div class="bg-terminal-gray bg-opacity-20 rounded-lg p-3 hover:bg-opacity-30 transition-all duration-200 cursor-pointer group" @click="exportCV">
        <div class="flex items-center space-x-3">
          <div class="w-10 h-10 rounded-full bg-terminal-green bg-opacity-20 flex items-center justify-center group-hover:scale-110 transition-transform">
            <svg class="w-5 h-5 text-terminal-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <div>
            <div class="font-mono text-white text-sm font-bold">CV Data</div>
            <div class="font-mono text-terminal-gray text-xs">Cross-validation</div>
          </div>
        </div>
        <div class="mt-2 text-xs font-mono text-terminal-gray text-center">
          {{ cvDataSize }} records
        </div>
      </div>

      <!-- Portfolio Export Card -->
      <div class="bg-terminal-gray bg-opacity-20 rounded-lg p-3 hover:bg-opacity-30 transition-all duration-200 cursor-pointer group" @click="exportPortfolio">
        <div class="flex items-center space-x-3">
          <div class="w-10 h-10 rounded-full bg-terminal-cyan bg-opacity-20 flex items-center justify-center group-hover:scale-110 transition-transform">
            <svg class="w-5 h-5 text-terminal-cyan" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
            </svg>
          </div>
          <div>
            <div class="font-mono text-white text-sm font-bold">Portfolio</div>
            <div class="font-mono text-terminal-gray text-xs">CSV format</div>
          </div>
        </div>
        <div class="mt-2 text-xs font-mono text-terminal-gray text-center">
          {{ portfolioSize }} assets
        </div>
      </div>

      <!-- Market Data Export Card -->
      <div class="bg-terminal-gray bg-opacity-20 rounded-lg p-3 hover:bg-opacity-30 transition-all duration-200 cursor-pointer group" @click="exportMarket">
        <div class="flex items-center space-x-3">
          <div class="w-10 h-10 rounded-full bg-terminal-amber bg-opacity-20 flex items-center justify-center group-hover:scale-110 transition-transform">
            <svg class="w-5 h-5 text-terminal-amber" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <div>
            <div class="font-mono text-white text-sm font-bold">Market Data</div>
            <div class="font-mono text-terminal-gray text-xs">JSON format</div>
          </div>
        </div>
        <div class="mt-2 text-xs font-mono text-terminal-gray text-center">
          {{ marketDataSize }} symbols
        </div>
      </div>

      <!-- Report Export Card -->
      <div class="bg-terminal-gray bg-opacity-20 rounded-lg p-3 hover:bg-opacity-30 transition-all duration-200 cursor-pointer group" @click="exportReport">
        <div class="flex items-center space-x-3">
          <div class="w-10 h-10 rounded-full bg-terminal-red bg-opacity-20 flex items-center justify-center group-hover:scale-110 transition-transform">
            <svg class="w-5 h-5 text-terminal-red" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
          </div>
          <div>
            <div class="font-mono text-white text-sm font-bold">Full Report</div>
            <div class="font-mono text-terminal-gray text-xs">PDF format</div>
          </div>
        </div>
        <div class="mt-2 text-xs font-mono text-terminal-gray text-center">
          Comprehensive
        </div>
      </div>
    </div>

    <!-- Export Format Selector -->
    <div class="mt-4 flex justify-between items-center">
      <select v-model="exportFormat" class="bg-terminal-gray bg-opacity-20 text-terminal-gray text-xs font-mono rounded px-2 py-1 border border-terminal-gray focus:outline-none focus:border-terminal-green">
        <option value="csv">CSV</option>
        <option value="json">JSON</option>
        <option value="pdf">PDF</option>
      </select>
      
      <button @click="exportAll" class="bg-terminal-green text-black px-4 py-2 rounded font-mono text-xs font-bold hover:bg-opacity-80 transition-all">
        EXPORT ALL
      </button>
    </div>

    <!-- Export Status -->
    <div v-if="exportStatus" class="mt-3 p-2 bg-terminal-gray bg-opacity-20 rounded border border-terminal-green border-opacity-30">
      <p class="font-mono text-terminal-green text-xs">{{ exportStatus }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useFinancialStore } from '../stores/financialStore'
import { formatCurrency } from '../utils/formatters'

const store = useFinancialStore()
const exportFormat = ref('csv')
const exportStatus = ref('')

// Computed sizes
const cvDataSize = computed(() => {
  const history = store.priceHistory[store.selectedSymbol]
  return history ? history.length : 90
})

const portfolioSize = computed(() => {
  return store.portfolioData.length || 8
})

const marketDataSize = computed(() => {
  return store.marketData.length || 7
})

// Export methods
const exportCV = () => {
  const history = store.priceHistory[store.selectedSymbol]
  if (!history) return
  
  const data = history.map(d => ({
    date: d.date.toISOString().split('T')[0],
    open: d.open.toFixed(2),
    high: d.high.toFixed(2),
    low: d.low.toFixed(2),
    close: d.close.toFixed(2),
    volume: d.volume,
    ma7: d.ma ? d.ma.toFixed(2) : 'N/A'
  }))
  
  downloadData(data, `${store.selectedSymbol}_cv_data`, exportFormat.value)
  exportStatus.value = `✓ Exported ${data.length} CV records`
  setTimeout(() => { exportStatus.value = '' }, 3000)
}

const exportPortfolio = () => {
  const data = store.portfolioData.map(asset => ({
    symbol: asset.symbol,
    name: asset.name,
    sector: asset.sector,
    shares: asset.shares,
    currentPrice: asset.currentPrice.toFixed(2),
    value: asset.value.toFixed(2),
    change: asset.change.toFixed(2),
    changePercent: asset.changePercent.toFixed(2)
  }))
  
  downloadData(data, 'portfolio_data', exportFormat.value)
  exportStatus.value = `✓ Exported ${data.length} portfolio assets`
  setTimeout(() => { exportStatus.value = '' }, 3000)
}

const exportMarket = () => {
  const data = store.marketData.map(s => ({
    symbol: s.sym,
    name: s.name,
    price: s.price.toFixed(2),
    change: s.change.toFixed(2),
    changePercent: s.pct.toFixed(2),
    volume: s.vol
  }))
  
  downloadData(data, 'market_data', exportFormat.value)
  exportStatus.value = `✓ Exported ${data.length} market symbols`
  setTimeout(() => { exportStatus.value = '' }, 3000)
}

const exportReport = () => {
  // Simulate PDF generation
  exportStatus.value = '📄 Generating comprehensive report...'
  setTimeout(() => {
    exportStatus.value = '✓ Report generated successfully'
    setTimeout(() => { exportStatus.value = '' }, 3000)
  }, 1500)
}

const exportAll = () => {
  exportStatus.value = '⚡ Exporting all data...'
  setTimeout(() => {
    exportCV()
    exportPortfolio()
    exportMarket()
    exportStatus.value = '✓ All data exported successfully'
    setTimeout(() => { exportStatus.value = '' }, 3000)
  }, 500)
}

// Helper function to download data
const downloadData = (data, filename, format) => {
  let content, mimeType, extension
  
  if (format === 'csv') {
    const headers = Object.keys(data[0]).join(',')
    const rows = data.map(row => Object.values(row).join(','))
    content = [headers, ...rows].join('\n')
    mimeType = 'text/csv'
    extension = 'csv'
  } else if (format === 'json') {
    content = JSON.stringify(data, null, 2)
    mimeType = 'application/json'
    extension = 'json'
  } else {
    // For PDF, we'd normally generate a PDF, but for demo we'll just download as text
    content = JSON.stringify(data, null, 2)
    mimeType = 'application/pdf'
    extension = 'pdf'
  }
  
  const blob = new Blob([content], { type: mimeType })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `${filename}_${new Date().toISOString().split('T')[0]}.${extension}`
  link.click()
  window.URL.revokeObjectURL(url)
}
</script>