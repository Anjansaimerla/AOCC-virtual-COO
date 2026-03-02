/* Agent Profiles — personality data, event templates, and color config for each AI agent */

export const AGENT_PROFILES = {
    ops: {
        id: 'ops',
        name: 'Ops Agent',
        role: 'Operations Monitor',
        description: 'Monitors tasks, detects bottlenecks, and tracks team velocity in real-time.',
        color: 'var(--ops-color)',
        bgColor: 'var(--ops-bg)',
        borderColor: 'var(--ops-border)',
        glow: 'var(--ops-glow)',
        icon: 'Activity',
        emoji: '🟢',
        kpiLabel: 'Tasks Tracked',
        kpiUnit: '',
        metrics: ['Task Completion Rate', 'Bottleneck Count', 'Team Velocity', 'Sprint Burndown'],
        actions: [
            'Scanning active sprint tasks...',
            'Analyzing team velocity trends...',
            'Checking for resource bottlenecks...',
            'Reviewing deployment pipeline status...',
            'Monitoring server health metrics...',
            'Evaluating workload distribution...',
            'Auditing task dependency chains...',
            'Cross-checking milestone deadlines...',
        ],
        findings: [
            { text: 'Detected bottleneck in QA pipeline — 14 tasks blocked', severity: 'high' },
            { text: 'Sprint velocity down 18% from last week', severity: 'medium' },
            { text: 'Deployment pipeline healthy — all stages green', severity: 'low' },
            { text: 'Resource overallocation: Backend team at 120% capacity', severity: 'critical' },
            { text: 'Task #287 blocked for 3 days — no assignee update', severity: 'high' },
            { text: 'CI/CD build time improved by 22% after optimization', severity: 'low' },
            { text: 'Milestone "v2.5 Release" at risk — 8 tasks overdue', severity: 'critical' },
            { text: '3 team members have conflicting sprint assignments', severity: 'medium' },
        ],
        crossAlerts: [
            { to: 'support', message: 'High task backlog may impact ticket resolution SLAs' },
            { to: 'sales', message: 'Product release delayed to next week — update client timelines' },
            { to: 'finance', message: 'Resource overallocation may require additional contractor budget' },
        ]
    },

    sales: {
        id: 'sales',
        name: 'Sales Agent',
        role: 'Pipeline Analyst',
        description: 'Checks deal pipeline, flags stale follow-ups, and tracks conversion rates.',
        color: 'var(--sales-color)',
        bgColor: 'var(--sales-bg)',
        borderColor: 'var(--sales-border)',
        glow: 'var(--sales-glow)',
        icon: 'TrendingUp',
        emoji: '🟡',
        kpiLabel: 'Pipeline Value',
        kpiUnit: '$',
        metrics: ['Pipeline Value', 'Conversion Rate', 'Follow-up Rate', 'Avg Deal Size'],
        actions: [
            'Scanning deal pipeline for stale opportunities...',
            'Analyzing conversion funnel metrics...',
            'Checking follow-up compliance rates...',
            'Reviewing proposal response times...',
            'Identifying high-risk deals nearing close date...',
            'Tracking competitor mention frequency...',
            'Evaluating sales team performance trends...',
            'Auditing CRM data quality...',
        ],
        findings: [
            { text: '5 deals worth $340K have no follow-up in 7+ days', severity: 'high' },
            { text: 'Conversion rate up 12% this quarter — new record', severity: 'low' },
            { text: 'Enterprise prospect "Acme Corp" showing high engagement signals', severity: 'medium' },
            { text: '$180K deal at risk — client unresponsive for 10 days', severity: 'critical' },
            { text: 'Proposal response time averaging 4.2 hours — within SLA', severity: 'low' },
            { text: 'Q1 pipeline target 78% achieved with 6 weeks remaining', severity: 'medium' },
            { text: '3 deals missing required approval documentation', severity: 'high' },
            { text: 'Competitor "TechFlow" mentioned in 4 recent loss reports', severity: 'medium' },
        ],
        crossAlerts: [
            { to: 'finance', message: 'Large deal closing this month — expect $180K invoice' },
            { to: 'ops', message: 'New enterprise client onboarding will need dedicated resources' },
            { to: 'support', message: 'Enterprise prospect requesting pre-sales technical demo' },
        ]
    },

    support: {
        id: 'support',
        name: 'Support Agent',
        role: 'Ticket Resolver',
        description: 'Detects unresolved tickets, SLA breaches, and customer sentiment patterns.',
        color: 'var(--support-color)',
        bgColor: 'var(--support-bg)',
        borderColor: 'var(--support-border)',
        glow: 'var(--support-glow)',
        icon: 'Headphones',
        emoji: '🟣',
        kpiLabel: 'Open Tickets',
        kpiUnit: '',
        metrics: ['Resolution Time', 'SLA Compliance', 'Customer Satisfaction', 'First Response Time'],
        actions: [
            'Scanning for unresolved critical tickets...',
            'Analyzing customer sentiment trends...',
            'Checking SLA compliance across all tiers...',
            'Reviewing first-response time metrics...',
            'Identifying repeat issue patterns...',
            'Evaluating support team workload...',
            'Monitoring customer satisfaction scores...',
            'Auditing escalation response times...',
        ],
        findings: [
            { text: '12 tickets breaching SLA — oldest is 48 hours overdue', severity: 'critical' },
            { text: 'Customer satisfaction at 4.6/5 — above target', severity: 'low' },
            { text: 'Recurring bug reports for login flow — 23 tickets this week', severity: 'high' },
            { text: 'Enterprise client "MegaCorp" filed urgent P0 ticket', severity: 'critical' },
            { text: 'Average first response time: 14 minutes — excellent', severity: 'low' },
            { text: 'Negative sentiment spike in tickets from EU region', severity: 'high' },
            { text: 'Knowledge base article gaps causing 30% of repeat tickets', severity: 'medium' },
            { text: 'Weekend support coverage below 60% threshold', severity: 'medium' },
        ],
        crossAlerts: [
            { to: 'ops', message: 'Recurring login bug needs engineering priority — 23 tickets filed' },
            { to: 'sales', message: 'Enterprise client "MegaCorp" satisfaction dropping — account at risk' },
            { to: 'finance', message: 'SLA breaches may trigger penalty clauses worth $25K' },
        ]
    },

    finance: {
        id: 'finance',
        name: 'Finance Agent',
        role: 'Revenue Guardian',
        description: 'Flags revenue leaks, invoice anomalies, and cash flow concerns.',
        color: 'var(--finance-color)',
        bgColor: 'var(--finance-bg)',
        borderColor: 'var(--finance-border)',
        glow: 'var(--finance-glow)',
        icon: 'DollarSign',
        emoji: '🔴',
        kpiLabel: 'Revenue Flagged',
        kpiUnit: '$',
        metrics: ['Revenue at Risk', 'Invoice Accuracy', 'Cash Flow Health', 'Burn Rate'],
        actions: [
            'Scanning invoices for anomalies...',
            'Analyzing monthly cash flow projections...',
            'Checking for overdue receivables...',
            'Reviewing expense report compliance...',
            'Identifying revenue leakage patterns...',
            'Monitoring burn rate against runway...',
            'Auditing subscription billing accuracy...',
            'Cross-checking contract renewals due...',
        ],
        findings: [
            { text: '$47K in overdue invoices — 3 clients past 60 days', severity: 'critical' },
            { text: 'Monthly burn rate within 5% of budget — healthy', severity: 'low' },
            { text: 'Duplicate billing detected for client "StartupXYZ" — $8.2K', severity: 'high' },
            { text: 'Revenue leakage from unused licenses: $12K/month potential', severity: 'high' },
            { text: 'Cash flow positive for 6th consecutive month', severity: 'low' },
            { text: 'Contract renewal for "TechGiant" due in 14 days — $250K ARR', severity: 'medium' },
            { text: 'Expense reports show 18% overspend in marketing category', severity: 'medium' },
            { text: 'Subscription churn rate increased 2.3% — investigate causes', severity: 'high' },
        ],
        crossAlerts: [
            { to: 'sales', message: 'Client "TechGiant" renewal due soon — $250K ARR at stake' },
            { to: 'support', message: 'SLA penalties of $25K accrued — need resolution plan' },
            { to: 'ops', message: 'Marketing overspend may require resource reallocation' },
        ]
    }
};

export const AGENT_IDS = Object.keys(AGENT_PROFILES);

export const getAgentProfile = (id) => AGENT_PROFILES[id];

export const getAgentColor = (id) => {
    const colors = { ops: '#10b981', sales: '#f59e0b', support: '#8b5cf6', finance: '#f43f5e' };
    return colors[id] || '#3b82f6';
};
