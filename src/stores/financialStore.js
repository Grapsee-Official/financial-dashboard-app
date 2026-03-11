import { defineStore } from 'pinia'

export const useFinancialStore = defineStore('financial', {
  state: () => ({
    marketData: [],
    selectedSymbol: 'AAPL',
    priceHistory: {},
    orderBooks: {},
    recentTrades: [],
    portfolioData: [],
    isConnected: false,
    theme: 'dark',
    allocations: [
      { category: 'TECH', percentage: 38, color: '#00d4ff' },
      { category: 'GROWTH', percentage: 22, color: '#00ff00' },
      { category: 'VALUE', percentage: 15, color: '#ff3d5a' },
      { category: 'COMM', percentage: 11, color: '#ffb800' },
      { category: 'ETF', percentage: 8, color: '#7c5cfc' },
      { category: 'CRYPTO', percentage: 6, color: '#ff6b6b' }
    ]
  }),

  getters: {
    getSelectedSymbolData: (state) => {
      return state.marketData.find(s => s.sym === state.selectedSymbol)
    },
    
    getPriceHistory: (state) => {
      return state.priceHistory[state.selectedSymbol] || []
    },
    
    getOrderBook: (state) => {
      return state.orderBooks[state.selectedSymbol] || { asks: [], bids: [] }
    },
    
    getRecentTrades: (state) => state.recentTrades,
    
    getPortfolioValue: (state) => {
      return state.portfolioData.reduce((sum, item) => sum + item.value, 0)
    },
    
    getAllocations: (state) => state.allocations
  },

  actions: {
    setMarketData(data) {
      this.marketData = data
    },
    
    updateMarketData(symbol, update) {
      const index = this.marketData.findIndex(s => s.sym === symbol)
      if (index !== -1) {
        this.marketData[index] = { ...this.marketData[index], ...update }
      }
    },
    
    setSelectedSymbol(symbol) {
      this.selectedSymbol = symbol
    },
    
    setPriceHistory(symbol, history) {
      this.priceHistory[symbol] = history
    },
    
    updatePriceHistory(symbol, newPoint) {
      if (this.priceHistory[symbol]) {
        this.priceHistory[symbol].push(newPoint)
        if (this.priceHistory[symbol].length > 200) {
          this.priceHistory[symbol].shift()
        }
      }
    },
    
    setOrderBook(symbol, orderBook) {
      this.orderBooks[symbol] = orderBook
    },
    
    addTrade(trade) {
      this.recentTrades.unshift({
        ...trade,
        id: Date.now() + Math.random(),
        time: new Date().toLocaleTimeString()
      })
      if (this.recentTrades.length > 50) {
        this.recentTrades.pop()
      }
    },
    
    setPortfolioData(data) {
      this.portfolioData = data
    },
    
    updatePortfolio(updates) {
      this.portfolioData = updates
    },
    
    setConnectionStatus(status) {
      this.isConnected = status
    },
    
    setTheme(theme) {
      this.theme = theme
      document.body.className = `theme-${theme}`
    }
  }
})