/* AgentDetail.jsx — Individual agent deep-dive page */

import React from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, getAgentColor } from '../../engine/agentProfiles.js';
import {
    AreaChart, Area, ResponsiveContainer, CartesianGrid, XAxis, YAxis, Tooltip
} from 'recharts';
import {
    ArrowLeft, Activity, TrendingUp, Headphones, DollarSign,
    Pause, Play, Target, MessageSquare, AlertTriangle
} from 'lucide-react';
import './AgentDetail.css';

const iconMap = { Activity, TrendingUp, Headphones, DollarSign };

const severityClass = {
    critical: 'sev-critical', high: 'sev-high',
    medium: 'sev-medium', low: 'sev-low', info: 'sev-info',
};

const statusLabels = {
    monitoring: 'Monitoring', investigating: 'Investigating',
    escalating: 'Escalating', idle: 'Idle',
};

export default function AgentDetail() {
    const { id } = useParams();
    const navigate = useNavigate();
    const { state } = useAgentContext();
    const profile = AGENT_PROFILES[id];
    const agentStatus = state.agentStatuses[id];
    const agentColor = getAgentColor(id);
    const Icon = iconMap[profile?.icon];

    if (!profile) {
        return <div className="page-content"><p>Agent not found.</p></div>;
    }

    const agentActivities = state.activities.filter(a => a.agentId === id).slice(0, 20);
    const agentComms = state.communications.filter(c => c.from === id || c.to === id).slice(0, 10);
    const agentEscalations = state.escalations.filter(e => e.agentId === id).slice(0, 10);
    const kpi = state.kpis[id];
    const chartData = kpi.trend.map((v, i) => ({ name: `T${i + 1}`, value: v }));

    return (
        <div className="agent-detail" style={{ '--detail-color': agentColor }}>
            <button className="back-btn" onClick={() => navigate(-1)}>
                <ArrowLeft size={16} /> Back
            </button>

            {/* Agent Hero */}
            <div className="agent-hero glass-card">
                <div className="hero-left">
                    <div className="hero-avatar" style={{ background: profile.bgColor, borderColor: profile.borderColor }}>
                        {Icon && <Icon size={32} style={{ color: profile.color }} />}
                    </div>
                    <div className="hero-info">
                        <h1 className="hero-name">{profile.name}</h1>
                        <p className="hero-role">{profile.role}</p>
                        <p className="hero-desc">{profile.description}</p>
                    </div>
                </div>
                <div className="hero-right">
                    <div className="hero-status">
                        <span className="hero-status-label">Status</span>
                        <span className={`agent-status-badge-lg status-${agentStatus?.status}`}>
                            {statusLabels[agentStatus?.status]}
                        </span>
                    </div>
                    <div className="hero-controls">
                        <button className="control-btn"><Pause size={14} /> Pause</button>
                        <button className="control-btn primary"><Target size={14} /> Set Priority</button>
                    </div>
                </div>
            </div>

            {/* Current Action */}
            <div className="current-action glass-card">
                <div className="action-pulse" style={{ backgroundColor: agentColor }} />
                <div className="action-content">
                    <span className="action-label">Current Action</span>
                    <span className="action-text">{agentStatus?.currentAction}</span>
                </div>
            </div>

            {/* Main Grid */}
            <div className="detail-grid">
                {/* Performance Chart */}
                <div className="detail-card glass-card">
                    <h3 className="detail-card-title">Performance Trend</h3>
                    <div className="chart-container">
                        <ResponsiveContainer width="100%" height={250}>
                            <AreaChart data={chartData}>
                                <defs>
                                    <linearGradient id="chartGrad" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="0%" stopColor={agentColor} stopOpacity={0.3} />
                                        <stop offset="100%" stopColor={agentColor} stopOpacity={0} />
                                    </linearGradient>
                                </defs>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                                <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 11 }} />
                                <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827', border: '1px solid rgba(148,163,184,0.15)',
                                        borderRadius: '8px', fontSize: '0.8rem', color: '#f1f5f9',
                                    }}
                                />
                                <Area
                                    type="monotone" dataKey="value"
                                    stroke={agentColor} fill="url(#chartGrad)" strokeWidth={2}
                                />
                            </AreaChart>
                        </ResponsiveContainer>
                    </div>
                </div>

                {/* Metrics Grid */}
                <div className="detail-card glass-card">
                    <h3 className="detail-card-title">Key Metrics</h3>
                    <div className="metrics-grid">
                        {profile.metrics.map((metric, i) => (
                            <div key={i} className="metric-item">
                                <span className="metric-label">{metric}</span>
                                <span className="metric-value" style={{ color: agentColor }}>
                                    {[92, 78, 85, 91][i]}%
                                </span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Recent Findings */}
                <div className="detail-card glass-card">
                    <h3 className="detail-card-title">
                        <Activity size={15} /> Recent Findings
                    </h3>
                    <div className="findings-list">
                        {agentActivities.filter(a => a.type === 'finding').slice(0, 8).map((act, i) => (
                            <div key={act.id} className="finding-item">
                                <span className={`severity-badge ${severityClass[act.severity]}`}>{act.severity}</span>
                                <span className="finding-text">{act.text}</span>
                                <span className="finding-time">
                                    {new Date(act.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                                </span>
                            </div>
                        ))}
                        {agentActivities.filter(a => a.type === 'finding').length === 0 && (
                            <div className="empty-state">No findings yet — agent is initializing...</div>
                        )}
                    </div>
                </div>

                {/* Communications with other agents */}
                <div className="detail-card glass-card">
                    <h3 className="detail-card-title">
                        <MessageSquare size={15} /> Communications
                    </h3>
                    <div className="comms-detail-list">
                        {agentComms.map(comm => {
                            const fromProfile = AGENT_PROFILES[comm.from];
                            const toProfile = AGENT_PROFILES[comm.to];
                            const isSender = comm.from === id;
                            return (
                                <div key={comm.id} className={`comm-detail-item ${isSender ? 'sent' : 'received'}`}>
                                    <div className="comm-detail-header">
                                        <span style={{ color: isSender ? profile.color : fromProfile?.color }}>
                                            {isSender ? 'To ' : 'From '}
                                        </span>
                                        <span style={{ color: isSender ? toProfile?.color : fromProfile?.color }}>
                                            {isSender ? toProfile?.name : fromProfile?.name}
                                        </span>
                                    </div>
                                    <div className="comm-detail-msg">{comm.message}</div>
                                </div>
                            );
                        })}
                        {agentComms.length === 0 && (
                            <div className="empty-state">No cross-agent communications yet...</div>
                        )}
                    </div>
                </div>
            </div>

            {/* Escalations */}
            {agentEscalations.length > 0 && (
                <>
                    <h3 className="section-title-lg">
                        <AlertTriangle size={16} style={{ color: 'var(--critical)' }} />
                        Escalation History
                    </h3>
                    <div className="escalation-timeline glass-card">
                        {agentEscalations.map(esc => (
                            <div key={esc.id} className="esc-timeline-item">
                                <div className="esc-timeline-dot" style={{
                                    backgroundColor: esc.severity === 'critical' ? 'var(--critical)' : 'var(--high)'
                                }} />
                                <div className="esc-timeline-content">
                                    <div className="esc-timeline-header">
                                        <span className={`severity-badge ${severityClass[esc.severity]}`}>{esc.severity}</span>
                                        <span className="esc-timeline-status">{esc.status}</span>
                                        <span className="esc-timeline-time">
                                            {new Date(esc.timestamp).toLocaleTimeString()}
                                        </span>
                                    </div>
                                    <p className="esc-timeline-title">{esc.title}</p>
                                    <p className="esc-timeline-context">{esc.context}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </>
            )}
        </div>
    );
}
