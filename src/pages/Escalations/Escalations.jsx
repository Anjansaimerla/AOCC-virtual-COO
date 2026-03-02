/* Escalations.jsx — Human intervention queue */

import React, { useState } from 'react';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, getAgentColor } from '../../engine/agentProfiles.js';
import { resolveEscalation, dismissEscalation } from '../../engine/apiService.js';
import { AlertTriangle, CheckCircle, XCircle, Clock, Filter } from 'lucide-react';
import './Escalations.css';

const severityOrder = { critical: 0, high: 1, medium: 2, low: 3 };

export default function Escalations() {
    const { state, dispatch } = useAgentContext();
    const [filter, setFilter] = useState('all'); // all, pending, resolved, dismissed

    const filtered = state.escalations
        .filter(e => filter === 'all' || e.status === filter)
        .sort((a, b) => {
            if (a.status === 'pending' && b.status !== 'pending') return -1;
            if (b.status === 'pending' && a.status !== 'pending') return 1;
            return (severityOrder[a.severity] ?? 3) - (severityOrder[b.severity] ?? 3);
        });

    const pending = state.escalations.filter(e => e.status === 'pending').length;
    const resolved = state.escalations.filter(e => e.status === 'resolved').length;

    return (
        <div className="escalations-page">
            <div className="page-header">
                <h1 className="page-title">
                    <span className="text-gradient">Escalation Center</span>
                </h1>
                <p className="page-subtitle">Issues requiring human attention and decision-making</p>
            </div>

            {/* Stats */}
            <div className="esc-stats">
                <div className="esc-stat-card glass-card">
                    <AlertTriangle size={20} style={{ color: 'var(--critical)' }} />
                    <div>
                        <div className="esc-stat-value">{pending}</div>
                        <div className="esc-stat-label">Pending</div>
                    </div>
                </div>
                <div className="esc-stat-card glass-card">
                    <CheckCircle size={20} style={{ color: 'var(--low)' }} />
                    <div>
                        <div className="esc-stat-value">{resolved}</div>
                        <div className="esc-stat-label">Resolved</div>
                    </div>
                </div>
                <div className="esc-stat-card glass-card">
                    <Clock size={20} style={{ color: 'var(--medium)' }} />
                    <div>
                        <div className="esc-stat-value">{state.escalations.length}</div>
                        <div className="esc-stat-label">Total</div>
                    </div>
                </div>
            </div>

            {/* Filters */}
            <div className="esc-filters">
                <Filter size={14} />
                {['all', 'pending', 'resolved', 'dismissed'].map(f => (
                    <button
                        key={f}
                        className={`filter-btn ${filter === f ? 'active' : ''}`}
                        onClick={() => setFilter(f)}
                    >
                        {f}
                    </button>
                ))}
            </div>

            {/* Escalation List */}
            <div className="esc-list">
                {filtered.map((esc, i) => {
                    const profile = AGENT_PROFILES[esc.agentId];
                    const color = getAgentColor(esc.agentId);

                    return (
                        <div
                            key={esc.id}
                            className={`esc-card glass-card ${esc.status}`}
                            style={{ animationDelay: `${i * 0.05}s`, '--esc-color': color }}
                        >
                            <div className="esc-card-left">
                                <div className={`esc-severity-bar sev-bg-${esc.severity}`} />
                                <div className="esc-card-content">
                                    <div className="esc-card-header">
                                        <span className={`severity-badge sev-${esc.severity}`}>{esc.severity}</span>
                                        <span className="esc-source" style={{ color }}>{profile?.emoji} {profile?.name}</span>
                                        <span className={`esc-status-tag ${esc.status}`}>{esc.status}</span>
                                        <span className="esc-time">
                                            {new Date(esc.timestamp).toLocaleTimeString('en-US', {
                                                hour: '2-digit', minute: '2-digit'
                                            })}
                                        </span>
                                    </div>
                                    <h3 className="esc-title">{esc.title}</h3>
                                    <p className="esc-context">{esc.context}</p>
                                </div>
                            </div>

                            {esc.status === 'pending' && (
                                <div className="esc-actions">
                                    <button
                                        className="esc-action-btn resolve"
                                        onClick={async (e) => {
                                            e.stopPropagation();
                                            // Optimistic update
                                            dispatch({ type: 'RESOLVE_ESCALATION', payload: { id: esc.id } });
                                            if (esc.agentId === 'ops') await resolveEscalation(esc.id, "Resolved via UI");
                                        }}
                                    >
                                        <CheckCircle size={14} /> Resolve
                                    </button>
                                    <button
                                        className="esc-action-btn dismiss"
                                        onClick={async (e) => {
                                            e.stopPropagation();
                                            // Optimistic update
                                            dispatch({ type: 'DISMISS_ESCALATION', payload: { id: esc.id } });
                                            if (esc.agentId === 'ops') await dismissEscalation(esc.id);
                                        }}
                                    >
                                        <XCircle size={14} /> Dismiss
                                    </button>
                                </div>
                            )}
                        </div>
                    );
                })}

                {filtered.length === 0 && (
                    <div className="empty-state glass-card">
                        <AlertTriangle size={32} style={{ color: 'var(--text-muted)', marginBottom: '12px' }} />
                        <p>No escalations matching this filter.</p>
                    </div>
                )}
            </div>
        </div>
    );
}
