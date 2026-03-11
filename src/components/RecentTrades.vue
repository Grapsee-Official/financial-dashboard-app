<template>
  <div class="bg-terminal-dark border border-terminal-gray rounded-lg p-4">
    <div class="flex justify-between items-center mb-4">
      <h2 class="font-mono text-terminal-green text-sm">RECENT TRADES</h2>
      <span class="font-mono text-terminal-gray text-xs">{{ trades.length }} TRADES</span>
    </div>
    
    <div class="space-y-2 max-h-64 overflow-y-auto">
      <div 
        v-for="trade in trades" 
        :key="trade.id"
        class="grid grid-cols-3 gap-2 py-2 border-b border-terminal-gray border-opacity-20 text-sm"
      >
        <span class="font-mono text-terminal-gray">{{ trade.time }}</span>
        <span :class="['font-mono', trade.type === 'buy' ? 'text-terminal-green' : 'text-terminal-red']">
          ${{ trade.price.toFixed(2) }}
        </span>
        <span class="font-mono text-terminal-gray text-right">{{ trade.size }}</span>
      </div>
      
      <!-- Empty state -->
      <div v-if="trades.length === 0" class="text-center py-8">
        <span class="font-mono text-terminal-gray text-sm">No recent trades</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useFinancialStore } from '../stores/financialStore'

const store = useFinancialStore()
const trades = ref([])

// Generate sample trades
const generateSampleTrades = () => {
  const sampleTrades = []
  const now = new Date()
  const symbols = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA', 'META', 'AMZN']
  
  for (let i = 0; i < 20; i++) {
    const time = new Date(now.getTime() - i * 30000)
    const symbol = symbols[Math.floor(Math.random() * symbols.length)]
    const symbolData = store.marketData.find(s => s.sym === symbol)
    const basePrice = symbolData?.price || 100 + Math.random() * 100
    
    sampleTrades.push({
      id: Date.now() - i,
      time: time.toLocaleTimeString('en-US', { hour12: false }),
      symbol,
      price: basePrice * (1 + (Math.random() - 0.5) * 0.002),
      size: Math.floor(Math.random() * 200 + 10).toString(),
      type: Math.random() > 0.45 ? 'buy' : 'sell'
    })
  }
  
  trades.value = sampleTrades
}

// Load trades from store or generate samples
onMounted(() => {
  if (store.recentTrades && store.recentTrades.length > 0) {
    trades.value = store.recentTrades
  } else {
    generateSampleTrades()
  }
})
</script>