<template>
  <div class="bg-terminal-dark border border-terminal-gray rounded-lg p-4">
    <div class="flex justify-between items-center mb-4">
      <h2 class="font-mono text-terminal-green text-sm">WATCHLIST</h2>
      <span class="font-mono text-terminal-gray text-xs">{{ marketData.length }} SYMBOLS</span>
    </div>
    
    <div class="space-y-2 max-h-96 overflow-y-auto">
      <div 
        v-for="item in marketData" 
        :key="item.sym"
        @click="selectSymbol(item.sym)"
        :class="[
          'flex justify-between items-center p-3 rounded cursor-pointer transition-all duration-200',
          selectedSymbol === item.sym ? 'bg-terminal-gray bg-opacity-30 border-l-2 border-terminal-green' : 'hover:bg-terminal-gray hover:bg-opacity-20'
        ]"
      >
        <div>
          <div class="font-mono font-bold text-white">{{ item.sym }}</div>
          <div class="font-mono text-terminal-gray text-xs">{{ item.name }}</div>
          <div class="mt-1">
            <svg width="60" height="20" viewBox="0 0 60 20">
              <polyline
                :points="getSparklinePoints(item.sym)"
                fill="none"
                :stroke="item.change >= 0 ? '#00ff00' : '#ff3d5a'"
                stroke-width="1.5"
              />
            </svg>
          </div>
        </div>
        <div class="text-right">
          <div class="font-mono text-white">{{ formatPrice(item.price) }}</div>
          <div :class="['font-mono text-xs', item.change >= 0 ? 'text-terminal-green' : 'text-terminal-red']">
            {{ item.change >= 0 ? '▲' : '▼' }} {{ Math.abs(item.pct).toFixed(2) }}%
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useFinancialStore } from '../stores/financialStore'
import { formatPrice } from '../utils/formatters'

const store = useFinancialStore()

const marketData = computed(() => store.marketData)
const selectedSymbol = computed(() => store.selectedSymbol)

const selectSymbol = (symbol) => {
  store.setSelectedSymbol(symbol)
}

const getSparklinePoints = (symbol) => {
  const history = store.priceHistory[symbol]
  if (!history || history.length < 7) return ''
  
  const prices = history.slice(-7).map(d => d.close)
  const min = Math.min(...prices)
  const max = Math.max(...prices)
  const range = max - min || 1
  
  return prices.map((p, i) => 
    `${(i / 6) * 60},${20 - ((p - min) / range) * 20}`
  ).join(' ')
}
</script>