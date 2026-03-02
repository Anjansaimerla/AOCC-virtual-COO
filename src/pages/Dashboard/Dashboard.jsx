/* Dashboard.jsx — Executive overview with KPIs, agent status, live feed, and comms */

import React from 'react';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, AGENT_IDS, getAgentColor } from '../../engine/agentProfiles.js';
import { useNavigate } from 'react-router-dom';
import { AreaChart, Area, ResponsiveContainer } from 'recharts';
import {
    ArrowUpRight, ArrowDownRight, Activity, TrendingUp,
    Headphones, DollarSign, AlertTriangle, MessageSquare, ChevronRight
} from 'lucide-react';
import './Dashboard.css';

const iconMap = { Activity, TrendingUp, Headphones, DollarSign };

const statusLabels = {
    monitoring: 'Monitoring',
    investigating: 'Investigating',
    escalating: 'Escalating',
    idle: 'Idle',
};

const statusClasses = {
    monitoring: 'status-active',
    investigating: 'status-investigating',
    escalating: 'status-escalating',
    idle: 'status-idle',
};

const severityClass = {
    critical: 'sev-critical',
    high: 'sev-high',
    medium: 'sev-medium',
    low: 'sev-low',
    info: 'sev-info',
};

function formatKPI(value, unit) {
    if (unit === '$') {
        if (value >= 1_000_000) return `$${(value / 1_000_000).toFixed(1)}M`;
        if (value >= 1_000) return `$${(value / 1_000).toFixed(0)}K`;
        return `$${value}`;
    }
    return value.toLocaleString();
}

export default function Dashboard() {
    const { state } = useAgentContext();
    const navigate = useNavigate();

    return (
        <div className="dashboard">
            <div className="page-header">
                <h1 className="page-title">
                    <span className="text-gradient">Command Center</span>
                </h1>
                <p className="page-subtitle">Real-time overview of all AI agent operations</p>
            </div>

            {/* KPI Cards */}
            <div className="grid-4 kpi-grid">
                {AGENT_IDS.map((id, i) => {
                    const profile = AGENT_PROFILES[id];
                    const kpi = state.kpis[id];
                    const Icon = iconMap[profile.icon];
                    const isPositive = id === 'support' ? kpi.delta < 0 : kpi.delta > 0;
                    const trendData = kpi.trend.map((v, idx) => ({ v }));

                    return (
                        <div
                            key={id}
                            className="kpi-card glass-card"
                            style={{ animationDelay: `${i * 0.08}s`, '--agent-color': getAgentColor(id) }}
                            onClick={() => navigate(`/agent/${id}`)}
                        >
                            <div className="kpi-header">
                                <div className="kpi-icon" style={{ background: profile.bgColor, color: profile.color }}>
                                    {Icon && <Icon size={18} />}
                                </div>
                                <div className={`kpi-delta ${isPositive ? 'positive' : 'negative'}`}>
                                    {isPositive ? <ArrowUpRight size={14} /> : <ArrowDownRight size={14} />}
                                    <span>{Math.abs(kpi.delta)}%</span>
                                </div>
                            </div>
                            <div className="kpi-value">{formatKPI(kpi.value, profile.kpiUnit)}</div>
                            <div className="kpi-label">{profile.kpiLabel}</div>
                            <div className="kpi-sparkline">
                                <ResponsiveContainer width="100%" height={40}>
                                    <AreaChart data={trendData}>
                                        <defs>
                                            <linearGradient id={`grad-${id}`} x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="0%" stopColor={getAgentColor(id)} stopOpacity={0.3} />
                                                <stop offset="100%" stopColor={getAgentColor(id)} stopOpacity={0} />
                                            </linearGradient>
                                        </defs>
                                        <Area
                                            type="monotone"
                                            dataKey="v"
                                            stroke={getAgentColor(id)}
                                            fill={`url(#grad-${id})`}
                                            strokeWidth={2}
                                            dot={false}
                                        />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Main Content: Agent Status + Activity + Comms */}
            <div className="dashboard-main">
                {/* Left: Agent Cards + Activity Feed */}
                <div className="dashboard-left">
                    {/* Agent Status Grid */}
                    <div className="section-header">
                        <h2 className="section-title">Agent Status</h2>
                        <button className="section-link" onClick={() => navigate('/agents')}>
                            View All <ChevronRight size={14} />
                        </button>
                    </div>
                    <div className="grid-2 agent-grid">
                        {AGENT_IDS.map(id => {
                            const profile = AGENT_PROFILES[id];
                            const agentStatus = state.agentStatuses[id];
                            const Icon = iconMap[profile.icon];

                            return (
                                <div
                                    key={id}
                                    className="agent-card glass-card"
                                    onClick={() => navigate(`/agent/${id}`)}
                                    style={{ '--agent-color': getAgentColor(id) }}
                                >
                                    <div className="agent-card-header">
                                        <div className="agent-avatar" style={{ background: profile.bgColor, borderColor: profile.borderColor }}>
                                            {Icon && <Icon size={20} style={{ color: profile.color }} />}
                                        </div>
                                        <div className="agent-info">
                                            <span className="agent-name">{profile.name}</span>
                                            <span className="agent-role">{profile.role}</span>
                                        </div>
                                        <span className={`agent-status-badge ${statusClasses[agentStatus?.status]}`}>
                                            {statusLabels[agentStatus?.status]}
                                        </span>
                                    </div>
                                    <div className="agent-action">
                                        {agentStatus?.currentAction}
                                    </div>
                                </div>
                            );
                        })}
                    </div>

                    {/* Activity Feed */}
                    <div className="section-header" style={{ marginTop: 'var(--space-xl)' }}>
                        <h2 className="section-title">
                            <Activity size={16} style={{ color: 'var(--accent)' }} />
                            Live Activity Feed
                        </h2>
                    </div>
                    <div className="activity-feed glass-card">
                        {state.activities.slice(0, 30).map((activity, i) => {
                            const profile = AGENT_PROFILES[activity.agentId];
                            return (
                                <div key={activity.id} className="activity-item" style={{ animationDelay: `${i * 0.05}s` }}>
                                    <div className="activity-dot" style={{ backgroundColor: getAgentColor(activity.agentId) }} />
                                    <div className="activity-content">
                                        <span className="activity-agent" style={{ color: profile?.color }}>{profile?.name}</span>
                                        <span className="activity-text">{activity.text}</span>
                                    </div>
                                    <div className="activity-meta">
                                        {activity.severity !== 'info' && (
                                            <span className={`severity-badge ${severityClass[activity.severity]}`}>
                                                {activity.severity}
                                            </span>
                                        )}
                                        <span className="activity-time">
                                            {new Date(activity.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                                        </span>
                                    </div>
                                </div>
                            );
                        })}
                        {state.activities.length === 0 && (
                            <div className="empty-state">Agents initializing... activity will appear here.</div>
                        )}
                    </div>
                </div>

                {/* Right: Communications + Escalations */}
                <div className="dashboard-right">
                    {/* Escalations */}
                    <div className="section-header">
                        <h2 className="section-title">
                            <AlertTriangle size={16} style={{ color: 'var(--critical)' }} />
                            Escalations
                        </h2>
                        <button className="section-link" onClick={() => navigate('/escalations')}>
                            View All <ChevronRight size={14} />
                        </button>
                    </div>
                    <div className="escalation-list glass-card">
                        {state.escalations.filter(e => e.status === 'pending').slice(0, 5).map(esc => {
                            const profile = AGENT_PROFILES[esc.agentId];
                            return (
                                <div key={esc.id} className="escalation-item">
                                    <div className="escalation-top">
                                        <span className={`severity-badge ${severityClass[esc.severity]}`}>{esc.severity}</span>
                                        <span className="escalation-from" style={{ color: profile?.color }}>{profile?.name}</span>
                                    </div>
                                    <div className="escalation-title">{esc.title}</div>
                                    <div className="escalation-time">
                                        {new Date(esc.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                                    </div>
                                </div>
                            );
                        })}
                        {state.escalations.filter(e => e.status === 'pending').length === 0 && (
                            <div className="empty-state">No pending escalations — all clear ✓</div>
                        )}
                    </div>

                    {/* Inter-Agent Communications */}
                    <div className="section-header" style={{ marginTop: 'var(--space-xl)' }}>
                        <h2 className="section-title">
                            <MessageSquare size={16} style={{ color: 'var(--accent)' }} />
                            Agent Comms
                        </h2>
                        <button className="section-link" onClick={() => navigate('/communications')}>
                            View All <ChevronRight size={14} />
                        </button>
                    </div>
                    <div className="comms-list glass-card">
                        {state.communications.slice(0, 8).map(comm => {
                            const fromProfile = AGENT_PROFILES[comm.from];
                            const toProfile = AGENT_PROFILES[comm.to];
                            return (
                                <div key={comm.id} className="comm-item">
                                    <div className="comm-route">
                                        <span style={{ color: fromProfile?.color }}>{fromProfile?.name}</span>
                                        <span className="comm-arrow">→</span>
                                        <span style={{ color: toProfile?.color }}>{toProfile?.name}</span>
                                    </div>
                                    <div className="comm-message">{comm.message}</div>
                                    <div className="comm-time">
                                        {new Date(comm.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                                    </div>
                                </div>
                            );
                        })}
                        {state.communications.length === 0 && (
                            <div className="empty-state">No communications yet...</div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
