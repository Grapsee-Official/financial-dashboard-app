<template>
  <div class="chart-container">
    <div class="terminal-header mb-2 flex justify-between items-center">
      <h3 class="text-terminal-blue font-bold">Portfolio Allocation</h3>
      <div class="flex items-center space-x-4 text-sm">
        <span class="text-terminal-gray">Total Value: {{ formatCurrency(totalValue) }}</span>
        <div class="flex items-center space-x-2">
          <div :class="['status-indicator', isConnected ? 'status-online' : 'status-offline']"></div>
          <span class="text-terminal-gray text-xs">{{ isConnected ? 'LIVE' : 'OFFLINE' }}</span>
        </div>
      </div>
    </div>
    
    <div ref="chartContainer" class="w-full h-96 relative">
      <svg ref="svg" class="w-full h-full"></svg>
      <div v-if="loading" class="absolute inset-0 flex items-center justify-center bg-terminal-dark bg-opacity-50">
        <div class="text-terminal-blue">Loading portfolio data...</div>
      </div>
    </div>
    
    <div class="mt-2 grid grid-cols-3 gap-4 text-xs">
      <div class="text-terminal-gray">
        <span class="block">Sectors</span>
        <span class="text-white font-mono">{{ sectorCount }}</span>
      </div>
      <div class="text-terminal-gray">
        <span class="block">Assets</span>
        <span class="text-white font-mono">{{ assetCount }}</span>
      </div>
      <div class="text-terminal-gray">
        <span class="block">Avg Allocation</span>
        <span class="text-white font-mono">{{ formatPercent(avgAllocation) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as d3 from 'd3'
import { useFinancialStore } from '../stores/financialStore'

const financialStore = useFinancialStore()
const chartContainer = ref(null)
const svg = ref(null)
const loading = ref(false)

// Chart dimensions
const width = ref(0)
const height = ref(0)
const margin = { top: 10, right: 10, bottom: 10, left: 10 }
const innerWidth = computed(() => width.value - margin.left - margin.right)
const innerHeight = computed(() => height.value - margin.top - margin.bottom)

// Data
const portfolioData = computed(() => financialStore.portfolioData)
const isConnected = computed(() => financialStore.isConnected)

const totalValue = computed(() => {
  return portfolioData.value.reduce((sum, asset) => sum + asset.value, 0)
})

const sectorCount = computed(() => {
  const sectors = new Set(portfolioData.value.map(asset => asset.sector))
  return sectors.size
})

const assetCount = computed(() => portfolioData.value.length)

const avgAllocation = computed(() => {
  if (portfolioData.value.length === 0) return 0
  return totalValue.value / portfolioData.value.length / (totalValue.value / 100)
})

// Formatting functions
const formatCurrency = (value) => {
  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', minimumFractionDigits: 0 }).format(value)
}

const formatPercent = (percent) => {
  return percent.toFixed(1) + '%'
}

// Color scale for sectors
const colorScale = computed(() => {
  const sectors = [...new Set(portfolioData.value.map(asset => asset.sector))]
  return d3.scaleOrdinal()
    .domain(sectors)
    .range(d3.schemeTableau10)
})

// Chart rendering
const renderChart = () => {
  if (!svg.value || portfolioData.value.length === 0) return
  
  const container = chartContainer.value
  width.value = container.clientWidth
  height.value = container.clientHeight
  
  // Clear previous chart
  d3.select(svg.value).selectAll('*').remove()
  
  // Set up SVG
  const svgElement = d3.select(svg.value)
    .attr('width', width.value)
    .attr('height', height.value)
  
  const g = svgElement.append('g')
    .attr('transform', `translate(${margin.left},${margin.top})`)
  
  // Prepare hierarchical data
  const root = d3.hierarchy({ children: portfolioData.value })
    .sum(d => d.value)
    .sort((a, b) => b.value - a.value)
  
  // Create treemap layout
  const treemap = d3.treemap()
    .size([innerWidth.value, innerHeight.value])
    .padding(4)
    .round(true)
  
  treemap(root)
  
  // Draw tiles
  const tiles = g.selectAll('g')
    .data(root.leaves())
    .enter()
    .append('g')
    .attr('transform', d => `translate(${d.x0},${d.y0})`)
  
  // Background rectangles
  tiles.append('rect')
    .attr('width', d => d.x1 - d.x0)
    .attr('height', d => d.y1 - d.y0)
    .attr('fill', d => colorScale.value(d.data.sector))
    .attr('fill-opacity', 0.8)
    .attr('stroke', '#000')
    .attr('stroke-width', 1)
    .on('mouseover', function(event, d) {
      d3.select(this).attr('fill-opacity', 1)
      showTooltip(event, d)
    })
    .on('mouseout', function() {
      d3.select(this).attr('fill-opacity', 0.8)
      hideTooltip()
    })
  
  // Text labels
  tiles.append('text')
    .attr('x', 4)
    .attr('y', 14)
    .attr('font-size', d => Math.max(10, Math.min(14, (d.x1 - d.x0) / 8)))
    .attr('fill', '#fff')
    .attr('font-weight', 'bold')
    .text(d => d.data.symbol)
    .call(wrap, d => d.x1 - d.x0)
  
  // Value labels
  tiles.append('text')
    .attr('x', 4)
    .attr('y', 28)
    .attr('font-size', d => Math.max(8, Math.min(12, (d.x1 - d.x0) / 10)))
    .attr('fill', '#fff')
    .text(d => formatCurrency(d.data.value))
  
  // Percentage labels
  tiles.append('text')
    .attr('x', 4)
    .attr('y', 40)
    .attr('font-size', d => Math.max(7, Math.min(10, (d.x1 - d.x0) / 12)))
    .attr('fill', '#ccc')
    .text(d => formatPercent((d.data.value / totalValue.value) * 100))
  
  // Tooltip
  const tooltip = d3.select('body').append('div')
    .attr('class', 'absolute bg-terminal-dark border border-terminal-gray p-2 rounded text-xs hidden')
    .style('pointer-events', 'none')
    .style('z-index', 1000)
  
  function showTooltip(event, d) {
    tooltip.classed('hidden', false)
      .html(`
        <div class="font-bold text-terminal-green">${d.data.symbol}</div>
        <div class="text-terminal-gray">${d.data.name}</div>
        <div class="text-white">${formatCurrency(d.data.value)}</div>
        <div class="text-terminal-gray">${formatPercent((d.data.value / totalValue.value) * 100)}</div>
        <div class="text-terminal-gray">Sector: ${d.data.sector}</div>
      `)
      .style('left', (event.pageX + 10) + 'px')
      .style('top', (event.pageY + 10) + 'px')
  }
  
  function hideTooltip() {
    tooltip.classed('hidden', true)
  }
  
  // Text wrapping function
  function wrap(text, width) {
    text.each(function(d) {
      const text = d3.select(this)
      const words = d.data.symbol.split(/\s+/).reverse()
      let word
      let line = []
      let lineNumber = 0
      const lineHeight = 1.1
      const y = text.attr('y')
      const dy = parseFloat(text.attr('dy'))
      let tspan = text.text(null).append('tspan').attr('x', 0).attr('y', y).attr('dy', dy + 'em')
      
      while (word = words.pop()) {
        line.push(word)
        tspan.text(line.join(' '))
        if (tspan.node().getComputedTextLength() > width.value - 8) {
          line.pop()
          tspan.text(line.join(' '))
          line = [word]
          tspan = text.append('tspan').attr('x', 0).attr('y', y).attr('dy', ++lineNumber * lineHeight + dy + 'em').text(word)
        }
      }
    })
  }
}

// Resize handler
const handleResize = () => {
  nextTick(() => {
    renderChart()
  })
}

// Watch for data changes
watch(portfolioData, () => {
  nextTick(() => {
    renderChart()
  })
}, { deep: true })

// Lifecycle hooks
onMounted(() => {
  window.addEventListener('resize', handleResize)
  nextTick(() => {
    renderChart()
  })
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  // Clean up tooltip
  d3.select('.absolute.bg-terminal-dark.border.border-terminal-gray.p-2.rounded.text-xs').remove()
})
</script>

<style scoped>
rect:hover {
  stroke: #fff;
  stroke-width: 2;
}

text {
  text-shadow: 0 1px 0 #000;
}
</style>