<template>
  <div class="bg-terminal-dark border border-terminal-gray rounded-lg p-4">
    <div class="flex justify-between items-center mb-4">
      <h2 class="font-mono text-terminal-green text-sm">ORDER BOOK · {{ symbol }}</h2>
      <span class="font-mono text-terminal-gray text-xs">DEPTH 10</span>
    </div>
    
    <!-- Asks -->
    <div class="space-y-1 mb-2">
      <div v-for="ask in asks" :key="ask.price" class="relative">
        <div class="flex justify-between items-center py-1 px-2 relative z-10">
          <span class="font-mono text-terminal-red">{{ formatPrice(ask.price) }}</span>
          <span class="font-mono text-terminal-gray">{{ ask.size }}</span>
          <span class="font-mono text-terminal-gray text-xs">{{ ask.total }}</span>
        </div>
        <div 
          class="absolute inset-0 bg-terminal-red bg-opacity-10"
          :style="{ width: (ask.total / maxTotal * 100) + '%' }"
        ></div>
      </div>
    </div>
    
    <!-- Spread -->
    <div class="text-center py-2 my-2 border-y border-terminal-gray border-opacity-30">
      <span class="font-mono text-terminal-amber text-xs">SPREAD: {{ spread }}</span>
    </div>
    
    <!-- Bids -->
    <div class="space-y-1">
      <div v-for="bid in bids" :key="bid.price" class="relative">
        <div class="flex justify-between items-center py-1 px-2 relative z-10">
          <span class="font-mono text-terminal-green">{{ formatPrice(bid.price) }}</span>
          <span class="font-mono text-terminal-gray">{{ bid.size }}</span>
          <span class="font-mono text-terminal-gray text-xs">{{ bid.total }}</span>
        </div>
        <div 
          class="absolute inset-0 bg-terminal-green bg-opacity-10"
          :style="{ width: (bid.total / maxTotal * 100) + '%' }"
        ></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useFinancialStore } from '../stores/financialStore'
import { formatPrice } from '../utils/formatters'

const props = defineProps({
  symbol: {
    type: String,
    required: true
  }
})

const store = useFinancialStore()

// Generate order book data
const generateOrderBook = () => {
  const symbolData = store.marketData.find(s => s.sym === props.symbol)
  if (!symbolData) return { asks: [], bids: [] }
  
  const base = symbolData.price
  const asks = []
  const bids = []
  
  for (let i = 0; i < 8; i++) {
    asks.push({
      price: base + (i + 1) * 0.01 * base / 100,
      size: Math.floor(Math.random() * 500 + 50).toString(),
      total: 0
    })
    
    bids.push({
      price: base - (i + 1) * 0.01 * base / 100,
      size: Math.floor(Math.random() * 500 + 50).toString(),
      total: 0
    })
  }
  
  // Calculate totals
  asks.forEach((a, i) => {
    a.total = asks.slice(0, i + 1).reduce((sum, r) => sum + parseInt(r.size), 0)
  })
  
  bids.forEach((b, i) => {
    b.total = bids.slice(0, i + 1).reduce((sum, r) => sum + parseInt(r.size), 0)
  })
  
  return { asks, bids }
}

const orderBook = computed(() => generateOrderBook())
const asks = computed(() => orderBook.value.asks)
const bids = computed(() => orderBook.value.bids)

const maxTotal = computed(() => {
  const askMax = Math.max(...asks.value.map(a => a.total), 0)
  const bidMax = Math.max(...bids.value.map(b => b.total), 0)
  return Math.max(askMax, bidMax, 1)
})

const spread = computed(() => {
  if (asks.value.length && bids.value.length) {
    const spreadValue = asks.value[0].price - bids.value[0].price
    const spreadPercent = (spreadValue / bids.value[0].price) * 100
    return `$${spreadValue.toFixed(2)} (${spreadPercent.toFixed(3)}%)`
  }
  return '$0.00 (0.000%)'
})
</script>