/* Dashboard Application */
const App = {
    currentPage: 1,
    pageSize: 20,
    currentSource: '',
    currentMetric: '',
    anomaliesOnly: false,

    async init() {
        if (Auth.isAuthenticated()) {
            this.showDashboard();
            await this.loadDashboard();
        } else {
            this.showLogin();
        }
    },

    showLogin() {
        document.getElementById('login-page').style.display = 'flex';
        document.getElementById('dashboard').style.display = 'none';
    },

    showDashboard() {
        document.getElementById('login-page').style.display = 'none';
        document.getElementById('dashboard').style.display = 'block';

        const user = Auth.getUser();
        document.getElementById('user-display').textContent = user.username;
        const badge = document.getElementById('role-badge');
        badge.textContent = user.role;
        badge.className = `role-badge role-${user.role}`;

        // Hide admin tab for non-admins
        const adminTab = document.getElementById('tab-admin');
        if (adminTab) adminTab.style.display = Auth.isAdmin() ? '' : 'none';

        // Hide export button for viewers
        const exportBtn = document.getElementById('btn-export');
        if (exportBtn) exportBtn.style.display = Auth.isAnalyst() ? '' : 'none';

        this.switchTab('overview');
    },

    async handleLogin(e) {
        e.preventDefault();
        const username = document.getElementById('login-username').value;
        const password = document.getElementById('login-password').value;
        const errEl = document.getElementById('login-error');
        errEl.textContent = '';

        try {
            await Auth.login(username, password);
            this.showDashboard();
            await this.loadDashboard();
        } catch (err) {
            errEl.textContent = err.message;
        }
    },

    switchTab(tabName) {
        document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

        const tab = document.querySelector(`[data-tab="${tabName}"]`);
        const pane = document.getElementById(`pane-${tabName}`);
        if (tab) tab.classList.add('active');
        if (pane) pane.classList.add('active');

        if (tabName === 'overview') this.loadDashboard();
        if (tabName === 'data') this.loadDataTable();
        if (tabName === 'admin') this.loadAdmin();
    },

    async loadDashboard() {
        try {
            const res = await Auth.fetchAuth('/api/dashboard/summary');
            if (!res.ok) return;
            const metrics = await res.json();

            document.getElementById('kpi-records').textContent = metrics.totalRecords.toLocaleString();
            document.getElementById('kpi-sources').textContent = metrics.totalSources;
            document.getElementById('kpi-anomalies').textContent = metrics.anomalyCount;
            document.getElementById('kpi-rate').textContent = metrics.anomalyRate.toFixed(1) + '%';

            Charts.createSourceDistribution('chart-sources', metrics.sourceSummaries);
            Charts.createAnomalyChart('chart-anomalies', metrics.sourceSummaries);
            Charts.createMetricTrends('chart-trends', metrics.metricTrends);
            Charts.createTopAnomalies('chart-top-anomalies', metrics.topAnomalies);
        } catch (err) {
            console.error('Failed to load dashboard:', err);
        }
    },

    async loadDataTable() {
        const tbody = document.getElementById('data-tbody');
        tbody.innerHTML = '<tr><td colspan="8" class="loading"><div class="spinner"></div></td></tr>';

        try {
            // Load source filter options
            const srcRes = await Auth.fetchAuth('/api/data/sources');
            if (srcRes.ok) {
                const sources = await srcRes.json();
                const sel = document.getElementById('filter-source');
                if (sel.options.length <= 1) {
                    sources.forEach(s => {
                        const opt = document.createElement('option');
                        opt.value = s;
                        opt.textContent = s;
                        sel.appendChild(opt);
                    });
                }
            }

            const params = new URLSearchParams({
                page: this.currentPage,
                pageSize: this.pageSize,
            });
            if (this.currentSource) params.set('source', this.currentSource);
            if (this.currentMetric) params.set('metric', this.currentMetric);
            if (this.anomaliesOnly) params.set('anomaliesOnly', 'true');

            const res = await Auth.fetchAuth(`/api/data?${params}`);
            if (!res.ok) return;
            const result = await res.json();

            tbody.innerHTML = '';
            if (result.data.length === 0) {
                tbody.innerHTML = '<tr><td colspan="8" style="text-align:center;color:var(--text-dim);">No data found</td></tr>';
                return;
            }

            result.data.forEach(row => {
                const tr = document.createElement('tr');
                if (row.isAnomaly) tr.className = 'anomaly-row';
                tr.innerHTML = `
                    <td>${row.sourceName}</td>
                    <td>${row.category || '-'}</td>
                    <td>${row.metricName}</td>
                    <td>${row.metricValue.toFixed(2)}</td>
                    <td>${row.recordCount}</td>
                    <td>${row.avgValue?.toFixed(2) ?? '-'}</td>
                    <td>${row.isAnomaly ? '<span style="color:var(--danger)">Yes</span>' : 'No'}</td>
                    <td>${row.anomalyScore?.toFixed(4) ?? '-'}</td>
                `;
                tbody.appendChild(tr);
            });

            // Pagination
            document.getElementById('page-info').textContent =
                `Page ${result.page} of ${result.totalPages} (${result.totalCount} total)`;
            document.getElementById('btn-prev').disabled = result.page <= 1;
            document.getElementById('btn-next').disabled = result.page >= result.totalPages;
        } catch (err) {
            tbody.innerHTML = `<tr><td colspan="8" class="error-msg">Error loading data</td></tr>`;
        }
    },

    changePage(delta) {
        this.currentPage += delta;
        if (this.currentPage < 1) this.currentPage = 1;
        this.loadDataTable();
    },

    applyFilters() {
        this.currentSource = document.getElementById('filter-source').value;
        this.currentMetric = document.getElementById('filter-metric').value;
        this.anomaliesOnly = document.getElementById('filter-anomalies').checked;
        this.currentPage = 1;
        this.loadDataTable();
    },

    async exportData() {
        try {
            const params = new URLSearchParams();
            if (this.currentSource) params.set('source', this.currentSource);
            if (this.currentMetric) params.set('metric', this.currentMetric);

            const res = await Auth.fetchAuth(`/api/data/export?${params}`);
            if (!res.ok) return alert('Export failed');
            const data = await res.json();

            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `pipeline_export_${new Date().toISOString().slice(0,10)}.json`;
            a.click();
            URL.revokeObjectURL(url);
        } catch (err) {
            console.error('Export failed:', err);
        }
    },

    async loadAdmin() {
        if (!Auth.isAdmin()) return;

        // Load users
        try {
            const res = await Auth.fetchAuth('/api/admin/users');
            if (res.ok) {
                const users = await res.json();
                const tbody = document.getElementById('admin-users-tbody');
                tbody.innerHTML = '';
                users.forEach(u => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td>${u.id}</td>
                        <td>${u.username}</td>
                        <td><span class="role-badge role-${u.role}">${u.role}</span></td>
                        <td>${u.email || '-'}</td>
                        <td>${u.isActive ? '<span class="status-badge status-success">Active</span>' : '<span class="status-badge status-failure">Inactive</span>'}</td>
                        <td>${new Date(u.createdAt).toLocaleDateString()}</td>
                        <td>${u.username !== 'admin' ? `<button class="btn btn-sm btn-danger" onclick="App.deactivateUser(${u.id})">Deactivate</button>` : ''}</td>
                    `;
                    tbody.appendChild(tr);
                });
            }
        } catch (err) { console.error(err); }

        // Load audit logs
        try {
            const res = await Auth.fetchAuth('/api/admin/audit?limit=50');
            if (res.ok) {
                const logs = await res.json();
                const tbody = document.getElementById('admin-audit-tbody');
                tbody.innerHTML = '';
                logs.forEach(log => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td>${new Date(log.timestamp).toLocaleString()}</td>
                        <td>${log.operation}</td>
                        <td>${log.component}</td>
                        <td>${log.sourceName || '-'}</td>
                        <td><span class="status-badge status-${log.status}">${log.status}</span></td>
                        <td>${log.durationMs?.toFixed(1) ?? '-'} ms</td>
                        <td>${log.recordCount ?? '-'}</td>
                    `;
                    tbody.appendChild(tr);
                });
            }
        } catch (err) { console.error(err); }
    },

    async deactivateUser(id) {
        if (!confirm('Deactivate this user?')) return;
        try {
            const res = await Auth.fetchAuth(`/api/admin/users/${id}`, { method: 'DELETE' });
            if (res.ok) this.loadAdmin();
        } catch (err) { console.error(err); }
    },
};

// Initialize on load
document.addEventListener('DOMContentLoaded', () => App.init());
