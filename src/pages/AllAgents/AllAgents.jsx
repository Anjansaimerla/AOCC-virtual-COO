/* AllAgents.jsx — Overview of all 4 agents */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, AGENT_IDS, getAgentColor } from '../../engine/agentProfiles.js';
import { AreaChart, Area, ResponsiveContainer } from 'recharts';
import { Activity, TrendingUp, Headphones, DollarSign, ChevronRight } from 'lucide-react';
import './AllAgents.css';

const iconMap = { Activity, TrendingUp, Headphones, DollarSign };

const statusLabels = {
    monitoring: 'Monitoring', investigating: 'Investigating',
    escalating: 'Escalating', idle: 'Idle',
};

export default function AllAgents() {
    const { state } = useAgentContext();
    const navigate = useNavigate();

    return (
        <div className="all-agents">
            <div className="page-header">
                <h1 className="page-title">
                    <span className="text-gradient">All Agents</span>
                </h1>
                <p className="page-subtitle">Overview of all AI agent operations and performance</p>
            </div>

            <div className="agents-grid">
                {AGENT_IDS.map((id, i) => {
                    const profile = AGENT_PROFILES[id];
                    const agentStatus = state.agentStatuses[id];
                    const kpi = state.kpis[id];
                    const Icon = iconMap[profile.icon];
                    const color = getAgentColor(id);
                    const chartData = kpi.trend.map((v, idx) => ({ v }));
                    const recentFindings = state.activities
                        .filter(a => a.agentId === id && a.type === 'finding')
                        .slice(0, 3);

                    return (
                        <div
                            key={id}
                            className="agent-overview-card glass-card"
                            style={{ animationDelay: `${i * 0.1}s`, '--card-color': color }}
                            onClick={() => navigate(`/agent/${id}`)}
                        >
                            <div className="ao-header">
                                <div className="ao-avatar" style={{ background: profile.bgColor, borderColor: profile.borderColor }}>
                                    {Icon && <Icon size={24} style={{ color: profile.color }} />}
                                </div>
                                <div className="ao-info">
                                    <h3 className="ao-name">{profile.name}</h3>
                                    <span className="ao-role">{profile.role}</span>
                                </div>
                                <span className={`agent-status-badge status-${agentStatus?.status}`}>
                                    {statusLabels[agentStatus?.status]}
                                </span>
                            </div>

                            <p className="ao-desc">{profile.description}</p>

                            <div className="ao-action-bar">
                                <div className="ao-action-dot" style={{ backgroundColor: color }} />
                                <span className="ao-action-text">{agentStatus?.currentAction}</span>
                            </div>

                            <div className="ao-chart">
                                <ResponsiveContainer width="100%" height={60}>
                                    <AreaChart data={chartData}>
                                        <defs>
                                            <linearGradient id={`ao-grad-${id}`} x1="0" y1="0" x2="0" y2="1">
                                                <stop offset="0%" stopColor={color} stopOpacity={0.2} />
                                                <stop offset="100%" stopColor={color} stopOpacity={0} />
                                            </linearGradient>
                                        </defs>
                                        <Area type="monotone" dataKey="v" stroke={color} fill={`url(#ao-grad-${id})`} strokeWidth={1.5} dot={false} />
                                    </AreaChart>
                                </ResponsiveContainer>
                            </div>

                            <div className="ao-findings">
                                <span className="ao-findings-label">Recent Findings</span>
                                {recentFindings.map(f => (
                                    <div key={f.id} className="ao-finding-item">
                                        <span className={`severity-badge sev-${f.severity}`}>{f.severity}</span>
                                        <span className="ao-finding-text">{f.text}</span>
                                    </div>
                                ))}
                                {recentFindings.length === 0 && (
                                    <span className="ao-no-findings">Scanning...</span>
                                )}
                            </div>

                            <div className="ao-footer">
                                <span className="ao-view-detail">View Details <ChevronRight size={14} /></span>
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
}
