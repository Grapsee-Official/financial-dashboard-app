<template>
  <div class="bg-terminal-dark border border-terminal-gray rounded-lg p-4">
    <h2 class="font-mono text-terminal-green text-sm mb-4">PORTFOLIO SUMMARY</h2>
    
    <div class="mb-4">
      <div class="font-mono text-terminal-gray text-xs">TOTAL VALUE</div>
      <div class="font-mono text-white text-2xl font-bold">{{ formatCurrency(totalValue) }}</div>
      <div :class="['font-mono text-sm', totalChange >= 0 ? 'text-terminal-green' : 'text-terminal-red']">
        {{ totalChange >= 0 ? '▲' : '▼' }} {{ formatCurrency(Math.abs(totalChange)) }} ({{ totalChangePercent.toFixed(2) }}%)
      </div>
    </div>
    
    <!-- Allocation Bars -->
    <div class="mb-4">
      <div class="font-mono text-terminal-gray text-xs mb-2">ALLOCATION</div>
      <div class="flex h-2 rounded overflow-hidden">
        <div 
          v-for="item in allocations" 
          :key="item.category"
          :style="{ width: item.percentage + '%', backgroundColor: item.color }"
          :title="`${item.category}: ${item.percentage}%`"
          class="h-full transition-all hover:opacity-80"
        />
      </div>
      <div class="flex flex-wrap gap-3 mt-2">
        <div v-for="item in allocations" :key="item.category" class="flex items-center gap-1">
          <div :style="{ backgroundColor: item.color }" class="w-2 h-2 rounded-full"></div>
          <span class="font-mono text-terminal-gray text-xs">{{ item.category }} {{ item.percentage }}%</span>
        </div>
      </div>
    </div>
    
    <!-- Holdings Preview -->
    <div>
      <div class="font-mono text-terminal-gray text-xs mb-2">TOP HOLDINGS</div>
      <div v-for="holding in portfolioData.slice(0, 3)" :key="holding.symbol" class="flex justify-between items-center py-2 border-b border-terminal-gray border-opacity-20">
        <div>
          <span class="font-mono text-white">{{ holding.symbol }}</span>
          <span class="font-mono text-terminal-gray text-xs ml-2">{{ holding.shares }} shares</span>
        </div>
        <div>
          <span class="font-mono text-white">{{ formatCurrency(holding.value) }}</span>
          <span :class="['font-mono text-xs ml-2', holding.change >= 0 ? 'text-terminal-green' : 'text-terminal-red']">
            {{ holding.changePercent.toFixed(2) }}%
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useFinancialStore } from '../stores/financialStore'
import { formatCurrency } from '../utils/formatters'

const store = useFinancialStore()

const portfolioData = computed(() => store.portfolioData)
const allocations = computed(() => store.allocations)

const totalValue = computed(() => {
  return portfolioData.value.reduce((sum, item) => sum + item.value, 0)
})

const totalChange = computed(() => {
  return portfolioData.value.reduce((sum, item) => sum + (item.change * item.shares), 0)
})

const totalChangePercent = computed(() => {
  const total = totalValue.value
  const change = totalChange.value
  return total > 0 ? (change / (total - change)) * 100 : 0
})
</script>