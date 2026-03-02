/* Topbar.jsx — System status bar with escalation counter and live clock */

import React, { useState, useEffect } from 'react';
import { useAgentContext } from '../../context/AgentContext.jsx';
import { Bell, Shield, Zap, Clock } from 'lucide-react';
import './Topbar.css';

export default function Topbar() {
    const { state } = useAgentContext();
    const [time, setTime] = useState(new Date());

    useEffect(() => {
        const timer = setInterval(() => setTime(new Date()), 1000);
        return () => clearInterval(timer);
    }, []);

    const pendingEscalations = state.escalations.filter(e => e.status === 'pending').length;
    const activeAgents = Object.values(state.agentStatuses).filter(
        s => s.status === 'monitoring' || s.status === 'investigating'
    ).length;

    const recentActivity = state.activities.length > 0
        ? state.activities[0]
        : null;

    return (
        <header className="topbar">
            <div className="topbar-left">
                <div className="topbar-status-group">
                    <div className="status-chip active">
                        <Zap size={13} />
                        <span>{activeAgents}/4 Agents Active</span>
                    </div>
                    <div className="status-chip">
                        <Shield size={13} />
                        <span>System Healthy</span>
                    </div>
                </div>
                {recentActivity && (
                    <div className="topbar-latest" key={recentActivity.id}>
                        <span className="latest-label">Latest:</span>
                        <span className="latest-text">{recentActivity.text?.slice(0, 80)}{recentActivity.text?.length > 80 ? '...' : ''}</span>
                    </div>
                )}
            </div>

            <div className="topbar-right">
                <button className="topbar-btn notification-btn">
                    <Bell size={18} />
                    {pendingEscalations > 0 && (
                        <span className="notification-count">{pendingEscalations}</span>
                    )}
                </button>
                <div className="topbar-clock">
                    <Clock size={14} />
                    <span>{time.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}</span>
                </div>
            </div>
        </header>
    );
}
