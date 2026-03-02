/* Sidebar.jsx — Navigation with agent status indicators */

import React from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { AGENT_PROFILES, AGENT_IDS } from '../../engine/agentProfiles.js';
import {
    LayoutDashboard, Users, AlertTriangle, MessageSquare,
    BarChart3, Activity, TrendingUp, Headphones, DollarSign, Cpu
} from 'lucide-react';
import './Sidebar.css';

const iconMap = { Activity, TrendingUp, Headphones, DollarSign };

const navItems = [
    { path: '/', label: 'Dashboard', icon: LayoutDashboard },
    { path: '/agents', label: 'All Agents', icon: Users },
    { path: '/escalations', label: 'Escalations', icon: AlertTriangle },
    { path: '/communications', label: 'Communications', icon: MessageSquare },
    { path: '/analytics', label: 'Analytics', icon: BarChart3 },
];

const statusColors = {
    monitoring: 'var(--low)',
    investigating: 'var(--medium)',
    escalating: 'var(--critical)',
    idle: 'var(--text-muted)',
};

export default function Sidebar() {
    const { state } = useAgentContext();
    const location = useLocation();
    const pendingEscalations = state.escalations.filter(e => e.status === 'pending').length;

    return (
        <aside className="sidebar">
            <div className="sidebar-brand">
                <div className="brand-icon">
                    <Cpu size={22} />
                </div>
                <div className="brand-text">
                    <span className="brand-name">AOCC</span>
                    <span className="brand-subtitle">Virtual COO</span>
                </div>
            </div>

            <nav className="sidebar-nav">
                <div className="nav-section-label">Main</div>
                {navItems.map(item => (
                    <NavLink
                        key={item.path}
                        to={item.path}
                        className={({ isActive }) => `nav-item ${isActive ? 'active' : ''}`}
                        end={item.path === '/'}
                    >
                        <item.icon size={18} />
                        <span>{item.label}</span>
                        {item.path === '/escalations' && pendingEscalations > 0 && (
                            <span className="nav-badge">{pendingEscalations}</span>
                        )}
                    </NavLink>
                ))}

                <div className="nav-section-label" style={{ marginTop: '24px' }}>Agents</div>
                {AGENT_IDS.map(id => {
                    const profile = AGENT_PROFILES[id];
                    const agentStatus = state.agentStatuses[id];
                    const Icon = iconMap[profile.icon];

                    return (
                        <NavLink
                            key={id}
                            to={`/agent/${id}`}
                            className={({ isActive }) => `nav-item agent-nav-item ${isActive ? 'active' : ''}`}
                        >
                            <div className="agent-nav-icon" style={{ color: profile.color }}>
                                {Icon && <Icon size={16} />}
                            </div>
                            <span>{profile.name}</span>
                            <span
                                className="agent-status-dot"
                                style={{
                                    backgroundColor: statusColors[agentStatus?.status] || statusColors.idle,
                                    boxShadow: `0 0 8px ${statusColors[agentStatus?.status] || statusColors.idle}`,
                                }}
                            />
                        </NavLink>
                    );
                })}
            </nav>

            <div className="sidebar-footer">
                <div className="system-status">
                    <div className="system-status-dot" />
                    <span>All Systems Operational</span>
                </div>
            </div>
        </aside>
    );
}
