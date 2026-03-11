<template>
  <div ref="chartContainer" class="w-full h-24"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as d3 from 'd3'
import { useFinancialStore } from '../stores/financialStore'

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

let svg = null
let dimensions = { width: 0, height: 0, margins: {} }

const drawChart = () => {
  if (!chartContainer.value) return
  
  const container = chartContainer.value
  dimensions = {
    width: container.clientWidth,
    height: 96, // h-24 = 96px
    margins: { top: 10, right: 20, bottom: 20, left: 40 }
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
  
  // Scales
  const xScale = d3.scaleBand()
    .domain(data.map(d => d.date))
    .range([0, w])
    .padding(0.2)
  
  const yScale = d3.scaleLinear()
    .domain([0, d3.max(data, d => d.volume) * 1.1])
    .range([h, 0])
  
  // Get color based on price trend
  const lastChange = data[data.length - 1].close - data[0].close
  const barColor = lastChange >= 0 ? '#00ff00' : '#ff3d5a'
  
  // Volume bars
  svg.selectAll('.vol-bar')
    .data(data)
    .enter()
    .append('rect')
    .attr('x', d => xScale(d.date))
    .attr('y', d => yScale(d.volume))
    .attr('width', xScale.bandwidth())
    .attr('height', d => h - yScale(d.volume))
    .attr('fill', barColor)
    .attr('opacity', 0.3)
    .attr('rx', 2)
  
  // 7-day moving average line
  const maData = data.map((d, i, arr) => {
    if (i < 6) return null
    const slice = arr.slice(i - 6, i + 1)
    const avg = slice.reduce((sum, v) => sum + v.volume, 0) / 7
    return { date: d.date, volume: avg }
  }).filter(d => d !== null)
  
  if (maData.length > 1) {
    const line = d3.line()
      .x(d => xScale(d.date) + xScale.bandwidth() / 2)
      .y(d => yScale(d.volume))
      .curve(d3.curveMonotoneX)
    
    svg.append('path')
      .datum(maData)
      .attr('fill', 'none')
      .attr('stroke', '#ffb800')
      .attr('stroke-width', 2)
      .attr('stroke-dasharray', '4,4')
      .attr('d', line)
  }
  
  // Y axis
  svg.append('g')
    .attr('class', 'y-axis')
    .call(d3.axisLeft(yScale).ticks(3).tickFormat(d => (d / 1e6).toFixed(0) + 'M'))
    .style('color', '#888')
    .style('font-size', '8px')
    .style('font-family', 'Space Mono')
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