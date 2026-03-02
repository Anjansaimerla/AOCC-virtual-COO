/* agentEngine.js — Simulation engine that drives autonomous agent behavior */

import { AGENT_PROFILES, AGENT_IDS } from './agentProfiles.js';

const randomItem = (arr) => arr[Math.floor(Math.random() * arr.length)];
const randomBetween = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;

const STATES = ['idle', 'monitoring', 'investigating', 'reporting', 'escalating'];

class AgentSimulation {
    constructor(dispatch) {
        this.dispatch = dispatch;
        this.intervals = [];
        this.agentStates = {};
        AGENT_IDS.forEach(id => {
            this.agentStates[id] = {
                state: 'monitoring',
                currentAction: AGENT_PROFILES[id].actions[0],
                confidence: 85,
            };
        });
    }

    start() {
        // Each agent runs on its own interval with slight offsets for realism
        AGENT_IDS.forEach((id, idx) => {
            // Action updates (frequent)
            const actionInterval = setInterval(() => {
                this.tickAction(id);
            }, randomBetween(3000, 5000) + idx * 800);

            // Finding generation (moderate)
            const findingInterval = setInterval(() => {
                this.tickFinding(id);
            }, randomBetween(6000, 10000) + idx * 1200);

            // Cross-agent communication (less frequent)
            const commInterval = setInterval(() => {
                this.tickCommunication(id);
            }, randomBetween(12000, 18000) + idx * 2000);

            // KPI updates
            const kpiInterval = setInterval(() => {
                this.tickKPI(id);
            }, randomBetween(4000, 7000) + idx * 500);

            this.intervals.push(actionInterval, findingInterval, commInterval, kpiInterval);
        });

        // Escalation checks
        const escalationInterval = setInterval(() => {
            this.checkEscalations();
        }, randomBetween(15000, 25000));
        this.intervals.push(escalationInterval);
    }

    stop() {
        this.intervals.forEach(clearInterval);
        this.intervals = [];
    }

    tickAction(agentId) {
        const profile = AGENT_PROFILES[agentId];
        const newAction = randomItem(profile.actions);
        const newState = randomItem(['monitoring', 'monitoring', 'investigating', 'monitoring']);

        this.agentStates[agentId] = {
            ...this.agentStates[agentId],
            state: newState,
            currentAction: newAction,
        };

        this.dispatch({
            type: 'UPDATE_AGENT_STATUS',
            payload: {
                agentId,
                status: newState,
                currentAction: newAction,
            }
        });
    }

    tickFinding(agentId) {
        const profile = AGENT_PROFILES[agentId];
        const finding = randomItem(profile.findings);

        this.dispatch({
            type: 'ADD_ACTIVITY',
            payload: {
                id: Date.now() + '-' + agentId + '-' + Math.random().toString(36).slice(2),
                agentId,
                type: 'finding',
                text: finding.text,
                severity: finding.severity,
                timestamp: new Date().toISOString(),
            }
        });

        // High severity findings change agent state
        if (finding.severity === 'critical' || finding.severity === 'high') {
            this.agentStates[agentId].state = 'investigating';
            this.dispatch({
                type: 'UPDATE_AGENT_STATUS',
                payload: {
                    agentId,
                    status: 'investigating',
                    currentAction: `Investigating: ${finding.text.slice(0, 60)}...`,
                }
            });
        }
    }

    tickCommunication(agentId) {
        const profile = AGENT_PROFILES[agentId];
        const alert = randomItem(profile.crossAlerts);

        this.dispatch({
            type: 'ADD_COMMUNICATION',
            payload: {
                id: Date.now() + '-comm-' + Math.random().toString(36).slice(2),
                from: agentId,
                to: alert.to,
                message: alert.message,
                timestamp: new Date().toISOString(),
            }
        });

        this.dispatch({
            type: 'ADD_ACTIVITY',
            payload: {
                id: Date.now() + '-xcom-' + Math.random().toString(36).slice(2),
                agentId,
                type: 'communication',
                text: `→ ${AGENT_PROFILES[alert.to].name}: ${alert.message}`,
                severity: 'info',
                timestamp: new Date().toISOString(),
            }
        });
    }

    tickKPI(agentId) {
        this.dispatch({
            type: 'UPDATE_KPI',
            payload: { agentId }
        });
    }

    checkEscalations() {
        const agentId = randomItem(AGENT_IDS);
        const profile = AGENT_PROFILES[agentId];
        const criticalFindings = profile.findings.filter(f => f.severity === 'critical' || f.severity === 'high');

        if (criticalFindings.length > 0 && Math.random() > 0.4) {
            const finding = randomItem(criticalFindings);

            this.dispatch({
                type: 'ADD_ESCALATION',
                payload: {
                    id: Date.now() + '-esc-' + Math.random().toString(36).slice(2),
                    agentId,
                    title: finding.text,
                    severity: finding.severity,
                    status: 'pending',
                    timestamp: new Date().toISOString(),
                    context: `${profile.name} detected this issue during routine monitoring and determined it requires human attention.`,
                }
            });

            this.agentStates[agentId].state = 'escalating';
            this.dispatch({
                type: 'UPDATE_AGENT_STATUS',
                payload: {
                    agentId,
                    status: 'escalating',
                    currentAction: `Escalating: ${finding.text.slice(0, 50)}...`,
                }
            });

            // Agent returns to monitoring after a brief escalation period
            setTimeout(() => {
                this.dispatch({
                    type: 'UPDATE_AGENT_STATUS',
                    payload: {
                        agentId,
                        status: 'monitoring',
                        currentAction: randomItem(profile.actions),
                    }
                });
            }, 5000);
        }
    }
}

export default AgentSimulation;
