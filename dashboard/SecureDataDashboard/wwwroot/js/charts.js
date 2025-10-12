/* Chart.js Visualization Manager */
const Charts = {
    instances: {},
    colors: ['#3b82f6', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#f97316',
             '#14b8a6', '#6366f1', '#84cc16', '#e11d48'],

    destroy(id) {
        if (this.instances[id]) {
            this.instances[id].destroy();
            delete this.instances[id];
        }
    },

    createSourceDistribution(canvasId, sourceSummaries) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;
        this.instances[canvasId] = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: sourceSummaries.map(s => s.sourceName),
                datasets: [{
                    data: sourceSummaries.map(s => s.recordCount),
                    backgroundColor: this.colors.slice(0, sourceSummaries.length),
                    borderWidth: 0,
                }],
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'right', labels: { color: '#94a3b8', font: { size: 11 } } },
                },
            },
        });
    },

    createAnomalyChart(canvasId, sourceSummaries) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;
        this.instances[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: sourceSummaries.map(s => s.sourceName),
                datasets: [
                    {
                        label: 'Normal',
                        data: sourceSummaries.map(s => s.metricCount - s.anomalyCount),
                        backgroundColor: '#3b82f6',
                    },
                    {
                        label: 'Anomalies',
                        data: sourceSummaries.map(s => s.anomalyCount),
                        backgroundColor: '#ef4444',
                    },
                ],
            },
            options: {
                responsive: true,
                scales: {
                    x: { stacked: true, ticks: { color: '#94a3b8', font: { size: 10 } }, grid: { color: '#1e293b' } },
                    y: { stacked: true, ticks: { color: '#94a3b8' }, grid: { color: '#1e293b' } },
                },
                plugins: { legend: { labels: { color: '#94a3b8' } } },
            },
        });
    },

    createMetricTrends(canvasId, metricTrends) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx) return;

        // Group by metric name, show top 8
        const byMetric = {};
        metricTrends.forEach(t => {
            if (!byMetric[t.metricName]) byMetric[t.metricName] = [];
            byMetric[t.metricName].push(t);
        });

        const metricNames = Object.keys(byMetric).slice(0, 8);
        const sources = [...new Set(metricTrends.map(t => t.sourceName))];

        const datasets = metricNames.map((metric, i) => ({
            label: metric,
            data: sources.map(src => {
                const entry = metricTrends.find(t => t.metricName === metric && t.sourceName === src);
                return entry ? entry.avgValue : 0;
            }),
            backgroundColor: this.colors[i % this.colors.length],
        }));

        this.instances[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: { labels: sources, datasets },
            options: {
                responsive: true,
                scales: {
                    x: { ticks: { color: '#94a3b8', font: { size: 10 } }, grid: { color: '#1e293b' } },
                    y: { ticks: { color: '#94a3b8' }, grid: { color: '#1e293b' } },
                },
                plugins: { legend: { labels: { color: '#94a3b8', font: { size: 10 } } } },
            },
        });
    },

    createTopAnomalies(canvasId, anomalies) {
        this.destroy(canvasId);
        const ctx = document.getElementById(canvasId);
        if (!ctx || anomalies.length === 0) return;

        const top = anomalies.slice(0, 10);
        this.instances[canvasId] = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: top.map(a => `${a.sourceName}/${a.metricName}`),
                datasets: [{
                    label: 'Anomaly Score',
                    data: top.map(a => a.anomalyScore),
                    backgroundColor: top.map((_, i) => {
                        const t = i / top.length;
                        return `rgba(239, 68, 68, ${1 - t * 0.5})`;
                    }),
                }],
            },
            options: {
                indexAxis: 'y',
                responsive: true,
                scales: {
                    x: { ticks: { color: '#94a3b8' }, grid: { color: '#1e293b' } },
                    y: { ticks: { color: '#94a3b8', font: { size: 10 } }, grid: { display: false } },
                },
                plugins: { legend: { display: false } },
            },
        });
    },
};
