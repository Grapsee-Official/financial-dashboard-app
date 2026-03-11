<template>
  <div class="bg-terminal-dark border border-terminal-gray rounded-lg p-4">
    <div class="flex justify-between items-center mb-4">
      <div>
        <h2 class="font-mono text-terminal-green text-sm">{{ symbol }} · CANDLESTICK</h2>
        <div class="font-mono text-terminal-gray text-xs">{{ formatDate(range[0]) }} - {{ formatDate(range[1]) }}</div>
      </div>
      <div class="flex space-x-4">
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 bg-terminal-green"></span>
          <span class="font-mono text-terminal-gray text-xs">BULLISH</span>
        </div>
        <div class="flex items-center gap-2">
          <span class="w-3 h-3 bg-terminal-red"></span>
          <span class="font-mono text-terminal-gray text-xs">BEARISH</span>
        </div>
      </div>
    </div>
    
    <div ref="chartContainer" class="w-full h-96"></div>
    
    <!-- Stats Overlay -->
    <div class="grid grid-cols-4 gap-4 mt-4">
      <div v-for="stat in stats" :key="stat.label" class="text-center">
        <div class="font-mono text-terminal-gray text-xs">{{ stat.label }}</div>
        <div class="font-mono text-white text-sm">{{ stat.value }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as d3 from 'd3'
import { useFinancialStore } from '../stores/financialStore'
import { formatPrice, formatDate } from '../utils/formatters'

const props = defineProps({
  symbol: {
    type: String,
    required: true
  },
  timeframe: {
    type: String,
    default: '1W'
  }
})

const store = useFinancialStore()
const chartContainer = ref(null)

const stats = ref([
  { label: 'OPEN', value: '$0.00' },
  { label: 'HIGH', value: '$0.00' },
  { label: 'LOW', value: '$0.00' },
  { label: 'CLOSE', value: '$0.00' }
])

const range = ref([new Date(), new Date()])

let svg = null
let dimensions = { width: 0, height: 0, margins: {} }

const drawChart = () => {
  if (!chartContainer.value) return
  
  const container = chartContainer.value
  dimensions = {
    width: container.clientWidth,
    height: 400,
    margins: { top: 20, right: 20, bottom: 30, left: 50 }
  }
  
  const w = dimensions.width - dimensions.margins.left - dimensions.margins.right
  const h = dimensions.height - dimensions.margins.top - dimensions.margins.bottom
  
  // Clear previous chart
  d3.select(container).selectAll('*').remove()
  
  // Create SVG
  svg = d3.select(container)
    .append('svg')
    .attr('width', dimensions.width)
    .attr('height', dimensions.height)
    .append('g')
    .attr('transform', `translate(${dimensions.margins.left},${dimensions.margins.top})`)
  
  // Get data
  const history = store.priceHistory[props.symbol] || []
  const days = { '1D': 1, '1W': 7, '1M': 30, '3M': 90, '1Y': 365 }[props.timeframe] || 7
  const data = history.slice(-days)
  
  if (data.length === 0) return
  
  // Update range
  range.value = [data[0].date, data[data.length - 1].date]
  
  // Update stats
  const last = data[data.length - 1]
  stats.value = [
    { label: 'OPEN', value: formatPrice(data[0].close) },
    { label: 'HIGH', value: formatPrice(Math.max(...data.map(d => d.high))) },
    { label: 'LOW', value: formatPrice(Math.min(...data.map(d => d.low))) },
    { label: 'CLOSE', value: formatPrice(last.close) }
  ]
  
  // Scales
  const xScale = d3.scaleBand()
    .domain(data.map(d => d.date))
    .range([0, w])
    .padding(0.2)
  
  const yScale = d3.scaleLinear()
    .domain([
      d3.min(data, d => d.low) * 0.995,
      d3.max(data, d => d.high) * 1.005
    ])
    .range([h, 0])
  
  // Grid
  svg.append('g')
    .attr('class', 'grid')
    .selectAll('line')
    .data(yScale.ticks(5))
    .enter()
    .append('line')
    .attr('x1', 0)
    .attr('x2', w)
    .attr('y1', d => yScale(d))
    .attr('y2', d => yScale(d))
    .attr('stroke', '#3a3a3a')
    .attr('stroke-dasharray', '4,4')
  
  // Y axis
  svg.append('g')
    .attr('class', 'y-axis')
    .call(d3.axisLeft(yScale).ticks(5).tickFormat(d => '$' + d.toFixed(0)))
    .style('color', '#888')
    .style('font-size', '10px')
    .style('font-family', 'Space Mono')
  
  // X axis
  svg.append('g')
    .attr('transform', `translate(0,${h})`)
    .call(d3.axisBottom(xScale).ticks(5).tickFormat(d => d3.timeFormat('%b %d')(d)))
    .style('color', '#888')
    .style('font-size', '10px')
    .style('font-family', 'Space Mono')
  
  // Draw candlesticks
  data.forEach(d => {
    const x = xScale(d.date)
    const width = xScale.bandwidth()
    const isBullish = d.close >= d.open
    
    // Wick
    svg.append('line')
      .attr('x1', x + width / 2)
      .attr('x2', x + width / 2)
      .attr('y1', yScale(d.high))
      .attr('y2', yScale(d.low))
      .attr('stroke', isBullish ? '#00ff00' : '#ff3d5a')
      .attr('stroke-width', 1)
    
    // Body
    svg.append('rect')
      .attr('x', x)
      .attr('y', yScale(Math.max(d.open, d.close)))
      .attr('width', width)
      .attr('height', Math.abs(yScale(d.open) - yScale(d.close)))
      .attr('fill', isBullish ? '#00ff00' : '#ff3d5a')
      .attr('opacity', 0.8)
  })
  
  // Moving average
  const maData = data.filter(d => d.ma)
  if (maData.length > 1) {
    const line = d3.line()
      .x(d => xScale(d.date) + xScale.bandwidth() / 2)
      .y(d => yScale(d.ma))
      .curve(d3.curveMonotoneX)
    
    svg.append('path')
      .datum(maData)
      .attr('fill', 'none')
      .attr('stroke', '#ffb800')
      .attr('stroke-width', 2)
      .attr('stroke-dasharray', '6,3')
      .attr('d', line)
  }
}

// Watch for changes
watch([() => props.symbol, () => props.timeframe], () => {
  drawChart()
})

// Resize handler
const handleResize = () => {
  drawChart()
}

onMounted(() => {
  drawChart()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>