/* JWT Authentication Manager */
const Auth = {
    TOKEN_KEY: 'sdp_token',
    USER_KEY: 'sdp_user',

    getToken() {
        return localStorage.getItem(this.TOKEN_KEY);
    },

    getUser() {
        const data = localStorage.getItem(this.USER_KEY);
        return data ? JSON.parse(data) : null;
    },

    setSession(authResponse) {
        localStorage.setItem(this.TOKEN_KEY, authResponse.token);
        localStorage.setItem(this.USER_KEY, JSON.stringify({
            username: authResponse.username,
            role: authResponse.role,
            expiresAt: authResponse.expiresAt,
        }));
    },

    clearSession() {
        localStorage.removeItem(this.TOKEN_KEY);
        localStorage.removeItem(this.USER_KEY);
    },

    isAuthenticated() {
        const token = this.getToken();
        const user = this.getUser();
        if (!token || !user) return false;
        // Check expiry
        if (new Date(user.expiresAt) < new Date()) {
            this.clearSession();
            return false;
        }
        return true;
    },

    isAdmin() {
        const user = this.getUser();
        return user && user.role === 'admin';
    },

    isAnalyst() {
        const user = this.getUser();
        return user && (user.role === 'analyst' || user.role === 'admin');
    },

    async login(username, password) {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ username, password }),
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.message || 'Login failed');
        }
        const data = await res.json();
        this.setSession(data);
        return data;
    },

    logout() {
        this.clearSession();
        window.location.reload();
    },

    authHeaders() {
        return {
            'Authorization': `Bearer ${this.getToken()}`,
            'Content-Type': 'application/json',
        };
    },

    async fetchAuth(url, options = {}) {
        const res = await fetch(url, {
            ...options,
            headers: { ...this.authHeaders(), ...options.headers },
        });
        if (res.status === 401) {
            this.clearSession();
            window.location.reload();
            throw new Error('Session expired');
        }
        return res;
    },
};
