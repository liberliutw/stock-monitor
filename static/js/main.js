// 主要 JavaScript 邏輯

// 全域變數儲存圖表實例
let priceChart = null;

// 分析股票
async function analyzeStock() {
    const stockId = document.getElementById('stockInput').value.trim();
    const stockName = document.getElementById('stockNameInput').value.trim();

    if (!stockId) {
        alert('請輸入股票代號');
        return;
    }

    // 顯示載入動畫
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';

    try {
        // 呼叫 API 獲取完整分析
        const analysisResponse = await fetch(`/api/stock/${stockId}/analysis?stock_name=${encodeURIComponent(stockName)}`);
        const analysisResult = await analysisResponse.json();

        if (!analysisResult.success) {
            throw new Error(analysisResult.error || '獲取資料失敗');
        }

        // 獲取歷史股價資料（近一週）
        const historyResponse = await fetch(`/api/stock/${stockId}/history?period=7d`);
        const historyResult = await historyResponse.json();

        // 顯示結果
        displayResults(analysisResult.data, historyResult.success ? historyResult.data : null);

    } catch (error) {
        alert('分析失敗: ' + error.message);
        console.error('Error:', error);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

// 快速分析
function quickAnalyze(stockId, stockName) {
    document.getElementById('stockInput').value = stockId;
    document.getElementById('stockNameInput').value = stockName;
    analyzeStock();
}

// 顯示結果
function displayResults(data, historyData) {
    // 顯示結果區域
    document.getElementById('results').style.display = 'block';

    // 更新股票標題
    const title = data.stock_name || data.stock_id;
    document.getElementById('stockTitle').textContent = `${title} (${data.stock_id})`;

    // 繪製股價圖表
    if (historyData && historyData.length > 0) {
        drawPriceChart(historyData);
    }

    // 更新最新價格資訊
    if (data.latest_price) {
        const price = data.latest_price;
        document.getElementById('latestPrice').textContent = `$${price.price}`;

        const changeElem = document.getElementById('priceChange');
        const changePercentElem = document.getElementById('priceChangePercent');

        const changeClass = price.change >= 0 ? 'price-up' : 'price-down';
        const changeSign = price.change >= 0 ? '+' : '';

        changeElem.textContent = `${changeSign}${price.change}`;
        changeElem.className = `value ${changeClass}`;

        changePercentElem.textContent = `${changeSign}${price.change_percent}%`;
        changePercentElem.className = `value ${changeClass}`;

        document.getElementById('volume').textContent = formatNumber(price.volume);
    }

    // 更新預測結果
    if (data.prediction) {
        displayPrediction(data.prediction);
    }

    // 顯示準確度統計
    if (data.accuracy_stats) {
        displayAccuracyStats(data.accuracy_stats);
    }

    // 載入預測歷史
    loadPredictionHistory(data.stock_id);

    // 載入產業分析
    loadIndustryAnalysis(data.stock_id);

    // 滾動到結果區域
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
}

// 顯示預測結果
function displayPrediction(prediction) {
    if (prediction.error) {
        document.getElementById('predictionText').textContent = '無法預測';
        document.getElementById('expectedChange').textContent = prediction.error;
        return;
    }

    // 預測文字
    const predictionTextElem = document.getElementById('predictionText');
    predictionTextElem.textContent = prediction.prediction_text || '--';

    // 預期變動 - 明確標示時間範圍
    const expectedChangeElem = document.getElementById('expectedChange');
    const changeSign = prediction.expected_change_next_day >= 0 ? '+' : '';
    const timeHorizonText = prediction.time_horizon_text || '明日預估';

    // 顯示明日預估和一週預估
    let changeText = `${timeHorizonText}: ${changeSign}${prediction.expected_change_next_day}%`;
    if (prediction.expected_change_week !== undefined) {
        const weekSign = prediction.expected_change_week >= 0 ? '+' : '';
        changeText += ` | 一週預估: ${weekSign}${prediction.expected_change_week}%`;
    }
    expectedChangeElem.textContent = changeText;

    // 信心指數
    const confidence = prediction.confidence || 0;
    document.getElementById('confidenceBar').style.width = `${confidence}%`;
    document.getElementById('confidenceText').textContent = `${confidence.toFixed(0)}%`;

    // 建議
    document.getElementById('recommendationText').textContent = prediction.recommendation || '--';

    // 顯示利多利空因素
    displayFactors(prediction.bullish_factors || [], prediction.bearish_factors || []);

    // 分析原因（使用詳細原因）
    displayReasons(prediction.detailed_reasons || prediction.reasons || []);

    // 詳細分析
    if (prediction.details) {
        displayTechnicalAnalysis(prediction.details.technical);
        displayRevenueAnalysis(prediction.details.revenue);
        displayNewsAnalysis(prediction.details.news);
    }
}

// 顯示分析原因
function displayReasons(reasons) {
    const container = document.getElementById('analysisReasons');
    container.innerHTML = '';

    if (!reasons || reasons.length === 0) {
        container.innerHTML = '<p>暫無分析資料</p>';
        return;
    }

    reasons.forEach(reason => {
        const div = document.createElement('div');
        div.className = 'reason-item';
        div.textContent = `• ${reason}`;
        container.appendChild(div);
    });
}

// 顯示技術分析
function displayTechnicalAnalysis(technical) {
    const container = document.getElementById('technicalAnalysis');
    container.innerHTML = '';

    if (!technical) {
        container.innerHTML = '<p>暫無技術分析資料</p>';
        return;
    }

    // 趨勢
    const trendDiv = createAnalysisItem('趨勢', technical.trend, getTrendClass(technical.score));
    container.appendChild(trendDiv);

    // 技術指標
    if (technical.indicators) {
        const indicators = technical.indicators;

        if (indicators.MA5) {
            container.appendChild(createAnalysisItem('MA5', indicators.MA5.toFixed(2)));
        }
        if (indicators.MA20) {
            container.appendChild(createAnalysisItem('MA20', indicators.MA20.toFixed(2)));
        }
        if (indicators.RSI) {
            container.appendChild(createAnalysisItem('RSI', indicators.RSI.toFixed(2)));
        }
        if (indicators.MACD) {
            container.appendChild(createAnalysisItem('MACD', indicators.MACD.toFixed(2)));
        }
    }

    // 技術信號
    if (technical.signals && technical.signals.length > 0) {
        const signalsTitle = document.createElement('h3');
        signalsTitle.textContent = '技術信號';
        signalsTitle.style.marginTop = '15px';
        signalsTitle.style.marginBottom = '10px';
        container.appendChild(signalsTitle);

        technical.signals.forEach(signal => {
            const div = document.createElement('div');
            div.className = 'reason-item';
            div.textContent = `• ${signal}`;
            container.appendChild(div);
        });
    }
}

// 顯示營收分析
function displayRevenueAnalysis(revenue) {
    const container = document.getElementById('revenueAnalysis');
    container.innerHTML = '';

    if (!revenue) {
        container.innerHTML = '<p>暫無營收資料</p>';
        return;
    }

    // 趨勢
    container.appendChild(createAnalysisItem('營收趨勢', revenue.trend, getTrendClass(revenue.average_yoy)));

    // 平均年增率
    if (revenue.average_yoy !== undefined) {
        const yoyClass = revenue.average_yoy > 0 ? 'trend-positive' : 'trend-negative';
        container.appendChild(createAnalysisItem('平均年增率', `${revenue.average_yoy.toFixed(2)}%`, yoyClass));
    }

    // 最新營收
    if (revenue.latest_revenue) {
        container.appendChild(createAnalysisItem('最新營收', formatNumber(revenue.latest_revenue)));
    }
}

// 顯示新聞分析
function displayNewsAnalysis(news) {
    const container = document.getElementById('newsAnalysis');
    const newsList = document.getElementById('newsList');

    container.innerHTML = '';
    newsList.innerHTML = '';

    if (!news) {
        container.innerHTML = '<p>暫無新聞資料</p>';
        return;
    }

    // 整體情緒
    const sentimentClass = getSentimentClass(news.overall_sentiment);
    container.appendChild(createAnalysisItem('整體情緒', news.description, sentimentClass));

    // 情緒統計
    container.appendChild(createAnalysisItem('正面新聞', `${news.positive_count} 則`));
    container.appendChild(createAnalysisItem('負面新聞', `${news.negative_count} 則`));
    container.appendChild(createAnalysisItem('中性新聞', `${news.neutral_count} 則`));

    // 新聞列表
    if (news.news_list && news.news_list.length > 0) {
        news.news_list.forEach(newsItem => {
            const div = document.createElement('div');
            div.className = 'news-item';

            const title = document.createElement('div');
            title.className = 'news-title';
            title.textContent = newsItem.title;

            const meta = document.createElement('div');
            meta.className = 'news-meta';

            const date = document.createElement('span');
            date.textContent = `${newsItem.source} | ${newsItem.date}`;

            const sentiment = document.createElement('span');
            sentiment.className = `sentiment-badge sentiment-${newsItem.sentiment}`;
            sentiment.textContent = getSentimentText(newsItem.sentiment);

            meta.appendChild(date);
            meta.appendChild(sentiment);

            div.appendChild(title);
            div.appendChild(meta);

            newsList.appendChild(div);
        });
    }
}

// 輔助函數：創建分析項目
function createAnalysisItem(label, value, valueClass = '') {
    const div = document.createElement('div');
    div.className = 'analysis-item';

    const labelSpan = document.createElement('span');
    labelSpan.className = 'label';
    labelSpan.textContent = label;

    const valueSpan = document.createElement('span');
    valueSpan.className = `value ${valueClass}`;
    valueSpan.textContent = value;

    div.appendChild(labelSpan);
    div.appendChild(valueSpan);

    return div;
}

// 輔助函數：獲取趨勢樣式
function getTrendClass(score) {
    if (score > 0.2) return 'trend-positive';
    if (score < -0.2) return 'trend-negative';
    return 'trend-neutral';
}

// 輔助函數：獲取情緒樣式
function getSentimentClass(sentiment) {
    if (sentiment === 'positive') return 'trend-positive';
    if (sentiment === 'negative') return 'trend-negative';
    return 'trend-neutral';
}

// 輔助函數：獲取情緒文字
function getSentimentText(sentiment) {
    const map = {
        'positive': '正面',
        'negative': '負面',
        'neutral': '中性'
    };
    return map[sentiment] || sentiment;
}

// 輔助函數：格式化數字
function formatNumber(num) {
    if (num >= 1000000000) {
        return (num / 1000000000).toFixed(2) + 'B';
    } else if (num >= 1000000) {
        return (num / 1000000).toFixed(2) + 'M';
    } else if (num >= 1000) {
        return (num / 1000).toFixed(2) + 'K';
    }
    return num.toString();
}

// 繪製股價走勢圖（K線圖）
function drawPriceChart(data) {
    const ctx = document.getElementById('priceChart').getContext('2d');

    // 如果已有圖表，先銷毀
    if (priceChart) {
        priceChart.destroy();
    }

    // 準備圖表資料
    const labels = data.map(d => d.Date);
    const closePrices = data.map(d => d.Close);
    const highPrices = data.map(d => d.High);
    const lowPrices = data.map(d => d.Low);
    const openPrices = data.map(d => d.Open);

    // 建立圖表
    priceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: '收盤價',
                data: closePrices,
                borderColor: '#667eea',
                backgroundColor: 'rgba(102, 126, 234, 0.1)',
                borderWidth: 2,
                tension: 0.1,
                fill: true,
                pointRadius: 4,
                pointBackgroundColor: '#667eea'
            }, {
                label: '最高價',
                data: highPrices,
                borderColor: '#e74c3c',
                borderWidth: 1,
                borderDash: [5, 5],
                fill: false,
                pointRadius: 0
            }, {
                label: '最低價',
                data: lowPrices,
                borderColor: '#27ae60',
                borderWidth: 1,
                borderDash: [5, 5],
                fill: false,
                pointRadius: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: '近期股價走勢',
                    font: { size: 16, weight: 'bold' }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    callbacks: {
                        afterLabel: function(context) {
                            const index = context.dataIndex;
                            if (index < openPrices.length) {
                                const open = openPrices[index];
                                const close = closePrices[index];
                                const change = close - open;
                                const changePercent = (change / open) * 100;
                                const changeText = change >= 0 ? '+' : '';
                                return '開盤: $' + open.toFixed(2) + '\n漲跌: ' + changeText + change.toFixed(2) + ' (' + changeText + changePercent.toFixed(2) + '%)';
                            }
                            return '';
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: '日期'
                    },
                    grid: {
                        display: false
                    }
                },
                y: {
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: '股價 (NTD)'
                    },
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    },
                    grid: {
                        color: 'rgba(0, 0, 0, 0.05)'
                    }
                }
            }
        }
    });
}

// 顯示利多利空因素
function displayFactors(bullishFactors, bearishFactors) {
    // 顯示利多因素
    const bullishContainer = document.getElementById('bullishFactors');
    bullishContainer.innerHTML = '';

    if (!bullishFactors || bullishFactors.length === 0) {
        bullishContainer.innerHTML = '<div class="factor-item">目前無明顯利多因素</div>';
    } else {
        bullishFactors.forEach(factor => {
            const div = document.createElement('div');
            div.className = 'factor-item';

            // 檢查是否為對象（包含鏈接）還是字串
            if (typeof factor === 'object' && factor !== null) {
                const text = `✓ ${factor.text}`;

                if (factor.url && factor.url !== '#' && factor.url !== null) {
                    // 有鏈接，建立可點擊的元素
                    div.innerHTML = `
                        ${text}
                        <div class="factor-source">
                            <a href="${factor.url}" target="_blank" rel="noopener noreferrer">
                                📎 ${factor.source || '查看來源'}
                            </a>
                            ${factor.date ? `<span class="factor-date">${factor.date}</span>` : ''}
                        </div>
                    `;
                } else {
                    // 無鏈接
                    div.innerHTML = `
                        ${text}
                        ${factor.source ? `<div class="factor-source-text">來源: ${factor.source}</div>` : ''}
                    `;
                }
            } else {
                // 舊格式（純字串）
                div.textContent = `✓ ${factor}`;
            }

            bullishContainer.appendChild(div);
        });
    }

    // 顯示利空因素
    const bearishContainer = document.getElementById('bearishFactors');
    bearishContainer.innerHTML = '';

    if (!bearishFactors || bearishFactors.length === 0) {
        bearishContainer.innerHTML = '<div class="factor-item">目前無明顯利空因素</div>';
    } else {
        bearishFactors.forEach(factor => {
            const div = document.createElement('div');
            div.className = 'factor-item';

            // 檢查是否為對象（包含鏈接）還是字串
            if (typeof factor === 'object' && factor !== null) {
                const text = `✗ ${factor.text}`;

                if (factor.url && factor.url !== '#' && factor.url !== null) {
                    // 有鏈接，建立可點擊的元素
                    div.innerHTML = `
                        ${text}
                        <div class="factor-source">
                            <a href="${factor.url}" target="_blank" rel="noopener noreferrer">
                                📎 ${factor.source || '查看來源'}
                            </a>
                            ${factor.date ? `<span class="factor-date">${factor.date}</span>` : ''}
                        </div>
                    `;
                } else {
                    // 無鏈接
                    div.innerHTML = `
                        ${text}
                        ${factor.source ? `<div class="factor-source-text">來源: ${factor.source}</div>` : ''}
                    `;
                }
            } else {
                // 舊格式（純字串）
                div.textContent = `✗ ${factor}`;
            }

            bearishContainer.appendChild(div);
        });
    }
}

// 顯示準確度統計
function displayAccuracyStats(stats) {
    const accuracyCard = document.getElementById('accuracyCard');
    const container = document.getElementById('accuracyStats');

    if (!stats) {
        accuracyCard.style.display = 'none';
        return;
    }

    accuracyCard.style.display = 'block';
    container.innerHTML = '';

    const html = `
        <div class="accuracy-stats">
            <div class="accuracy-item">
                <div class="accuracy-label">總預測次數</div>
                <div class="accuracy-value">${stats.total_predictions}</div>
            </div>
            <div class="accuracy-item">
                <div class="accuracy-label">正確次數</div>
                <div class="accuracy-value">${stats.correct_predictions}</div>
            </div>
            <div class="accuracy-item">
                <div class="accuracy-label">準確率</div>
                <div class="accuracy-value ${getAccuracyClass(stats.accuracy_rate)}">${stats.accuracy_rate}%</div>
            </div>
            <div class="accuracy-item">
                <div class="accuracy-label">平均信心指數</div>
                <div class="accuracy-value">${stats.avg_confidence}%</div>
            </div>
        </div>
    `;

    container.innerHTML = html;
}

// 載入預測歷史
async function loadPredictionHistory(stockId) {
    try {
        const response = await fetch(`/api/stock/${stockId}/predictions/history?limit=10`);
        const result = await response.json();

        if (result.success && result.data && result.data.length > 0) {
            displayPredictionHistory(result.data);
        } else {
            document.getElementById('historyCard').style.display = 'none';
        }
    } catch (error) {
        console.error('載入預測歷史失敗:', error);
        document.getElementById('historyCard').style.display = 'none';
    }
}

// 顯示預測歷史
function displayPredictionHistory(history) {
    const historyCard = document.getElementById('historyCard');
    const container = document.getElementById('predictionHistory');

    historyCard.style.display = 'block';
    container.innerHTML = '';

    const table = document.createElement('table');
    table.className = 'history-table';

    table.innerHTML = `
        <thead>
            <tr>
                <th>預測日期</th>
                <th>時間範圍</th>
                <th>預測結果</th>
                <th>預期變動</th>
                <th>信心指數</th>
                <th>實際變動</th>
                <th>是否正確</th>
            </tr>
        </thead>
        <tbody>
            ${history.map(record => `
                <tr>
                    <td>${formatDate(record.prediction_date)}</td>
                    <td><span class="time-horizon-badge">明日</span></td>
                    <td><span class="prediction-badge prediction-${record.prediction}">${getPredictionText(record.prediction)}</span></td>
                    <td>${record.expected_change ? (record.expected_change > 0 ? '+' : '') + record.expected_change.toFixed(2) + '%' : '--'}</td>
                    <td>${record.confidence ? record.confidence.toFixed(2) + '%' : '--'}</td>
                    <td class="${record.actual_change !== null ? (record.actual_change > 0 ? 'trend-positive' : 'trend-negative') : ''}">
                        ${record.actual_change !== null ? (record.actual_change > 0 ? '+' : '') + record.actual_change.toFixed(2) + '%' : '待驗證'}
                    </td>
                    <td>
                        ${record.is_correct !== null ?
                            (record.is_correct ? '<span class="correct-badge">✓ 正確</span>' : '<span class="incorrect-badge">✗ 錯誤</span>')
                            : '--'}
                    </td>
                </tr>
            `).join('')}
        </tbody>
    `;

    container.appendChild(table);
}

// 輔助函數：獲取準確率樣式
function getAccuracyClass(rate) {
    if (rate >= 70) return 'high';
    if (rate >= 50) return 'medium';
    return 'low';
}

// 輔助函數：獲取預測文字
function getPredictionText(prediction) {
    const map = {
        'up': '上漲',
        'down': '下跌',
        'neutral': '持平'
    };
    return map[prediction] || prediction;
}

// 輔助函數：格式化日期
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-TW', { year: 'numeric', month: '2-digit', day: '2-digit' });
}

// 載入產業分析
async function loadIndustryAnalysis(stockId) {
    try {
        const response = await fetch(`/api/stock/${stockId}/industry`);
        const result = await response.json();

        if (result.success && result.data) {
            displayIndustryAnalysis(result.data);
        }
    } catch (error) {
        console.error('載入產業分析失敗:', error);
    }
}

// 顯示產業分析
function displayIndustryAnalysis(data) {
    const container = document.getElementById('industryAnalysis');
    const peerContainer = document.getElementById('peerComparison');

    // 產業基本資訊
    container.innerHTML = `
        <div class="industry-info">
            <div class="industry-header">
                <h3>產業: ${data.industry}</h3>
                <span class="industry-trend trend-${data.industry_trend === '上漲' ? 'positive' : (data.industry_trend === '下跌' ? 'negative' : 'neutral')}">
                    產業趨勢: ${data.industry_trend} (${data.avg_change > 0 ? '+' : ''}${data.avg_change}%)
                </span>
            </div>
            <div class="industry-description">
                <p><strong>產業說明:</strong> ${data.description}</p>
            </div>
            <div class="industry-details">
                <div class="detail-item">
                    <strong>主要區域:</strong>
                    <div class="region-tags">
                        ${data.regions.map(region => `<span class="region-tag">${region}</span>`).join('')}
                    </div>
                </div>
                <div class="detail-item">
                    <strong>關鍵字:</strong>
                    <div class="keyword-tags">
                        ${data.keywords.map(keyword => `<span class="keyword-tag">${keyword}</span>`).join('')}
                    </div>
                </div>
                <div class="detail-item outlook">
                    <strong>產業前景:</strong>
                    <p>${data.outlook}</p>
                </div>
                <div class="detail-item">
                    <strong>📦 產線狀態:</strong>
                    <p>${data.production_status || '暫無產線狀態資訊'}</p>
                </div>
                <div class="detail-item">
                    <strong>🚀 未來趨勢:</strong>
                    <p>${data.future_trend || '暫無未來趨勢資訊'}</p>
                </div>
                <div class="detail-item">
                    <strong>🏭 產能擴充:</strong>
                    <p>${data.capacity_expansion || '暫無產能擴充資訊'}</p>
                </div>
                ${data.industry_sources && data.industry_sources.length > 0 ? `
                <div class="detail-item">
                    <strong>📚 產業資訊來源:</strong>
                    <div class="industry-sources">
                        ${data.industry_sources.map(source => `
                            <a href="${source.url}" target="_blank" rel="noopener noreferrer" class="source-link">
                                ${source.name} ↗
                            </a>
                        `).join(' | ')}
                    </div>
                </div>
                ` : ''}
            </div>
        </div>
    `;

    // 競爭者分析
    let competitorHTML = '';
    if (data.competitors && data.competitors.length > 0) {
        competitorHTML = `
            <div class="competitors-section">
                <h3>🏆 主要競爭者分析</h3>
                <div class="competitors-grid">
                    ${data.competitors.map(comp => `
                        <div class="competitor-card ${comp.stock_id ? 'highlight' : ''}">
                            <h4>${comp.name}</h4>
                            <div class="competitor-info">
                                <p><strong>定位:</strong> ${comp.position}</p>
                                <p><strong>市占率:</strong> ${comp.market_share}</p>
                                <p><strong>優勢:</strong> ${comp.strength}</p>
                                ${comp.focus ? `<p><strong>發展重點:</strong> ${comp.focus}</p>` : ''}
                                ${comp.threat ? `<p class="threat"><strong>挑戰:</strong> ${comp.threat}</p>` : ''}
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }

    // 市場分析
    let marketHTML = '';
    if (data.market_analysis && Object.keys(data.market_analysis).length > 0) {
        const ma = data.market_analysis;
        marketHTML = `
            <div class="market-analysis-section">
                <h3>📊 市場規模與成長</h3>
                <div class="market-stats">
                    ${ma.global_market_size ? `<p><strong>全球市場規模:</strong> ${ma.global_market_size}</p>` : ''}
                    ${ma.growth_rate ? `<p><strong>成長率:</strong> ${ma.growth_rate}</p>` : ''}
                    ${ma.trend_shift ? `<p><strong>趨勢變化:</strong> ${ma.trend_shift}</p>` : ''}
                    ${ma.regional_growth ? `<p><strong>區域成長:</strong> ${ma.regional_growth}</p>` : ''}
                </div>
            </div>
        `;
    }

    // 銷售前景
    let salesHTML = '';
    if (data.sales_outlook && Object.keys(data.sales_outlook).length > 0) {
        const so = data.sales_outlook;
        salesHTML = `
            <div class="sales-outlook-section">
                <h3>📈 銷售前景</h3>
                ${so.short_term ? `<div class="outlook-item"><strong>短期:</strong> ${so.short_term}</div>` : ''}
                ${so.mid_term ? `<div class="outlook-item"><strong>中期:</strong> ${so.mid_term}</div>` : ''}
                ${so.long_term ? `<div class="outlook-item"><strong>長期:</strong> ${so.long_term}</div>` : ''}
                ${so.challenges ? `<div class="outlook-item challenges"><strong>挑戰:</strong> ${so.challenges}</div>` : ''}
            </div>
        `;
    }

    // 未來科技發展
    let techHTML = '';
    if (data.technology_development && Object.keys(data.technology_development).length > 0) {
        const td = data.technology_development;
        techHTML = `
            <div class="tech-development-section">
                <h3>🚀 未來科技發展</h3>
                <div class="tech-items">
                    ${Object.entries(td).map(([key, value]) => `
                        <div class="tech-item">
                            <strong>${formatTechKey(key)}:</strong>
                            <p>${value}</p>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }

    // 同業比較
    let peersHTML = '';
    if (data.similar_companies && data.similar_companies.length > 0) {
        peersHTML = `
            <h3>同業比較 (共 ${data.total_peers} 家公司)</h3>
            <table class="peers-table">
                <thead>
                    <tr>
                        <th>公司代號</th>
                        <th>公司名稱</th>
                        <th>股價</th>
                        <th>漲跌幅</th>
                        <th>市值</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.similar_companies.map(peer => `
                        <tr>
                            <td>${peer.stock_id}</td>
                            <td>${peer.name}</td>
                            <td>$${peer.price}</td>
                            <td class="${peer.change_percent >= 0 ? 'trend-positive' : 'trend-negative'}">
                                ${peer.change_percent >= 0 ? '+' : ''}${peer.change_percent}%
                            </td>
                            <td>${formatMarketCap(peer.market_cap)}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    }

    // 產品競品分析（僅安全監控產業）
    let productAnalysisHTML = '';
    if (data.product_analysis && Object.keys(data.product_analysis).length > 0) {
        // 從輸入框獲取當前查詢的股票代號
        const currentStockId = document.getElementById('stockInput').value;
        productAnalysisHTML = generateProductAnalysisHTML(data.product_analysis, currentStockId);
    }

    peerContainer.innerHTML = competitorHTML + productAnalysisHTML + marketHTML + salesHTML + techHTML + peersHTML || '<p>暫無產業詳細資料</p>';

    // 添加點擊事件處理
    if (data.product_analysis) {
        attachProductAnalysisHandlers();
    }
}

// 生成產品競品分析 HTML
function generateProductAnalysisHTML(productAnalysis, stockId) {
    let html = '<div class="product-analysis-section">';
    html += '<h2>🎯 產品競品分析</h2>';

    // 顯示更新資訊和市場動態
    if (productAnalysis.last_updated || productAnalysis.market_momentum) {
        html += '<div class="product-analysis-meta">';
        if (productAnalysis.last_updated) {
            html += `<span class="update-time">🔄 更新時間: ${productAnalysis.last_updated}</span>`;
        }
        if (productAnalysis.market_momentum) {
            const momentumClass = productAnalysis.market_momentum === '強勢' ? 'momentum-strong' : 'momentum-weak';
            html += `<span class="market-momentum ${momentumClass}">📊 市場動能: ${productAnalysis.market_momentum}</span>`;
        }
        if (productAnalysis.active_competitors) {
            html += `<span class="active-competitors">🏢 活躍競爭者: ${productAnalysis.active_competitors} 家</span>`;
        }
        html += '</div>';
    }

    html += '<div class="product-categories-container">';

    // IP 攝影機分析（可展開）
    if (productAnalysis.ip_cameras) {
        html += `
            <div class="collapsible-category">
                <h3 class="category-header clickable" data-category="camera">
                    <span class="toggle-icon">▶</span>
                    📷 IP 網路攝影機競品分析
                </h3>
                <div class="category-content hidden" id="camera-content">
                    ${generateIPCameraSectionContent(productAnalysis.ip_cameras, stockId)}
                </div>
            </div>
        `;
    }

    // NVR 錄像機分析（可展開）
    if (productAnalysis.nvr_recorders) {
        html += `
            <div class="collapsible-category">
                <h3 class="category-header clickable" data-category="nvr">
                    <span class="toggle-icon">▶</span>
                    💾 NVR 網路錄像機競品分析
                </h3>
                <div class="category-content hidden" id="nvr-content">
                    ${generateNVRSectionContent(productAnalysis.nvr_recorders, stockId)}
                </div>
            </div>
        `;
    }

    html += '</div>';

    // 市場定位分析
    if (productAnalysis.market_differentiation) {
        html += generateMarketDifferentiationSection(productAnalysis.market_differentiation);
    }

    html += '</div>';
    return html;
}

// 生成 IP Camera 競品分析內容
function generateIPCameraSectionContent(ipCameras, stockId) {
    let html = '<div class="products-grid">';

    ipCameras.products.forEach((product, index) => {
        const isVivotek = product.stock_id === stockId;
        const cardClass = isVivotek ? 'product-card vivotek-card clickable' : 'product-card clickable';

        html += `
            <div class="${cardClass}" data-company="${product.company}" data-type="ipcamera" data-index="${index}">
                <h4>${product.company} ${isVivotek ? '⭐' : ''}</h4>
                ${product.product_lines ? `
                    <div class="product-summary">
                        <p class="product-hint">點擊查看產品線詳細資訊 👇</p>
                        ${Object.keys(product.product_lines).length} 個產品系列
                    </div>
                ` : ''}
                <div class="product-details hidden" id="ipcamera-${index}">
                    <!-- 產品詳細資訊將在點擊時顯示 -->
                </div>
            </div>
        `;
    });

    html += '</div>';

    // 比較總結
    if (ipCameras.comparison_summary) {
        html += generateComparisonSummary(ipCameras.comparison_summary, 'IP 攝影機');
    }

    return html;
}

// 生成 NVR 競品分析內容
function generateNVRSectionContent(nvrRecorders, stockId) {
    let html = '<div class="products-grid">';

    nvrRecorders.products.forEach((product, index) => {
        const isVivotek = product.stock_id === stockId;
        const cardClass = isVivotek ? 'product-card vivotek-card clickable' : 'product-card clickable';

        html += `
            <div class="${cardClass}" data-company="${product.company}" data-type="nvr" data-index="${index}">
                <h4>${product.company} ${isVivotek ? '⭐' : ''}</h4>
                ${product.product_lines ? `
                    <div class="product-summary">
                        <p class="product-hint">點擊查看產品線詳細資訊 👇</p>
                        ${Object.keys(product.product_lines).length} 個產品系列
                    </div>
                ` : ''}
                <div class="product-details hidden" id="nvr-${index}">
                    <!-- 產品詳細資訊將在點擊時顯示 -->
                </div>
            </div>
        `;
    });

    html += '</div>';

    // 比較總結
    if (nvrRecorders.comparison_summary) {
        html += generateComparisonSummary(nvrRecorders.comparison_summary, 'NVR 錄像機');
    }

    return html;
}

// 生成比較總結
function generateComparisonSummary(summary, productType) {
    let html = `
        <div class="comparison-summary">
            <h4>📊 ${productType}綜合比較</h4>
            <div class="comparison-grid">
    `;

    Object.entries(summary).forEach(([key, value]) => {
        if (Array.isArray(value)) {
            html += `
                <div class="comparison-item">
                    <strong>${formatComparisonKey(key)}:</strong>
                    <ul>
                        ${value.map(item => `<li>${item}</li>`).join('')}
                    </ul>
                </div>
            `;
        } else {
            html += `
                <div class="comparison-item">
                    <strong>${formatComparisonKey(key)}:</strong>
                    <span>${value}</span>
                </div>
            `;
        }
    });

    html += '</div></div>';
    return html;
}

// 生成市場定位分析
function generateMarketDifferentiationSection(marketDiff) {
    let html = `
        <div class="market-differentiation">
            <h3>🌍 市場定位與戰場分析</h3>
            <div class="market-info">
                <p><strong>Vivotek 市場定位:</strong> ${marketDiff.vivotek_positioning}</p>
            </div>
    `;

    if (marketDiff.key_battleground) {
        html += '<div class="battleground"><h4>主要競爭市場:</h4><ul>';
        Object.entries(marketDiff.key_battleground).forEach(([region, desc]) => {
            html += `<li><strong>${formatRegion(region)}:</strong> ${desc}</li>`;
        });
        html += '</ul></div>';
    }

    if (marketDiff.future_trend) {
        html += `
            <div class="future-trends">
                <h4>🚀 未來趨勢:</h4>
                <ul>
                    ${marketDiff.future_trend.map(trend => `<li>${trend}</li>`).join('')}
                </ul>
            </div>
        `;
    }

    html += '</div>';
    return html;
}

// 添加產品分析點擊事件處理
function attachProductAnalysisHandlers() {
    // 處理分類標題的展開/收合
    const categoryHeaders = document.querySelectorAll('.category-header.clickable');

    categoryHeaders.forEach(header => {
        header.addEventListener('click', function(e) {
            e.stopPropagation();
            const category = this.dataset.category;
            const contentDiv = document.getElementById(`${category}-content`);
            const toggleIcon = this.querySelector('.toggle-icon');

            if (contentDiv.classList.contains('hidden')) {
                contentDiv.classList.remove('hidden');
                toggleIcon.textContent = '▼';
                this.classList.add('expanded');
            } else {
                contentDiv.classList.add('hidden');
                toggleIcon.textContent = '▶';
                this.classList.remove('expanded');
            }
        });
    });

    // 獲取所有產品卡片
    const productCards = document.querySelectorAll('.product-card.clickable');

    productCards.forEach(card => {
        card.addEventListener('click', function(e) {
            e.stopPropagation();
            const type = this.dataset.type;
            const index = this.dataset.index;
            const company = this.dataset.company;
            const detailsDiv = this.querySelector('.product-details');

            // 切換顯示/隱藏
            if (detailsDiv.classList.contains('hidden')) {
                // 載入並顯示產品詳細資訊
                loadProductDetails(type, index, company, detailsDiv);
                detailsDiv.classList.remove('hidden');
                this.classList.add('expanded');
            } else {
                detailsDiv.classList.add('hidden');
                this.classList.remove('expanded');
            }
        });
    });
}

// 載入產品詳細資訊
async function loadProductDetails(type, index, company, container) {
    try {
        // 從當前頁面的產業分析數據中獲取詳細資訊
        const stockId = document.getElementById('stockInput').value;
        const response = await fetch(`/api/stock/${stockId}/industry`);
        const result = await response.json();

        if (result.success && result.data.product_analysis) {
            const productData = type === 'ipcamera'
                ? result.data.product_analysis.ip_cameras.products[index]
                : result.data.product_analysis.nvr_recorders.products[index];

            // 生成詳細產品資訊 HTML
            container.innerHTML = generateProductDetailsHTML(productData, type);
        }
    } catch (error) {
        console.error('載入產品詳細資訊失敗:', error);
        container.innerHTML = '<p class="error">載入失敗，請稍後再試</p>';
    }
}

// 生成產品詳細資訊 HTML
function generateProductDetailsHTML(productData, type) {
    let html = '<div class="product-detail-content">';

    if (productData.product_lines) {
        html += '<h5>產品系列 (依定位排序):</h5>';

        // 定義產品定位順序（從低到高）
        const tierOrder = {
            'entry': 1,
            'basic': 1,
            'smb': 2,
            'mid_range': 3,
            'professional': 3,
            'enterprise': 4,
            'high_end': 4,
            'flagship': 5,
            'premium': 5,
            'cloud_solution': 6,
            'vms_software': 6
        };

        // 定義產品分類標籤
        const tierLabels = {
            'entry': { text: '入門級', class: 'tier-entry', icon: '🔹' },
            'basic': { text: '基礎級', class: 'tier-entry', icon: '🔹' },
            'smb': { text: '中小企業', class: 'tier-smb', icon: '🔸' },
            'mid_range': { text: '中階', class: 'tier-mid', icon: '🔶' },
            'professional': { text: '專業級', class: 'tier-mid', icon: '🔶' },
            'enterprise': { text: '企業級', class: 'tier-enterprise', icon: '💎' },
            'high_end': { text: '高階', class: 'tier-enterprise', icon: '💎' },
            'flagship': { text: '旗艦級', class: 'tier-flagship', icon: '⭐' },
            'premium': { text: '頂級', class: 'tier-flagship', icon: '⭐' },
            'cloud_solution': { text: '雲端方案', class: 'tier-cloud', icon: '☁️' },
            'vms_software': { text: 'VMS軟體', class: 'tier-software', icon: '💻' }
        };

        // 按定位排序產品線
        const sortedLines = Object.entries(productData.product_lines).sort((a, b) => {
            return (tierOrder[a[0]] || 999) - (tierOrder[b[0]] || 999);
        });

        sortedLines.forEach(([key, line]) => {
            const tierInfo = tierLabels[key] || { text: formatProductLineKey(key), class: 'tier-default', icon: '📦' };

            html += `
                <div class="product-line">
                    <div class="product-line-header">
                        <span class="tier-badge ${tierInfo.class}">${tierInfo.icon} ${tierInfo.text}</span>
                        <h6>${line.series || line.product || formatProductLineKey(key)}</h6>
                    </div>
                    <div class="product-line-specs">
            `;

            // 規格資訊
            const specs = [];
            if (line.resolution) specs.push({ label: '解析度', value: line.resolution });
            if (line.channels) specs.push({ label: '路數', value: line.channels });
            if (line.storage) specs.push({ label: '儲存', value: line.storage });

            if (specs.length > 0) {
                html += '<div class="specs-row">';
                specs.forEach(spec => {
                    html += `<span class="spec-item"><strong>${spec.label}:</strong> ${spec.value}</span>`;
                });
                html += '</div>';
            }

            // 功能特色
            if (line.features && Array.isArray(line.features)) {
                html += `<div class="features-section">
                    <strong>🎯 功能特色:</strong>
                    <ul class="features-list">
                        ${line.features.map(f => `<li>${f}</li>`).join('')}
                    </ul>
                </div>`;
            }

            // 價格與市場
            if (line.price_range || line.pricing_model) {
                html += `<p class="price-info"><strong>💰 價格:</strong> ${line.price_range || line.pricing_model}</p>`;
            }
            if (line.target_market) {
                html += `<p class="target-market"><strong>🎯 目標市場:</strong> ${line.target_market}</p>`;
            }

            // 競爭優勢
            if (line.competitive_edge) {
                html += `<p class="competitive-edge"><strong>✨ 競爭優勢:</strong> ${line.competitive_edge}</p>`;
            }

            // 其他資訊
            if (line.licensing) html += `<p><strong>📜 授權:</strong> ${line.licensing}</p>`;
            if (line.deployment) html += `<p><strong>🚀 部署:</strong> ${line.deployment}</p>`;

            html += '</div></div>';
        });
    }

    if (productData.strength) {
        html += `<div class="strength-section"><strong>✅ 整體優勢:</strong> ${productData.strength}</div>`;
    }

    if (productData.weakness) {
        html += `<div class="weakness-section"><strong>⚠️ 弱點:</strong> ${productData.weakness}</div>`;
    }

    if (productData.market_position) {
        html += `<div class="market-position"><strong>📍 市場定位:</strong> ${productData.market_position}</div>`;
    }

    html += '</div>';
    return html;
}

// 格式化比較關鍵字
function formatComparisonKey(key) {
    const keyMap = {
        'price_positioning': '價格定位',
        'quality_perception': '品質認知',
        'ai_capability': 'AI能力',
        'compliance': '合規性',
        'vivotek_advantage': 'Vivotek優勢',
        'vivotek_challenge': 'Vivotek挑戰',
        'ease_of_use': '易用性',
        'ai_features': 'AI功能',
        'reliability': '可靠性'
    };
    return keyMap[key] || key;
}

// 格式化區域名稱
function formatRegion(region) {
    const regionMap = {
        'europe': '歐洲',
        'north_america': '北美',
        'asia_pacific': '亞太',
        'middle_east': '中東'
    };
    return regionMap[region] || region;
}

// 格式化產品線關鍵字
function formatProductLineKey(key) {
    const keyMap = {
        'flagship': '旗艦系列',
        'mid_range': '中階系列',
        'cloud_solution': '雲端方案',
        'enterprise': '企業級',
        'smb': '中小企業',
        'vms_software': 'VMS軟體'
    };
    return keyMap[key] || key;
}

// 格式化技術關鍵字
function formatTechKey(key) {
    const keyMap = {
        'ai_integration': 'AI整合',
        'image_quality': '影像品質',
        'connectivity': '連接技術',
        'cloud_vms': '雲端VMS',
        'cybersecurity': '資訊安全',
        'edge_computing': '邊緣運算',
        'integration': '系統整合'
    };
    return keyMap[key] || key;
}

// 格式化市值
function formatMarketCap(value) {
    if (!value || value === 0) return 'N/A';
    if (value >= 1e12) return (value / 1e12).toFixed(2) + '兆';
    if (value >= 1e9) return (value / 1e9).toFixed(2) + '十億';
    if (value >= 1e8) return (value / 1e8).toFixed(2) + '億';
    return value.toString();
}

// Enter 鍵觸發搜尋
document.getElementById('stockInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        analyzeStock();
    }
});

document.getElementById('stockNameInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        analyzeStock();
    }
});
