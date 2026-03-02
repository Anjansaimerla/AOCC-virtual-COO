/* apiService.js — Communicates with the FastAPI backend */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

/**
 * Fetch ops agent status
 */
export async function getOpsStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/ops/status`);
        if (!response.ok) throw new Error('Failed to fetch Ops status');
        return await response.json();
    } catch (error) {
        console.error('Error fetching ops status:', error);
        return null;
    }
}

/**
 * Fetch ops agent metrics
 */
export async function getOpsMetrics() {
    try {
        const response = await fetch(`${API_BASE_URL}/ops/metrics`);
        if (!response.ok) throw new Error('Failed to fetch Ops metrics');
        return await response.json();
    } catch (error) {
        console.error('Error fetching ops metrics:', error);
        return null;
    }
}

/**
 * Fetch ops agent findings
 */
export async function getOpsFindings(limit = 50) {
    try {
        const response = await fetch(`${API_BASE_URL}/ops/findings?limit=${limit}`);
        if (!response.ok) throw new Error('Failed to fetch Ops findings');
        return await response.json();
    } catch (error) {
        console.error('Error fetching ops findings:', error);
        return null;
    }
}

/**
 * Resolve an escalation
 */
export async function resolveEscalation(escalationId, notes = '') {
    try {
        const response = await fetch(`${API_BASE_URL}/ops/escalations/${escalationId}/resolve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ notes }),
        });
        if (!response.ok) throw new Error('Failed to resolve escalation');
        return await response.json();
    } catch (error) {
        console.error('Error resolving escalation:', error);
        return null;
    }
}

/**
 * Dismiss an escalation
 */
export async function dismissEscalation(escalationId) {
    try {
        const response = await fetch(`${API_BASE_URL}/ops/escalations/${escalationId}/dismiss`, {
            method: 'POST',
        });
        if (!response.ok) throw new Error('Failed to dismiss escalation');
        return await response.json();
    } catch (error) {
        console.error('Error dismissing escalation:', error);
        return null;
    }
}

/**
 * Fetch A2A Logs
 */
export async function getA2ALogs() {
    try {
        const response = await fetch(`${API_BASE_URL}/a2a/log`);
        if (!response.ok) throw new Error('Failed to fetch A2A logs');
        return await response.json();
    } catch (error) {
        console.error('Error fetching A2A logs:', error);
        return null;
    }
}

/**
 * Fetch sales agent status
 */
export async function getSalesStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/status`);
        if (!response.ok) throw new Error('Failed to fetch Sales status');
        return await response.json();
    } catch (error) {
        console.error('Error fetching sales status:', error);
        return null;
    }
}

/**
 * Fetch sales agent metrics
 */
export async function getSalesMetrics() {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/metrics`);
        if (!response.ok) throw new Error('Failed to fetch Sales metrics');
        return await response.json();
    } catch (error) {
        console.error('Error fetching sales metrics:', error);
        return null;
    }
}

/**
 * Fetch sales agent findings
 */
export async function getSalesFindings(limit = 50) {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/findings?limit=${limit}`);
        if (!response.ok) throw new Error('Failed to fetch Sales findings');
        return await response.json();
    } catch (error) {
        console.error('Error fetching sales findings:', error);
        return null;
    }
}

/**
 * Resolve sales escalation
 */
export async function resolveSalesEscalation(escalationId, notes = '') {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/escalations/resolve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ escalation_id: escalationId, notes }),
        });
        if (!response.ok) throw new Error('Failed to resolve sales escalation');
        return await response.json();
    } catch (error) {
        console.error('Error resolving sales escalation:', error);
        return null;
    }
}

/**
 * Dismiss sales escalation
 */
export async function dismissSalesEscalation(escalationId) {
    try {
        const response = await fetch(`${API_BASE_URL}/sales/escalations/dismiss`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ escalation_id: escalationId }),
        });
        if (!response.ok) throw new Error('Failed to dismiss sales escalation');
        return await response.json();
    } catch (error) {
        console.error('Error dismissing sales escalation:', error);
        return null;
    }
}

/**
 * Fetch support agent status
 */
export async function getSupportStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/support/status`);
        if (!response.ok) throw new Error('Failed to fetch Support status');
        return await response.json();
    } catch (error) {
        console.error('Error fetching support status:', error);
        return null;
    }
}

/**
 * Fetch support agent metrics
 */
export async function getSupportMetrics() {
    try {
        const response = await fetch(`${API_BASE_URL}/support/metrics`);
        if (!response.ok) throw new Error('Failed to fetch Support metrics');
        return await response.json();
    } catch (error) {
        console.error('Error fetching support metrics:', error);
        return null;
    }
}

/**
 * Fetch support agent findings
 */
export async function getSupportFindings(limit = 50) {
    try {
        const response = await fetch(`${API_BASE_URL}/support/findings?limit=${limit}`);
        if (!response.ok) throw new Error('Failed to fetch Support findings');
        return await response.json();
    } catch (error) {
        console.error('Error fetching support findings:', error);
        return null;
    }
}

/**
 * Resolve support escalation
 */
export async function resolveSupportEscalation(escalationId, notes = '') {
    try {
        const response = await fetch(`${API_BASE_URL}/support/escalations/resolve`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ escalation_id: escalationId, notes }),
        });
        if (!response.ok) throw new Error('Failed to resolve support escalation');
        return await response.json();
    } catch (error) {
        console.error('Error resolving support escalation:', error);
        return null;
    }
}

/**
 * Dismiss support escalation
 */
export async function dismissSupportEscalation(escalationId) {
    try {
        const response = await fetch(`${API_BASE_URL}/support/escalations/dismiss`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ escalation_id: escalationId }),
        });
        if (!response.ok) throw new Error('Failed to dismiss support escalation');
        return await response.json();
    } catch (error) {
        console.error('Error dismissing support escalation:', error);
        return null;
    }
}

/**
 * Fetch finance agent status
 */
export async function getFinanceStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/finance/status`);
        if (!response.ok) throw new Error('Failed to fetch Finance status');
        return await response.json();
    } catch (error) {
        console.error('Error fetching finance status:', error);
        return null;
    }
}

/**
 * Fetch finance agent metrics
 */
export async function getFinanceMetrics() {
    try {
        const response = await fetch(`${API_BASE_URL}/finance/metrics`);
        if (!response.ok) throw new Error('Failed to fetch Finance metrics');
        return await response.json();
    } catch (error) {
        console.error('Error fetching finance metrics:', error);
        return null;
    }
}

/**
 * Fetch finance agent findings
 */
export async function getFinanceFindings(limit = 50) {
    try {
        const response = await fetch(`${API_BASE_URL}/finance/findings?limit=${limit}`);
        if (!response.ok) throw new Error('Failed to fetch Finance findings');
        return await response.json();
    } catch (error) {
        console.error('Error fetching finance findings:', error);
        return null;
    }
}
