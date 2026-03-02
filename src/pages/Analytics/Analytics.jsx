/* Analytics.jsx — System-wide analytics and charts */

import React from 'react';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, AGENT_IDS, getAgentColor } from '../../engine/agentProfiles.js';
import {
    BarChart, Bar, PieChart, Pie, Cell, LineChart, Line,
    AreaChart, Area, ResponsiveContainer, CartesianGrid,
    XAxis, YAxis, Tooltip, Legend
} from 'recharts';
import { BarChart3, TrendingUp, PieChart as PieIcon, Activity } from 'lucide-react';
import './Analytics.css';

export default function Analytics() {
    const { state } = useAgentContext();

    // 1) Agent performance comparison
    const performanceData = AGENT_IDS.map(id => {
        const profile = AGENT_PROFILES[id];
        const findings = state.activities.filter(a => a.agentId === id && a.type === 'finding').length;
        const comms = state.communications.filter(c => c.from === id).length;
        const escalations = state.escalations.filter(e => e.agentId === id).length;
        return {
            name: profile.name.replace(' Agent', ''),
            Findings: findings,
            Communications: comms,
            Escalations: escalations,
            color: getAgentColor(id),
        };
    });

    // 2) Severity distribution
    const severityCounts = { critical: 0, high: 0, medium: 0, low: 0 };
    state.activities.filter(a => a.type === 'finding').forEach(a => {
        if (severityCounts[a.severity] !== undefined) severityCounts[a.severity]++;
    });
    const severityData = [
        { name: 'Critical', value: severityCounts.critical, color: '#ef4444' },
        { name: 'High', value: severityCounts.high, color: '#f97316' },
        { name: 'Medium', value: severityCounts.medium, color: '#eab308' },
        { name: 'Low', value: severityCounts.low, color: '#22c55e' },
    ];

    // 3) Escalation resolution rate
    const resolved = state.escalations.filter(e => e.status === 'resolved').length;
    const dismissed = state.escalations.filter(e => e.status === 'dismissed').length;
    const pending = state.escalations.filter(e => e.status === 'pending').length;
    const resolutionData = [
        { name: 'Resolved', value: resolved, color: '#22c55e' },
        { name: 'Dismissed', value: dismissed, color: '#64748b' },
        { name: 'Pending', value: pending, color: '#eab308' },
    ];

    // 4) Activity timeline (simulate over last 12 periods)
    const timelineData = Array.from({ length: 12 }, (_, i) => ({
        name: `T${i + 1}`,
        Ops: Math.floor(Math.random() * 20) + 5,
        Sales: Math.floor(Math.random() * 15) + 3,
        Support: Math.floor(Math.random() * 18) + 4,
        Finance: Math.floor(Math.random() * 12) + 2,
    }));

    // 5) System summary stats
    const totalFindings = state.activities.filter(a => a.type === 'finding').length;
    const totalComms = state.communications.length;
    const totalEscalations = state.escalations.length;
    const resolutionRate = totalEscalations > 0
        ? Math.round((resolved / totalEscalations) * 100)
        : 0;

    return (
        <div className="analytics-page">
            <div className="page-header">
                <h1 className="page-title">
                    <span className="text-gradient">Analytics & Insights</span>
                </h1>
                <p className="page-subtitle">System-wide performance metrics and trend analysis</p>
            </div>

            {/* Summary Stats */}
            <div className="analytics-stats grid-4">
                <div className="analytics-stat glass-card">
                    <Activity size={20} style={{ color: 'var(--accent)' }} />
                    <div className="stat-content">
                        <div className="stat-value">{totalFindings}</div>
                        <div className="stat-label">Total Findings</div>
                    </div>
                </div>
                <div className="analytics-stat glass-card">
                    <BarChart3 size={20} style={{ color: 'var(--support-color)' }} />
                    <div className="stat-content">
                        <div className="stat-value">{totalComms}</div>
                        <div className="stat-label">Agent Messages</div>
                    </div>
                </div>
                <div className="analytics-stat glass-card">
                    <TrendingUp size={20} style={{ color: 'var(--sales-color)' }} />
                    <div className="stat-content">
                        <div className="stat-value">{totalEscalations}</div>
                        <div className="stat-label">Escalations</div>
                    </div>
                </div>
                <div className="analytics-stat glass-card">
                    <PieIcon size={20} style={{ color: 'var(--low)' }} />
                    <div className="stat-content">
                        <div className="stat-value">{resolutionRate}%</div>
                        <div className="stat-label">Resolution Rate</div>
                    </div>
                </div>
            </div>

            {/* Charts Grid */}
            <div className="charts-grid">
                {/* Agent Performance Comparison */}
                <div className="chart-card glass-card">
                    <h3 className="chart-title">
                        <BarChart3 size={16} /> Agent Performance Comparison
                    </h3>
                    <ResponsiveContainer width="100%" height={280}>
                        <BarChart data={performanceData} barGap={4}>
                            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                            <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 12 }} />
                            <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                            <Tooltip
                                contentStyle={{
                                    background: '#111827', border: '1px solid rgba(148,163,184,0.15)',
                                    borderRadius: '8px', fontSize: '0.8rem', color: '#f1f5f9'
                                }}
                            />
                            <Legend wrapperStyle={{ fontSize: '0.75rem', color: '#94a3b8' }} />
                            <Bar dataKey="Findings" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                            <Bar dataKey="Communications" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                            <Bar dataKey="Escalations" fill="#f43f5e" radius={[4, 4, 0, 0]} />
                        </BarChart>
                    </ResponsiveContainer>
                </div>

                {/* Activity Timeline */}
                <div className="chart-card glass-card">
                    <h3 className="chart-title">
                        <Activity size={16} /> Activity Timeline
                    </h3>
                    <ResponsiveContainer width="100%" height={280}>
                        <AreaChart data={timelineData}>
                            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.08)" />
                            <XAxis dataKey="name" tick={{ fill: '#64748b', fontSize: 11 }} />
                            <YAxis tick={{ fill: '#64748b', fontSize: 11 }} />
                            <Tooltip
                                contentStyle={{
                                    background: '#111827', border: '1px solid rgba(148,163,184,0.15)',
                                    borderRadius: '8px', fontSize: '0.8rem', color: '#f1f5f9'
                                }}
                            />
                            <Legend wrapperStyle={{ fontSize: '0.75rem', color: '#94a3b8' }} />
                            <Area type="monotone" dataKey="Ops" stroke="#10b981" fill="rgba(16,185,129,0.1)" strokeWidth={2} />
                            <Area type="monotone" dataKey="Sales" stroke="#f59e0b" fill="rgba(245,158,11,0.1)" strokeWidth={2} />
                            <Area type="monotone" dataKey="Support" stroke="#8b5cf6" fill="rgba(139,92,246,0.1)" strokeWidth={2} />
                            <Area type="monotone" dataKey="Finance" stroke="#f43f5e" fill="rgba(244,63,94,0.1)" strokeWidth={2} />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>

                {/* Severity Distribution */}
                <div className="chart-card glass-card">
                    <h3 className="chart-title">
                        <PieIcon size={16} /> Severity Distribution
                    </h3>
                    <div className="pie-container">
                        <ResponsiveContainer width="100%" height={250}>
                            <PieChart>
                                <Pie
                                    data={severityData}
                                    cx="50%" cy="50%"
                                    innerRadius={60} outerRadius={95}
                                    paddingAngle={3}
                                    dataKey="value"
                                >
                                    {severityData.map((entry, index) => (
                                        <Cell key={index} fill={entry.color} />
                                    ))}
                                </Pie>
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827', border: '1px solid rgba(148,163,184,0.15)',
                                        borderRadius: '8px', fontSize: '0.8rem', color: '#f1f5f9'
                                    }}
                                />
                            </PieChart>
                        </ResponsiveContainer>
                        <div className="pie-legend">
                            {severityData.map(d => (
                                <div key={d.name} className="pie-legend-item">
                                    <span className="pie-dot" style={{ backgroundColor: d.color }} />
                                    <span className="pie-label">{d.name}</span>
                                    <span className="pie-value">{d.value}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>

                {/* Escalation Resolution */}
                <div className="chart-card glass-card">
                    <h3 className="chart-title">
                        <TrendingUp size={16} /> Escalation Status
                    </h3>
                    <div className="pie-container">
                        <ResponsiveContainer width="100%" height={250}>
                            <PieChart>
                                <Pie
                                    data={resolutionData}
                                    cx="50%" cy="50%"
                                    innerRadius={60} outerRadius={95}
                                    paddingAngle={3}
                                    dataKey="value"
                                >
                                    {resolutionData.map((entry, index) => (
                                        <Cell key={index} fill={entry.color} />
                                    ))}
                                </Pie>
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827', border: '1px solid rgba(148,163,184,0.15)',
                                        borderRadius: '8px', fontSize: '0.8rem', color: '#f1f5f9'
                                    }}
                                />
                            </PieChart>
                        </ResponsiveContainer>
                        <div className="pie-legend">
                            {resolutionData.map(d => (
                                <div key={d.name} className="pie-legend-item">
                                    <span className="pie-dot" style={{ backgroundColor: d.color }} />
                                    <span className="pie-label">{d.name}</span>
                                    <span className="pie-value">{d.value}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
