/* AgentContext.jsx — Global state for the agent system */

import React, { createContext, useContext, useReducer, useEffect, useRef } from 'react';
import { AGENT_IDS } from '../engine/agentProfiles.js';
import { getOpsStatus, getOpsMetrics, getA2ALogs, getSalesStatus, getSalesMetrics, getOpsFindings, getSalesFindings, getSupportStatus, getSupportMetrics, getSupportFindings, getFinanceStatus, getFinanceMetrics, getFinanceFindings } from '../engine/apiService.js';

const AgentContext = createContext(null);

const MAX_ACTIVITIES = 100;
const MAX_COMMUNICATIONS = 50;
const MAX_ESCALATIONS = 30;

const randomBetween = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
const WS_BASE_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws';

const initialKPIs = {
    ops: { value: 24, trend: Array.from({ length: 12 }, () => randomBetween(20, 45)), delta: 12 },
    sales: { value: 1420000, trend: Array.from({ length: 12 }, () => randomBetween(1200000, 1600000)), delta: 8 },
    support: { value: 47, trend: Array.from({ length: 12 }, () => randomBetween(35, 65)), delta: -15 },
    finance: { value: 67200, trend: Array.from({ length: 12 }, () => randomBetween(40000, 90000)), delta: 23 },
};

const initialAgentStatuses = {};
AGENT_IDS.forEach(id => {
    initialAgentStatuses[id] = { status: 'idle', currentAction: 'Initializing...' };
});

const initialState = {
    agentStatuses: initialAgentStatuses,
    activities: [],
    communications: [],
    escalations: [],
    kpis: initialKPIs,
    opsMetrics: null, // specifically for Ops Agent breakdown
    salesMetrics: null, // specifically for Sales Agent breakdown
    supportMetrics: null, // specifically for Support Agent breakdown
    financeMetrics: null, // specifically for Finance Agent breakdown
};

function agentReducer(state, action) {
    switch (action.type) {
        case 'UPDATE_AGENT_STATUS':
            return {
                ...state,
                agentStatuses: {
                    ...state.agentStatuses,
                    [action.payload.agentId]: {
                        status: action.payload.status || 'idle',
                        currentAction: action.payload.currentAction || 'Monitoring',
                    }
                }
            };

        case 'SET_OPS_METRICS':
            return {
                ...state,
                opsMetrics: action.payload,
                kpis: {
                    ...state.kpis,
                    ops: {
                        ...state.kpis.ops,
                        value: action.payload?.summary?.total_tasks || 0,
                    }
                }
            };

        case 'SET_SALES_METRICS':
            return {
                ...state,
                salesMetrics: action.payload,
                kpis: {
                    ...state.kpis,
                    sales: {
                        ...state.kpis.sales,
                        value: action.payload?.summary?.pipeline_value || 0,
                    }
                }
            };

        case 'SET_SUPPORT_METRICS':
            return {
                ...state,
                supportMetrics: action.payload,
                kpis: {
                    ...state.kpis,
                    support: {
                        ...state.kpis.support,
                        value: action.payload?.summary?.open_tickets || 0,
                    }
                }
            };

        case 'SET_FINANCE_METRICS':
            return {
                ...state,
                financeMetrics: action.payload,
                kpis: {
                    ...state.kpis,
                    finance: {
                        ...state.kpis.finance,
                        value: action.payload?.cash_balance || 0,
                    }
                }
            };

        case 'ADD_ACTIVITY':
            if (state.activities.some(a => a.id === action.payload.id)) return state;

            const newActivities = [action.payload, ...state.activities].sort((a, b) =>
                new Date(b.timestamp) - new Date(a.timestamp)
            ).slice(0, MAX_ACTIVITIES);

            return {
                ...state,
                activities: newActivities,
            };

        case 'ADD_COMMUNICATION':
            if (state.communications.some(c => c.id === action.payload.id)) return state;
            return {
                ...state,
                communications: [action.payload, ...state.communications].slice(0, MAX_COMMUNICATIONS),
            };

        case 'ADD_ESCALATION':
            if (state.escalations.some(e => e.id === action.payload.id)) return state;
            return {
                ...state,
                escalations: [action.payload, ...state.escalations].slice(0, MAX_ESCALATIONS),
            };

        case 'RESOLVE_ESCALATION':
            return {
                ...state,
                escalations: state.escalations.map(e =>
                    e.id === action.payload.id
                        ? { ...e, status: 'resolved', resolvedAt: new Date().toISOString() }
                        : e
                ),
            };

        case 'DISMISS_ESCALATION':
            return {
                ...state,
                escalations: state.escalations.map(e =>
                    e.id === action.payload.id
                        ? { ...e, status: 'dismissed', dismissedAt: new Date().toISOString() }
                        : e
                ),
            };

        case 'REPLACE_ESCALATIONS':
            return {
                ...state,
                escalations: action.payload || []
            };

        case 'REPLACE_COMMUNICATIONS':
            return {
                ...state,
                communications: action.payload || []
            };

        case 'UPDATE_MOCK_KPI': {
            const { agentId } = action.payload;
            if (agentId === 'ops' || agentId === 'sales' || agentId === 'support') return state; // handled by real API

            const current = state.kpis[agentId];
            let change;
            if (agentId === 'finance') change = randomBetween(-5000, 8000);

            const newValue = Math.max(0, current.value + change);
            const newTrend = [...current.trend.slice(1), newValue];
            const oldAvg = current.trend.reduce((a, b) => a + b, 0) / current.trend.length;
            const newDelta = oldAvg > 0 ? Math.round(((newValue - oldAvg) / oldAvg) * 100) : 0;

            return {
                ...state,
                kpis: {
                    ...state.kpis,
                    [agentId]: { value: newValue, trend: newTrend, delta: newDelta }
                }
            };
        }

        default:
            return state;
    }
}

export function AgentProvider({ children }) {
    const [state, dispatch] = useReducer(agentReducer, initialState);
    const wsOpsRef = useRef(null);
    const wsSalesRef = useRef(null);
    const wsSupportRef = useRef(null);
    const wsFinanceRef = useRef(null);

    useEffect(() => {
        // --- MOCK SIMULATION (Non-Ops Agents) ---
        const mockIntervals = [];

        // Basic background "breathing" simulation for unaffected agents (none left now!)
        AGENT_IDS.filter(id => id !== 'ops' && id !== 'sales' && id !== 'support' && id !== 'finance').forEach((id, idx) => {
            const kpiInterval = setInterval(() => {
                dispatch({ type: 'UPDATE_MOCK_KPI', payload: { agentId: id } });
            }, randomBetween(4000, 7000) + idx * 500);
            mockIntervals.push(kpiInterval);
        });

        // --- FETCH INITIAL REST DATA (All 4 Agents) ---
        (async () => {
            try {
                const [
                    statusRes, metricsRes, a2aRes, opsFindings,
                    salesStatusRes, salesMetricsRes, salesFindings,
                    supportStatusRes, supportMetricsRes, supportFindings,
                    financeStatusRes, financeMetricsRes, financeFindings
                ] = await Promise.all([
                    getOpsStatus(), getOpsMetrics(), getA2ALogs(), getOpsFindings(),
                    getSalesStatus(), getSalesMetrics(), getSalesFindings(),
                    getSupportStatus(), getSupportMetrics(), getSupportFindings(),
                    getFinanceStatus(), getFinanceMetrics(), getFinanceFindings()
                ]);

                if (statusRes) {
                    dispatch({
                        type: 'UPDATE_AGENT_STATUS',
                        payload: {
                            agentId: 'ops',
                            status: statusRes.status,
                            currentAction: statusRes.current_action,
                        }
                    });

                    // Pre-fill initial escalations
                    if (statusRes.total_escalations > 0) {
                        try {
                            const escRes = await fetch(`${API_BASE_URL}/ops/escalations`);
                            if (escRes.ok) {
                                const escalationsData = await escRes.json();
                                dispatch({ type: 'REPLACE_ESCALATIONS', payload: escalationsData.escalations || [] });
                            }
                        } catch (e) {
                            console.error("Failed to load initial escalations:", e);
                        }
                    }
                }

                if (metricsRes) {
                    dispatch({ type: 'SET_OPS_METRICS', payload: metricsRes });
                }

                if (a2aRes && a2aRes.messages) {
                    const formatted = a2aRes.messages.map(m => ({
                        id: m.id,
                        from: m.from,
                        to: m.to,
                        message: m.content,
                        timestamp: m.timestamp,
                        type: m.type,
                        severity: m.severity
                    })).reverse();
                    dispatch({ type: 'REPLACE_COMMUNICATIONS', payload: formatted });
                }

                // Ops initial findings
                if (opsFindings && (opsFindings.findings || Array.isArray(opsFindings))) {
                    const opsArray = opsFindings.findings || opsFindings;
                    [...opsArray].reverse().forEach((f, index) => {
                        dispatch({
                            type: 'ADD_ACTIVITY',
                            payload: {
                                id: `ops-init-${f.id || (f.timestamp + '-' + index)}`,
                                agentId: 'ops',
                                type: 'finding',
                                text: f.title || f.description || "Activity logged",
                                severity: f.severity,
                                timestamp: f.timestamp || new Date().toISOString(),
                            }
                        });
                    });
                }

                // Initial Sales Data
                if (salesStatusRes) {
                    dispatch({
                        type: 'UPDATE_AGENT_STATUS',
                        payload: {
                            agentId: 'sales',
                            status: salesStatusRes.status,
                            currentAction: salesStatusRes.current_action || 'Monitoring Pipeline',
                        }
                    });

                    // Fetch Sales Escalations immediately
                    if (salesStatusRes.escalations_count > 0) {
                        try {
                            const escRes = await fetch(`${API_BASE_URL}/sales/escalations`);
                            if (escRes.ok) {
                                const escalationsData = await escRes.json();
                                // We'll just append them to the existing escalations list through a dispatch
                                const currentEscs = escalationsData.escalations || [];
                                currentEscs.forEach(e => dispatch({ type: 'ADD_ESCALATION', payload: e }));
                            }
                        } catch (e) {
                            console.error("Failed to load initial sales escalations:", e);
                        }
                    }
                }

                if (salesMetricsRes) {
                    dispatch({ type: 'SET_SALES_METRICS', payload: salesMetricsRes });
                }

                // Sales initial findings
                if (salesFindings && (salesFindings.findings || Array.isArray(salesFindings))) {
                    const salesArray = salesFindings.findings || salesFindings;
                    [...salesArray].reverse().forEach((f, index) => {
                        dispatch({
                            type: 'ADD_ACTIVITY',
                            payload: {
                                id: `sales-init-${f.id || (f.timestamp + '-' + index)}`,
                                agentId: 'sales',
                                type: 'finding',
                                text: f.title || f.description || "Activity logged",
                                severity: f.severity,
                                timestamp: f.timestamp || new Date().toISOString(),
                            }
                        });
                    });
                }

                // Initial Support Data
                if (supportStatusRes) {
                    dispatch({
                        type: 'UPDATE_AGENT_STATUS',
                        payload: {
                            agentId: 'support',
                            status: supportStatusRes.status,
                            currentAction: supportStatusRes.current_action || 'Monitoring Tickets',
                        }
                    });

                    // Fetch Support Escalations immediately
                    if (supportStatusRes.escalations_count > 0) {
                        try {
                            const escRes = await fetch(`${API_BASE_URL}/support/escalations`);
                            if (escRes.ok) {
                                const escalationsData = await escRes.json();
                                const currentEscs = escalationsData.escalations || [];
                                currentEscs.forEach(e => dispatch({ type: 'ADD_ESCALATION', payload: e }));
                            }
                        } catch (e) {
                            console.error("Failed to load initial support escalations:", e);
                        }
                    }
                }

                if (supportMetricsRes) {
                    dispatch({ type: 'SET_SUPPORT_METRICS', payload: supportMetricsRes });
                }

                // Support initial findings
                if (supportFindings && (supportFindings.findings || Array.isArray(supportFindings))) {
                    const findingsArray = supportFindings.findings || supportFindings;
                    findingsArray.reverse().forEach((f, index) => {
                        dispatch({
                            type: 'ADD_ACTIVITY',
                            payload: {
                                id: `support-init-${f.id || (f.timestamp + '-' + index)}`,
                                agentId: 'support',
                                type: 'finding',
                                text: f.title || f.description || "Activity logged",
                                severity: f.severity,
                                timestamp: f.timestamp || new Date().toISOString(),
                            }
                        });
                    });
                }

                // Finance Initial Data
                if (financeStatusRes) {
                    dispatch({
                        type: 'UPDATE_AGENT_STATUS',
                        payload: {
                            agentId: 'finance',
                            status: financeStatusRes.status,
                            currentAction: financeStatusRes.current_action || 'Monitoring Cash Flow',
                        }
                    });

                    if (financeStatusRes.escalations_count > 0) {
                        try {
                            const escRes = await fetch(`${API_BASE_URL}/finance/escalations`);
                            if (escRes.ok) {
                                const escalationsData = await escRes.json();
                                const currentEscs = escalationsData.escalations || [];
                                currentEscs.forEach(e => dispatch({ type: 'ADD_ESCALATION', payload: e }));
                            }
                        } catch (e) {
                            console.error("Failed to load initial finance escalations:", e);
                        }
                    }
                }

                if (financeMetricsRes) {
                    dispatch({ type: 'SET_FINANCE_METRICS', payload: financeMetricsRes });
                }

                if (financeFindings && (financeFindings.findings || Array.isArray(financeFindings))) {
                    const findingsArray = financeFindings.findings || financeFindings;
                    findingsArray.reverse().forEach((f, index) => {
                        dispatch({
                            type: 'ADD_ACTIVITY',
                            payload: {
                                id: `finance-init-${f.id || (f.timestamp + '-' + index)}`,
                                agentId: 'finance',
                                type: 'finding',
                                text: f.title || f.description || "Activity logged",
                                severity: f.severity,
                                timestamp: f.timestamp || new Date().toISOString(),
                            }
                        });
                    });
                }

            } catch (err) {
                console.warn('Backend connection unavailable for initial state:', err);
            }
        })();

        // --- WEBSOCKET CONNECTION (Ops Agent Real-Time Updates) ---
        const connectOpsWs = () => {
            const ws = new WebSocket(`${WS_BASE_URL}/ops`);
            wsOpsRef.current = ws;

            ws.onopen = () => {
                console.log('✅ Connected to AOCC Ops WebSocket');
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);

                    switch (data.type) {
                        case 'status_update':
                            dispatch({
                                type: 'UPDATE_AGENT_STATUS',
                                payload: {
                                    agentId: 'ops',
                                    status: data.data.status,
                                    currentAction: data.data.current_action,
                                }
                            });
                            break;

                        case 'new_finding':
                            const finding = data.data;
                            dispatch({
                                type: 'ADD_ACTIVITY',
                                payload: {
                                    id: `find-${Date.now()}-${Math.random()}`,
                                    agentId: 'ops',
                                    type: 'finding',
                                    text: finding.title,
                                    severity: finding.severity,
                                    timestamp: new Date().toISOString(),
                                }
                            });
                            break;

                        case 'new_escalation':
                            dispatch({
                                type: 'ADD_ESCALATION',
                                payload: data.data
                            });
                            break;

                        case 'a2a_message':
                            dispatch({
                                type: 'ADD_COMMUNICATION',
                                payload: {
                                    id: data.data.id || `msg-${Date.now()}`,
                                    from: data.data.from_agent,
                                    to: data.data.to_agent,
                                    message: data.data.content,
                                    timestamp: data.data.timestamp || new Date().toISOString()
                                }
                            });
                            // Also drop it in the Ops timeline if it originates from ops
                            if (data.data.from_agent === 'ops') {
                                dispatch({
                                    type: 'ADD_ACTIVITY',
                                    payload: {
                                        id: `act-${Date.now()}-${Math.random()}`,
                                        agentId: 'ops',
                                        type: 'communication',
                                        text: `→ ${data.data.to_agent}: ${data.data.content}`,
                                        severity: data.data.severity || 'info',
                                        timestamp: data.data.timestamp || new Date().toISOString(),
                                    }
                                });
                            }
                            break;

                        case 'scan_complete':
                            // Reload metrics after a full scan
                            getOpsMetrics().then(metrics => {
                                if (metrics) dispatch({ type: 'SET_OPS_METRICS', payload: metrics });
                            });
                            break;

                        default:
                            break;
                    }
                } catch (e) {
                    console.error('Error parsing WS message:', e);
                }
            };

            ws.onclose = () => {
                console.log('❌ Ops WebSocket connection closed. Retrying...');
                // Simple reconnect logic
                setTimeout(() => {
                    if (wsOpsRef.current?.readyState === WebSocket.CLOSED) {
                        connectOpsWs();
                    }
                }, 5000);
            };

            ws.onerror = (err) => {
                // Keep quiet initially to avoid spamming if server isn't up
            };
        };

        const connectSalesWs = () => {
            const ws = new WebSocket(`${WS_BASE_URL}/sales`);
            wsSalesRef.current = ws;

            ws.onopen = () => {
                console.log('✅ Connected to AOCC Sales WebSocket');
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);

                    switch (data.type) {
                        case 'sales_status_update':
                            dispatch({
                                type: 'UPDATE_AGENT_STATUS',
                                payload: {
                                    agentId: 'sales',
                                    status: data.data.status,
                                    currentAction: data.data.current_action || 'Monitoring Pipeline',
                                }
                            });
                            // Also refresh metrics
                            if (data.data.metrics) {
                                dispatch({ type: 'SET_SALES_METRICS', payload: { summary: data.data.metrics } });
                            }
                            break;

                        case 'sales_finding':
                            const finding = data.data;
                            dispatch({
                                type: 'ADD_ACTIVITY',
                                payload: {
                                    id: `sales-find-${Date.now()}-${Math.random()}`,
                                    agentId: 'sales',
                                    type: 'finding',
                                    text: finding.title,
                                    severity: finding.severity,
                                    timestamp: new Date().toISOString(),
                                }
                            });
                            break;

                        case 'sales_escalation':
                            dispatch({
                                type: 'ADD_ESCALATION',
                                payload: data.data
                            });
                            break;

                        case 'sales_recommendations':
                            // For simplicity, we can log recommendations or trigger a UI update.
                            // The dashboard will fetch them if needed via REST, or we can store them in state.
                            break;

                        default:
                            break;
                    }
                } catch (e) {
                    console.error('Error parsing Sales WS message:', e);
                }
            };

            ws.onclose = () => {
                console.log('❌ Sales WebSocket connection closed. Retrying...');
                setTimeout(() => {
                    if (wsSalesRef.current?.readyState === WebSocket.CLOSED) {
                        connectSalesWs();
                    }
                }, 5000);
            };

            ws.onerror = (err) => { };
        };

        const connectSupportWs = () => {
            const ws = new WebSocket(`${WS_BASE_URL}/support`);
            wsSupportRef.current = ws;

            ws.onopen = () => {
                console.log('✅ Connected to AOCC Support WebSocket');
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);

                    switch (data.type) {
                        case 'support_status_update':
                            dispatch({
                                type: 'UPDATE_AGENT_STATUS',
                                payload: {
                                    agentId: 'support',
                                    status: data.data.status,
                                    currentAction: data.data.current_action || 'Monitoring Tickets',
                                }
                            });
                            // Refresh metrics
                            if (data.data.metrics) {
                                dispatch({ type: 'SET_SUPPORT_METRICS', payload: { summary: data.data.metrics } });
                            }
                            break;

                        case 'support_finding':
                            const finding = data.data;
                            dispatch({
                                type: 'ADD_ACTIVITY',
                                payload: {
                                    id: `support-find-${Date.now()}-${Math.random()}`,
                                    agentId: 'support',
                                    type: 'finding',
                                    text: finding.title,
                                    severity: finding.severity,
                                    timestamp: new Date().toISOString(),
                                }
                            });
                            break;

                        case 'support_escalation':
                            dispatch({
                                type: 'ADD_ESCALATION',
                                payload: data.data
                            });
                            break;

                        default:
                            break;
                    }
                } catch (e) {
                    console.error('Error parsing Support WS message:', e);
                }
            };

            ws.onclose = () => {
                console.log('❌ Support WebSocket connection closed. Retrying...');
                setTimeout(() => {
                    if (wsSupportRef.current?.readyState === WebSocket.CLOSED) {
                        connectSupportWs();
                    }
                }, 5000);
            };

            ws.onerror = (err) => { };
        };

        const connectFinanceWs = () => {
            const ws = new WebSocket(`${WS_BASE_URL}/finance`);
            wsFinanceRef.current = ws;

            ws.onopen = () => {
                console.log('✅ Connected to AOCC Finance WebSocket');
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);

                    switch (data.type) {
                        case 'finance_status_update':
                            dispatch({
                                type: 'UPDATE_AGENT_STATUS',
                                payload: {
                                    agentId: 'finance',
                                    status: data.data.status,
                                    currentAction: data.data.current_action || 'Monitoring Cash Flow',
                                }
                            });
                            if (data.data.metrics) {
                                dispatch({ type: 'SET_FINANCE_METRICS', payload: { summary: data.data.metrics } });
                            }
                            break;

                        case 'finance_finding':
                        case 'finance_alert':
                            const finding = data.data;
                            dispatch({
                                type: 'ADD_ACTIVITY',
                                payload: {
                                    id: `finance-${data.type}-${Date.now()}-${Math.random()}`,
                                    agentId: 'finance',
                                    type: data.type === 'finance_alert' ? 'alert' : 'finding',
                                    text: finding.title,
                                    severity: finding.severity,
                                    timestamp: new Date().toISOString(),
                                }
                            });
                            break;

                        case 'finance_escalation':
                            dispatch({
                                type: 'ADD_ESCALATION',
                                payload: data.data
                            });
                            break;

                        default:
                            break;
                    }
                } catch (e) {
                    console.error('Error parsing Finance WS message:', e);
                }
            };

            ws.onclose = () => {
                console.log('❌ Finance WebSocket connection closed. Retrying...');
                setTimeout(() => {
                    if (wsFinanceRef.current?.readyState === WebSocket.CLOSED) {
                        connectFinanceWs();
                    }
                }, 5000);
            };

            ws.onerror = (err) => { };
        };

        connectOpsWs();
        connectSalesWs();
        connectSupportWs();
        connectFinanceWs();

        return () => {
            mockIntervals.forEach(clearInterval);
            if (wsOpsRef.current) wsOpsRef.current.close();
            if (wsSalesRef.current) wsSalesRef.current.close();
            if (wsSupportRef.current) wsSupportRef.current.close();
            if (wsFinanceRef.current) wsFinanceRef.current.close();
        };
    }, []);

    return (
        <AgentContext.Provider value={{ state, dispatch }}>
            {children}
        </AgentContext.Provider>
    );
}

export function useAgentContext() {
    const ctx = useContext(AgentContext);
    if (!ctx) throw new Error('useAgentContext must be used inside AgentProvider');
    return ctx;
}

export default AgentContext;
