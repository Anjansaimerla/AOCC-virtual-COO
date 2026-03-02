/* App.jsx — Root component with routing shell */

import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AgentProvider } from './context/AgentContext.jsx';
import Sidebar from './components/Layout/Sidebar.jsx';
import Topbar from './components/Layout/Topbar.jsx';
import Dashboard from './pages/Dashboard/Dashboard.jsx';
import AgentDetail from './pages/AgentDetail/AgentDetail.jsx';
import AllAgents from './pages/AllAgents/AllAgents.jsx';
import Escalations from './pages/Escalations/Escalations.jsx';
import Communications from './pages/Communications/Communications.jsx';
import Analytics from './pages/Analytics/Analytics.jsx';

export default function App() {
    return (
        <BrowserRouter>
            <AgentProvider>
                <div className="app-layout">
                    <Sidebar />
                    <Topbar />
                    <main className="page-content">
                        <Routes>
                            <Route path="/" element={<Dashboard />} />
                            <Route path="/agents" element={<AllAgents />} />
                            <Route path="/agent/:id" element={<AgentDetail />} />
                            <Route path="/escalations" element={<Escalations />} />
                            <Route path="/communications" element={<Communications />} />
                            <Route path="/analytics" element={<Analytics />} />
                        </Routes>
                    </main>
                </div>
            </AgentProvider>
        </BrowserRouter>
    );
}
