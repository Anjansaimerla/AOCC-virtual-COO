/* Communications.jsx — Full inter-agent communication history */

import React, { useState } from 'react';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, AGENT_IDS, getAgentColor } from '../../engine/agentProfiles.js';
import { MessageSquare, Filter, ArrowRight } from 'lucide-react';
import './Communications.css';

export default function Communications() {
    const { state } = useAgentContext();
    const [filterAgent, setFilterAgent] = useState('all');

    const filtered = state.communications.filter(c => {
        if (filterAgent === 'all') return true;
        return c.from === filterAgent || c.to === filterAgent;
    });

    // Stats
    const commCounts = {};
    AGENT_IDS.forEach(id => {
        commCounts[id] = {
            sent: state.communications.filter(c => c.from === id).length,
            received: state.communications.filter(c => c.to === id).length,
        };
    });

    return (
        <div className="comms-page">
            <div className="page-header">
                <h1 className="page-title">
                    <span className="text-gradient">Agent Communications</span>
                </h1>
                <p className="page-subtitle">Real-time inter-agent messages and cross-alerts</p>
            </div>

            {/* Agent Communication Stats */}
            <div className="comms-stats grid-4">
                {AGENT_IDS.map(id => {
                    const profile = AGENT_PROFILES[id];
                    const color = getAgentColor(id);
                    return (
                        <div
                            key={id}
                            className={`comms-stat-card glass-card ${filterAgent === id ? 'selected' : ''}`}
                            style={{ '--stat-color': color }}
                            onClick={() => setFilterAgent(filterAgent === id ? 'all' : id)}
                        >
                            <span className="comms-stat-name" style={{ color }}>{profile.emoji} {profile.name}</span>
                            <div className="comms-stat-nums">
                                <span className="comms-stat-sent">↑ {commCounts[id].sent} sent</span>
                                <span className="comms-stat-recv">↓ {commCounts[id].received} recv</span>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Filter */}
            <div className="comms-filter-bar">
                <Filter size={14} />
                <button
                    className={`filter-btn ${filterAgent === 'all' ? 'active' : ''}`}
                    onClick={() => setFilterAgent('all')}
                >
                    All
                </button>
                {AGENT_IDS.map(id => (
                    <button
                        key={id}
                        className={`filter-btn ${filterAgent === id ? 'active' : ''}`}
                        style={filterAgent === id ? { borderColor: getAgentColor(id), color: getAgentColor(id) } : {}}
                        onClick={() => setFilterAgent(id)}
                    >
                        {AGENT_PROFILES[id].name}
                    </button>
                ))}
            </div>

            {/* Messages */}
            <div className="comms-messages">
                {filtered.map((comm, i) => {
                    const fromProfile = AGENT_PROFILES[comm.from];
                    const toProfile = AGENT_PROFILES[comm.to];
                    const fromColor = getAgentColor(comm.from);
                    const toColor = getAgentColor(comm.to);

                    return (
                        <div key={comm.id} className="comm-msg glass-card" style={{ animationDelay: `${i * 0.03}s` }}>
                            <div className="comm-msg-route">
                                <div className="comm-msg-agent" style={{ '--ag-color': fromColor }}>
                                    <span className="comm-msg-emoji">{fromProfile?.emoji}</span>
                                    <span className="comm-msg-name" style={{ color: fromColor }}>{fromProfile?.name}</span>
                                </div>
                                <div className="comm-msg-arrow">
                                    <ArrowRight size={16} />
                                </div>
                                <div className="comm-msg-agent" style={{ '--ag-color': toColor }}>
                                    <span className="comm-msg-emoji">{toProfile?.emoji}</span>
                                    <span className="comm-msg-name" style={{ color: toColor }}>{toProfile?.name}</span>
                                </div>
                                <span className="comm-msg-time">
                                    {new Date(comm.timestamp).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                                </span>
                            </div>
                            <div className="comm-msg-body">
                                <MessageSquare size={14} className="comm-msg-icon" />
                                <p>{comm.message}</p>
                            </div>
                        </div>
                    );
                })}

                {filtered.length === 0 && (
                    <div className="empty-state glass-card">
                        <MessageSquare size={32} style={{ color: 'var(--text-muted)', marginBottom: '12px' }} />
                        <p>No communications to display.</p>
                    </div>
                )}
            </div>
        </div>
    );
}
