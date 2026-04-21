(function() {
    'use strict';

    const API_BASE = '/api/v1';
    const REFRESH_INTERVAL = 60000;

    let currentSymbol = null;
    let chart = null;
    let refreshTimer = null;
    let watchlist = JSON.parse(localStorage.getItem('watchlist') || '["SPY","QQQ","DIA","VIX"]');

    const elements = {
        symbolInput: document.getElementById('symbolInput'),
        searchBtn: document.getElementById('searchBtn'),
        watchlistInput: document.getElementById('watchlistInput'),
        addWatchlistBtn: document.getElementById('addWatchlistBtn'),
        watchlistItems: document.getElementById('watchlistItems'),
        indicesGrid: document.getElementById('indicesGrid'),
        stockDetail: document.getElementById('stockDetail'),
        welcomeState: document.getElementById('welcomeState'),
        loadingOverlay: document.getElementById('loadingOverlay'),
        errorOverlay: document.getElementById('errorOverlay'),
        errorMessage: document.getElementById('errorMessage'),
        retryBtn: document.getElementById('retryBtn'),
        companyName: document.getElementById('companyName'),
        stockSymbol: document.getElementById('stockSymbol'),
        currentPrice: document.getElementById('currentPrice'),
        priceChange: document.getElementById('priceChange'),
        peRatio: document.getElementById('peRatio'),
        eps: document.getElementById('eps'),
        volume: document.getElementById('volume'),
        marketCap: document.getElementById('marketCap'),
        fiftyTwoWeekHigh: document.getElementById('fiftyTwoWeekHigh'),
        fiftyTwoWeekLow: document.getElementById('fiftyTwoWeekLow'),
        aiSummary: document.getElementById('aiSummary'),
        keyFactors: document.getElementById('keyFactors'),
        risksList: document.getElementById('risksList'),
        opportunitiesList: document.getElementById('opportunitiesList'),
        techTrend: document.getElementById('techTrend'),
        techSupport: document.getElementById('techSupport'),
        techResistance: document.getElementById('techResistance'),
        techMomentum: document.getElementById('techMomentum'),
        shortTermOutlook: document.getElementById('shortTermOutlook'),
        longTermOutlook: document.getElementById('longTermOutlook'),
        priceTarget: document.getElementById('priceTarget'),
        newsList: document.getElementById('newsList'),
        recommendationBadge: document.getElementById('recommendationBadge'),
        confidenceFill: document.getElementById('confidenceFill'),
        confidenceValue: document.getElementById('confidenceValue'),
        sentimentIndicator: document.getElementById('sentimentIndicator'),
    };

    function init() {
        loadMarketIndices();
        renderWatchlist();
        bindEvents();
    }

    function bindEvents() {
        elements.searchBtn.addEventListener('click', handleSearch);
        elements.symbolInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') handleSearch();
        });

        elements.addWatchlistBtn.addEventListener('click', addToWatchlist);
        elements.watchlistInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') addToWatchlist();
        });

        elements.retryBtn.addEventListener('click', () => {
            hideError();
            if (currentSymbol) searchStock(currentSymbol);
        });

        document.querySelectorAll('.tf-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                document.querySelectorAll('.tf-btn').forEach(b => b.classList.remove('active'));
                e.target.classList.add('active');
                if (currentSymbol) loadPriceHistory(currentSymbol, e.target.dataset.period);
            });
        });
    }

    async function handleSearch() {
        const symbol = elements.symbolInput.value.trim().toUpperCase();
        if (!symbol) return;
        await searchStock(symbol);
    }

    async function searchStock(symbol) {
        currentSymbol = symbol;
        elements.symbolInput.value = symbol;
        showLoading();

        try {
            const response = await fetch(`${API_BASE}/analyze`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ symbol }),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.data?.message || 'Stock not found');
            }

            hideLoading();
            hideWelcome();
            renderStockDetail(data.data);
            startAutoRefresh();

        } catch (error) {
            hideLoading();
            showError(error.message);
        }
    }

    function renderStockDetail(data) {
        const stockData = data.stock_data || {};
        const aiAnalysis = data.ai_analysis || {};

        elements.companyName.textContent = stockData.company_name || data.symbol;
        elements.stockSymbol.textContent = stockData.symbol || data.symbol;
        
        const price = stockData.current_price;
        const change = stockData.change;
        const changePercent = stockData.change_percent;
        
        elements.currentPrice.textContent = formatPrice(price);
        
        if (change !== undefined && changePercent !== undefined) {
            const isPositive = change >= 0;
            const sign = isPositive ? '+' : '';
            elements.priceChange.textContent = `${sign}${formatNumber(change)} (${sign}${changePercent?.toFixed(2)}%)`;
            elements.priceChange.className = `price-change ${isPositive ? 'positive' : 'negative'}`;
        }

        elements.peRatio.textContent = formatValue(stockData.pe_ratio);
        elements.eps.textContent = formatCurrency(stockData.eps);
        elements.volume.textContent = formatVolume(stockData.volume);
        elements.marketCap.textContent = formatMarketCap(stockData.market_cap);
        elements.fiftyTwoWeekHigh.textContent = formatPrice(stockData.fifty_two_week_high);
        elements.fiftyTwoWeekLow.textContent = formatPrice(stockData.fifty_two_week_low);

        renderAIAnalysis(aiAnalysis);
        renderPriceChart(data.price_history || []);
        renderNews(data.news || []);
    }

    function renderAIAnalysis(analysis) {
        if (!analysis || analysis.error) {
            elements.aiSummary.textContent = 'AI analysis not available';
            return;
        }

        elements.aiSummary.textContent = analysis.summary || 'No summary available';

        const rec = (analysis.recommendation || 'hold').toLowerCase();
        elements.recommendationBadge.className = `recommendation-badge ${rec}`;
        elements.recommendationBadge.querySelector('.badge-text').textContent = rec.toUpperCase();

        const confidence = analysis.confidence || 5;
        elements.confidenceFill.style.width = `${confidence * 10}%`;
        elements.confidenceValue.textContent = `${confidence}/10`;

        const sentiment = (analysis.sentiment || 'neutral').toLowerCase();
        const iconEl = elements.sentimentIndicator.querySelector('.sentiment-icon');
        const textEl = elements.sentimentIndicator.querySelector('.sentiment-text');
        
        if (sentiment.includes('bullish') || sentiment.includes('positive')) {
            iconEl.className = 'sentiment-icon bullish';
            iconEl.textContent = '▲';
            textEl.textContent = 'Bullish';
        } else if (sentiment.includes('bearish') || sentiment.includes('negative')) {
            iconEl.className = 'sentiment-icon bearish';
            iconEl.textContent = '▼';
            textEl.textContent = 'Bearish';
        } else {
            iconEl.className = 'sentiment-icon neutral';
            iconEl.textContent = '◆';
            textEl.textContent = 'Neutral';
        }

        if (analysis.key_factors && analysis.key_factors.length) {
            elements.keyFactors.innerHTML = analysis.key_factors.map((f, i) => 
                `<li><span class="factor-num">${i + 1}</span>${escapeHtml(f)}</li>`
            ).join('');
        }

        if (analysis.risks && analysis.risks.length) {
            elements.risksList.innerHTML = analysis.risks.map(r => `<li>${escapeHtml(r)}</li>`).join('');
        }

        if (analysis.opportunities && analysis.opportunities.length) {
            elements.opportunitiesList.innerHTML = analysis.opportunities.map(o => `<li>${escapeHtml(o)}</li>`).join('');
        }

        const tech = analysis.technical_analysis || {};
        elements.techTrend.textContent = tech.trend || 'N/A';
        elements.techSupport.textContent = formatPrice(tech.support_level);
        elements.techResistance.textContent = formatPrice(tech.resistance_level);
        elements.techMomentum.textContent = tech.momentum || 'N/A';

        elements.shortTermOutlook.textContent = analysis.short_term_outlook || 'N/A';
        elements.longTermOutlook.textContent = analysis.long_term_outlook || 'N/A';
        elements.priceTarget.textContent = formatPrice(analysis.price_target);
    }

    function renderPriceChart(history) {
        const ctx = document.getElementById('priceChart').getContext('2d');
        
        if (chart) {
            chart.destroy();
        }

        if (!history || !history.length) {
            ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height);
            return;
        }

        const labels = history.map(h => {
            const d = new Date(h.date);
            return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        });
        
        const prices = history.map(h => h.close);

        chart = new Chart(ctx, {
            type: 'line',
            data: {
                labels,
                datasets: [{
                    label: 'Price',
                    data: prices,
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                        backgroundColor: '#1a1a1a',
                        borderColor: '#6366f1',
                        borderWidth: 1,
                        titleFont: { family: 'JetBrains Mono' },
                        bodyFont: { family: 'JetBrains Mono' },
                    }
                },
                scales: {
                    x: {
                        grid: { color: '#222222' },
                        ticks: { color: '#888888', font: { family: 'JetBrains Mono', size: 10 } }
                    },
                    y: {
                        grid: { color: '#222222' },
                        ticks: { 
                            color: '#888888', 
                            font: { family: 'JetBrains Mono', size: 10 },
                            callback: (value) => '$' + value.toFixed(0)
                        }
                    }
                },
                interaction: {
                    mode: 'index',
                    intersect: false,
                }
            }
        });

        const updated = document.getElementById('chartUpdated');
        updated.textContent = `Updated ${new Date().toLocaleTimeString()}`;
    }

    function renderNews(news) {
        if (!news || !news.length) {
            elements.newsList.innerHTML = '<div class="news-item"><p>No news available</p></div>';
            return;
        }

        elements.newsList.innerHTML = news.map(item => `
            <div class="news-item" onclick="window.open('${escapeHtml(item.url)}', '_blank')">
                <h4>${escapeHtml(item.title)}</h4>
                <p>${escapeHtml(item.snippet)}</p>
                <span class="news-source">${escapeHtml(item.source || 'Unknown')} • ${item.date || 'N/A'}</span>
            </div>
        `).join('');
    }

    async function loadPriceHistory(symbol, period = '1mo') {
        try {
            const response = await fetch(`${API_BASE}/stock/${symbol}/history?period=${period}`);
            const data = await response.json();
            
            if (data.data?.data) {
                renderPriceChart(data.data.data);
            }
        } catch (error) {
            console.error('Failed to load price history:', error);
        }
    }

    async function loadMarketIndices() {
        const indices = ['SPY', 'QQQ', 'DIA', 'VIX'];
        
        try {
            const response = await fetch(`${API_BASE}/stock/compare?symbols=${indices.join(',')}`);
            const data = await response.json();
            
            if (data.data?.data) {
                renderIndices(data.data.data);
            }
        } catch (error) {
            elements.indicesGrid.innerHTML = '<p>Failed to load market data</p>';
        }
    }

    function renderIndices(stocks) {
        elements.indicesGrid.innerHTML = stocks.map(s => {
            const change = s.change;
            const isPositive = change >= 0;
            
            return `
                <div class="index-card" onclick="setSymbol('${s.symbol}')">
                    <div class="index-name">${s.symbol}</div>
                    <div class="index-value">${formatPrice(s.current_price)}</div>
                    <div class="index-change ${isPositive ? 'positive' : 'negative'}">
                        ${isPositive ? '+' : ''}${formatNumber(change)} (${s.change_percent?.toFixed(2) || 0}%)
                    </div>
                </div>
            `;
        }).join('');
    }

    function renderWatchlist() {
        if (!watchlist.length) {
            elements.watchlistItems.innerHTML = '<div class="watchlist-empty">Add stocks to your watchlist</div>';
            return;
        }

        elements.watchlistItems.innerHTML = watchlist.map(symbol => `
            <div class="watchlist-item" onclick="setSymbol('${symbol}')">
                <span class="wl-symbol">${symbol}</span>
                <button class="btn-remove" onclick="event.stopPropagation(); removeFromWatchlist('${symbol}')">×</button>
            </div>
        `).join('');
    }

    function addToWatchlist() {
        const symbol = elements.watchlistInput.value.trim().toUpperCase();
        if (!symbol) return;
        
        if (!watchlist.includes(symbol)) {
            watchlist.push(symbol);
            localStorage.setItem('watchlist', JSON.stringify(watchlist));
            renderWatchlist();
            loadWatchlistPrices();
        }
        
        elements.watchlistInput.value = '';
    }

    window.removeFromWatchlist = function(symbol) {
        watchlist = watchlist.filter(s => s !== symbol);
        localStorage.setItem('watchlist', JSON.stringify(watchlist));
        renderWatchlist();
    };

    window.setSymbol = function(symbol) {
        elements.symbolInput.value = symbol;
        handleSearch();
    };

    async function loadWatchlistPrices() {
        if (!watchlist.length) return;
        
        try {
            const response = await fetch(`${API_BASE}/stock/compare?symbols=${watchlist.join(',')}`);
            const data = await response.json();
            
            if (data.data?.data) {
                const prices = {};
                data.data.data.forEach(s => {
                    prices[s.symbol] = s;
                });
                
                elements.watchlistItems.innerHTML = watchlist.map(symbol => {
                    const s = prices[symbol];
                    const change = s?.change || 0;
                    const isPositive = change >= 0;
                    
                    return `
                        <div class="watchlist-item" onclick="setSymbol('${symbol}')">
                            <div>
                                <span class="wl-symbol">${symbol}</span>
                                <span class="wl-change ${isPositive ? 'positive' : 'negative'}">
                                    ${isPositive ? '+' : ''}${formatNumber(change)}
                                </span>
                            </div>
                            <span class="wl-price">${formatPrice(s?.current_price)}</span>
                        </div>
                    `;
                }).join('');
            }
        } catch (error) {
            console.error('Failed to load watchlist prices:', error);
        }
    }

    function startAutoRefresh() {
        if (refreshTimer) clearInterval(refreshTimer);
        refreshTimer = setInterval(() => {
            if (currentSymbol) {
                loadPriceHistory(currentSymbol, document.querySelector('.tf-btn.active')?.dataset.period || '1mo');
            }
        }, REFRESH_INTERVAL);
    }

    function hideWelcome() {
        elements.welcomeState.style.display = 'none';
        elements.stockDetail.style.display = 'flex';
    }

    function showLoading() {
        elements.loadingOverlay.classList.add('active');
    }

    function hideLoading() {
        elements.loadingOverlay.classList.remove('active');
    }

    function showError(message) {
        elements.errorMessage.textContent = message;
        elements.errorOverlay.classList.add('active');
    }

    function hideError() {
        elements.errorOverlay.classList.remove('active');
    }

    function formatPrice(value) {
        if (value == null) return 'N/A';
        return '$' + value.toFixed(2);
    }

    function formatNumber(value) {
        if (value == null) return 'N/A';
        return value.toFixed(2);
    }

    function formatCurrency(value) {
        if (value == null) return 'N/A';
        return '$' + value.toFixed(2);
    }

    function formatVolume(value) {
        if (value == null) return 'N/A';
        if (value >= 1e9) return (value / 1e9).toFixed(1) + 'B';
        if (value >= 1e6) return (value / 1e6).toFixed(1) + 'M';
        if (value >= 1e3) return (value / 1e3).toFixed(1) + 'K';
        return value.toString();
    }

    function formatMarketCap(value) {
        if (value == null) return 'N/A';
        if (value >= 1e12) return (value / 1e12).toFixed(1) + 'T';
        if (value >= 1e9) return (value / 1e9).toFixed(1) + 'B';
        if (value >= 1e6) return (value / 1e6).toFixed(1) + 'M';
        return value.toString();
    }

    function formatValue(value) {
        if (value == null) return 'N/A';
        return value.toFixed(2);
    }

    function escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    window.addEventListener('DOMContentLoaded', init);
})();