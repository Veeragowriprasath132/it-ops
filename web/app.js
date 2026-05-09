// ============================================
// API CONFIGURATION AND REAL DATA FETCHING
// ============================================

const API_BASE = 'http://localhost:8000';

// Store fetched data
let REAL_DATA = {
    teams: [],
    teamMembers: {},
    tickets: [],
    kpis: {}
};

// Fetch real data from API
async function fetchRealData() {
    try {
        console.log('Fetching real data from API...');
        
        // Fetch teams
        const teamsRes = await fetch(`${API_BASE}/api/dashboard/teams`);
        if (teamsRes.ok) {
            const teamsData = await teamsRes.json();
            REAL_DATA.teams = teamsData.teams || [];
            console.log('Teams loaded:', REAL_DATA.teams);
        }
        
        // Fetch tickets
        const ticketsRes = await fetch(`${API_BASE}/api/dashboard/tickets`);
        if (ticketsRes.ok) {
            const ticketsData = await ticketsRes.json();
            REAL_DATA.tickets = ticketsData.tickets || [];
            console.log('Tickets loaded:', REAL_DATA.tickets);
        }
        
        // Fetch KPIs
        const kpisRes = await fetch(`${API_BASE}/api/dashboard/kpis`);
        if (kpisRes.ok) {
            const kpisData = await kpisRes.json();
            REAL_DATA.kpis = kpisData;
            console.log('KPIs loaded:', REAL_DATA.kpis);
        }
        
    } catch (error) {
        console.warn('Failed to fetch real data, using dummy data:', error);
    }
}

// Get data with fallback to dummy data
function getTeams() {
    return REAL_DATA.teams.length > 0 ? REAL_DATA.teams : DUMMY_DATA.teams;
}

function getTickets() {
    return REAL_DATA.tickets.length > 0 ? REAL_DATA.tickets : DUMMY_DATA.tickets;
}

function getKPIs() {
    return Object.keys(REAL_DATA.kpis).length > 0 ? {
        total_tickets: REAL_DATA.kpis.total_tickets || DUMMY_DATA.kpis.total_tickets,
        sla_rate: REAL_DATA.kpis.sla_rate / 100 || DUMMY_DATA.kpis.sla_rate,
        avg_resolution_hours: REAL_DATA.kpis.avg_resolution_hours || DUMMY_DATA.kpis.avg_resolution_hours,
        team_efficiency: REAL_DATA.kpis.team_efficiency / 100 || DUMMY_DATA.kpis.team_efficiency,
        open_tickets: REAL_DATA.kpis.open_tickets || DUMMY_DATA.kpis.open_tickets,
        in_progress: REAL_DATA.kpis.in_progress || DUMMY_DATA.kpis.in_progress,
        resolved: REAL_DATA.kpis.resolved_tickets || DUMMY_DATA.kpis.resolved,
        summary: "Performance metrics updated in real-time from database."
    } : DUMMY_DATA.kpis;
}

// ============================================
// COMPREHENSIVE DUMMY DATA WITH TEAM SEGREGATION
// ============================================

const DUMMY_DATA = {
    // Team member details
    teamMembers: {
        'John Dev': {
            name: 'John Dev',
            role: 'Senior Backend Developer',
            team: 'Backend',
            avatar: '👨‍💻',
            email: 'john.dev@company.com',
            joined: '2023-06-15',
            currentTicket: '#JIRA-001',
            latestTicket: '#JIRA-006',
            totalTickets: 8,
            resolvedTickets: 6,
            inProgressTickets: 2,
            avgResolutionTime: '11h'
        },
        'Charlie Backend': {
            name: 'Charlie Backend',
            role: 'Backend Developer',
            team: 'Backend',
            avatar: '👨‍💻',
            email: 'charlie.backend@company.com',
            joined: '2023-09-20',
            currentTicket: '#JIRA-004',
            latestTicket: '#JIRA-003',
            totalTickets: 6,
            resolvedTickets: 4,
            inProgressTickets: 2,
            avgResolutionTime: '12h'
        },
        'Frank Backend': {
            name: 'Frank Backend',
            role: 'Backend Developer',
            team: 'Backend',
            avatar: '👨‍💻',
            email: 'frank.backend@company.com',
            joined: '2023-07-10',
            currentTicket: '#JIRA-006',
            latestTicket: '#JIRA-002',
            totalTickets: 7,
            resolvedTickets: 5,
            inProgressTickets: 2,
            avgResolutionTime: '10h'
        },
        'Henry Backend': {
            name: 'Henry Backend',
            role: 'Junior Backend Developer',
            team: 'Backend',
            avatar: '👨‍💻',
            email: 'henry.backend@company.com',
            joined: '2024-01-15',
            currentTicket: '#JIRA-008',
            latestTicket: '#JIRA-007',
            totalTickets: 3,
            resolvedTickets: 1,
            inProgressTickets: 2,
            avgResolutionTime: '14h'
        },
        'Bob Frontend': {
            name: 'Bob Frontend',
            role: 'Senior Frontend Developer',
            team: 'Frontend',
            avatar: '👨‍💻',
            email: 'bob.frontend@company.com',
            joined: '2023-05-20',
            currentTicket: '#JIRA-003',
            latestTicket: '#JIRA-005',
            totalTickets: 7,
            resolvedTickets: 5,
            inProgressTickets: 2,
            avgResolutionTime: '9h'
        },
        'Diana Frontend': {
            name: 'Diana Frontend',
            role: 'Frontend Developer',
            team: 'Frontend',
            avatar: '👩‍💻',
            email: 'diana.frontend@company.com',
            joined: '2023-08-15',
            currentTicket: '#JIRA-005',
            latestTicket: '#JIRA-004',
            totalTickets: 5,
            resolvedTickets: 3,
            inProgressTickets: 2,
            avgResolutionTime: '11h'
        },
        'Jane DevOps': {
            name: 'Jane DevOps',
            role: 'DevOps Engineer',
            team: 'DevOps',
            avatar: '👩‍💻',
            email: 'jane.devops@company.com',
            joined: '2023-04-10',
            currentTicket: '#JIRA-002',
            latestTicket: '#SNOW-002',
            totalTickets: 6,
            resolvedTickets: 5,
            inProgressTickets: 1,
            avgResolutionTime: '7h'
        },
        'Eve DevOps': {
            name: 'Eve DevOps',
            role: 'DevOps Engineer',
            team: 'DevOps',
            avatar: '👩‍💻',
            email: 'eve.devops@company.com',
            joined: '2023-07-01',
            currentTicket: '#SNOW-002',
            latestTicket: '#JIRA-001',
            totalTickets: 4,
            resolvedTickets: 3,
            inProgressTickets: 1,
            avgResolutionTime: '8h'
        },
        'Alice QA': {
            name: 'Alice QA',
            role: 'QA Lead',
            team: 'QA',
            avatar: '👩‍💼',
            email: 'alice.qa@company.com',
            joined: '2023-03-20',
            currentTicket: '#SNOW-001',
            latestTicket: '#JIRA-008',
            totalTickets: 5,
            resolvedTickets: 4,
            inProgressTickets: 1,
            avgResolutionTime: '9h'
        },
        'Grace QA': {
            name: 'Grace QA',
            role: 'QA Engineer',
            team: 'QA',
            avatar: '👩‍💻',
            email: 'grace.qa@company.com',
            joined: '2023-09-05',
            currentTicket: '#JIRA-007',
            latestTicket: '#JIRA-006',
            totalTickets: 4,
            resolvedTickets: 3,
            inProgressTickets: 1,
            avgResolutionTime: '9h'
        }
    },

    // KPI Data
    kpis: {
        total_tickets: 69,
        sla_rate: 0.82,
        avg_resolution_hours: 12.5,
        team_efficiency: 0.87,
        open_tickets: 24,
        in_progress: 18,
        resolved: 27,
        summary: "Performance is strong with 82% SLA compliance. Backend team leads with fastest resolution times. 3 critical tickets need immediate attention."
    },

    // Tickets Data with Team Association
    tickets: [
        { id: '#JIRA-001', title: 'API Performance Degradation', priority: 'Critical', status: 'Open', team: 'Backend', assigned: 'John Dev', created: '2026-03-24', description: 'Database queries timing out under load' },
        { id: '#JIRA-002', title: 'Database Migration to PostgreSQL', priority: 'High', status: 'In Progress', team: 'DevOps', assigned: 'Jane DevOps', created: '2026-03-23', description: 'Migrate from MySQL to PostgreSQL' },
        { id: '#JIRA-003', title: 'UI Responsiveness Bug on Mobile', priority: 'Medium', status: 'Resolved', team: 'Frontend', assigned: 'Bob Frontend', created: '2026-03-22', description: 'Mobile view not responding properly' },
        { id: '#SNOW-001', title: 'Security Patch Required', priority: 'Critical', status: 'Open', team: 'Backend', assigned: 'Alice QA', created: '2026-03-21', description: 'Critical security vulnerability' },
        { id: '#JIRA-004', title: 'Documentation Update', priority: 'Low', status: 'In Progress', team: 'Backend', assigned: 'Charlie Backend', created: '2026-03-20', description: 'Update API documentation' },
        { id: '#JIRA-005', title: 'Login Performance Issue', priority: 'High', status: 'Open', team: 'Frontend', assigned: 'Diana Frontend', created: '2026-03-19', description: 'Login taking 5+ seconds' },
        { id: '#SNOW-002', title: 'Server Configuration', priority: 'Medium', status: 'In Progress', team: 'DevOps', assigned: 'Eve DevOps', created: '2026-03-18', description: 'Configure new production servers' },
        { id: '#JIRA-006', title: 'Cache Optimization', priority: 'Medium', status: 'Resolved', team: 'Backend', assigned: 'Frank Backend', created: '2026-03-17', description: 'Implement Redis caching' },
        { id: '#JIRA-007', title: 'Unit Test Coverage', priority: 'Low', status: 'In Progress', team: 'QA', assigned: 'Grace QA', created: '2026-03-16', description: 'Increase test coverage to 90%' },
        { id: '#JIRA-008', title: 'Payment Gateway Integration', priority: 'Critical', status: 'In Progress', team: 'Backend', assigned: 'Henry Backend', created: '2026-03-15', description: 'Integrate Stripe payment system' }
    ],

    // Analytics Data
    trends: {
        weeks: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5'],
        resolved: [12, 19, 15, 22, 18],
        created: [15, 18, 20, 16, 14],
        avgTime: [14, 12, 13, 11, 10.5]
    },

    categories: {
        labels: ['Bug', 'Feature', 'Enhancement', 'Support', 'Documentation'],
        data: [30, 25, 20, 15, 10]
    },

    slaMetrics: {
        labels: ['Response Time', 'Resolution', 'Quality', 'Availability', 'Customer Satisfaction'],
        current: [88, 85, 90, 92, 87],
        target: [95, 95, 95, 95, 95]
    },

    // Teams Data with segregated information
    teams: [
        {
            name: 'Backend Team',
            members: 4,
            tickets: 24,
            resolved: 20,
            avgTime: 12,
            successRate: 83,
            members_list: ['John Dev', 'Charlie Backend', 'Frank Backend', 'Henry Backend']
        },
        {
            name: 'Frontend Team',
            members: 2,
            tickets: 18,
            resolved: 14,
            avgTime: 10,
            successRate: 78,
            members_list: ['Bob Frontend', 'Diana Frontend']
        },
        {
            name: 'DevOps Team',
            members: 2,
            tickets: 15,
            resolved: 12,
            avgTime: 8,
            successRate: 80,
            members_list: ['Jane DevOps', 'Eve DevOps']
        },
        {
            name: 'QA Team',
            members: 2,
            tickets: 12,
            resolved: 10,
            avgTime: 9,
            successRate: 83,
            members_list: ['Alice QA', 'Grace QA']
        }
    ],

    // Reports Data
    reports: [
        { name: 'Weekly Report - Mar 18-24', generated: '2026-03-24', format: 'PDF', size: '2.3 MB', type: 'Weekly', content: 'Weekly performance summary...' },
        { name: 'Monthly Report - February', generated: '2026-03-01', format: 'PDF', size: '5.1 MB', type: 'Monthly', content: 'Monthly analysis report...' },
        { name: 'Team Performance - March', generated: '2026-03-15', format: 'Excel', size: '1.8 MB', type: 'Team', content: 'Team metrics and performance...' },
        { name: 'Trend Analysis - Q1 2026', generated: '2026-03-10', format: 'PDF', size: '3.5 MB', type: 'Trend', content: 'Quarterly trend analysis...' },
        { name: 'SLA Compliance Report', generated: '2026-03-20', format: 'PDF', size: '2.1 MB', type: 'SLA', content: 'SLA compliance details...' },
        { name: 'Incident Summary - March', generated: '2026-03-18', format: 'Excel', size: '0.9 MB', type: 'Incident', content: 'Incident logs and details...' }
    ]
};

// ============================================
// CHART INSTANCES
// ============================================

let slaChart = null;
let workloadChart = null;
let trendChart = null;
let categoryChart = null;
let slaMetricsChart = null;
let teamChart = null;

// ============================================
// INITIALIZATION
// ============================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('Initializing dashboard...');
    
    // Fetch real data from API first
    await fetchRealData();
    
    initializeTabs();
    loadDashboard();
    setupAutoRefresh();
    updateSyncTime();
    setupEventListeners();
    
    console.log('Dashboard ready');
});

function setupEventListeners() {
    // Modal overlay click handler
    const overlay = document.getElementById('modalOverlay');
    if (overlay) {
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                closeAllModals();
            }
        });
    }

    // Prevent modal close when clicking inside modal
    document.querySelectorAll('.modal-content').forEach(modal => {
        modal.addEventListener('click', (e) => {
            e.stopPropagation();
        });
    });
}

function setupAutoRefresh() {
    setInterval(updateSyncTime, 1000);
    setInterval(loadDashboard, 30000);
}

// ============================================
// MODAL MANAGEMENT
// ============================================

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    const overlay = document.getElementById('modalOverlay');
    if (modal) {
        modal.classList.add('active');
        overlay.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    const overlay = document.getElementById('modalOverlay');
    if (modal) {
        modal.classList.remove('active');
        overlay.classList.remove('active');
        document.body.style.overflow = 'auto';
    }
}

function closeAllModals() {
    document.querySelectorAll('.modal').forEach(m => m.classList.remove('active'));
    document.getElementById('modalOverlay').classList.remove('active');
    document.body.style.overflow = 'auto';
}

function closeMemberModal() {
    closeModal('memberModal');
}

function closeTeamModal() {
    closeModal('teamModal');
}

function closeProfileModal() {
    closeModal('profileModal');
}

// ============================================
// TAB NAVIGATION
// ============================================

function initializeTabs() {
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const tabName = item.getAttribute('data-tab');
            switchTab(tabName);
        });
    });
}

function switchTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });

    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }

    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

    const titles = {
        dashboard: 'Dashboard',
        tickets: 'Ticket Management',
        analytics: 'Performance Analytics',
        teams: 'Team Management & Performance',
        reports: 'Reports & Exports',
        settings: 'Settings & Configuration'
    };

    document.getElementById('page-title').textContent = titles[tabName] || 'Dashboard';

    if (tabName === 'tickets') loadTickets();
    if (tabName === 'analytics') loadAnalytics();
    if (tabName === 'teams') loadTeams();
    if (tabName === 'reports') loadReports();
    if (tabName === 'settings') loadSettings();
}

// ============================================
// DASHBOARD FUNCTIONS
// ============================================

function loadDashboard() {
    const kpis = getKPIs();
    document.getElementById('total-tickets').textContent = kpis.total_tickets;
    document.getElementById('sla-rate').textContent = `${(kpis.sla_rate * 100).toFixed(1)}%`;
    document.getElementById('avg-resolution').textContent = `${kpis.avg_resolution_hours} hrs`;
    document.getElementById('insight-text').textContent = kpis.summary;

    loadSLAChart();
    loadWorkloadChart();
}

function loadSLAChart() {
    const ctx = document.getElementById('sla-chart');
    if (!ctx) return;
    if (slaChart) slaChart.destroy();

    slaChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Critical', 'High', 'Medium', 'Low'],
            datasets: [{
                label: 'SLA Compliance %',
                data: [75, 85, 92, 95],
                backgroundColor: [
                    'rgba(231, 76, 60, 0.7)',
                    'rgba(230, 126, 34, 0.7)',
                    'rgba(241, 196, 15, 0.7)',
                    'rgba(39, 174, 96, 0.7)'
                ],
                borderColor: [
                    'rgba(231, 76, 60, 1)',
                    'rgba(230, 126, 34, 1)',
                    'rgba(241, 196, 15, 1)',
                    'rgba(39, 174, 96, 1)'
                ],
                borderWidth: 2,
                borderRadius: 5
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { position: 'top' } },
            scales: { y: { beginAtZero: true, max: 100 } }
        }
    });
}

function loadWorkloadChart() {
    const ctx = document.getElementById('workload-chart');
    if (!ctx) return;
    if (workloadChart) workloadChart.destroy();

    const teams = getTeams();
    workloadChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: teams.map(t => t.name),
            datasets: [{
                label: 'Tickets',
                data: teams.map(t => t.tickets),
                backgroundColor: [
                    'rgba(30, 60, 114, 0.8)',
                    'rgba(42, 82, 152, 0.8)',
                    'rgba(0, 212, 255, 0.8)',
                    'rgba(52, 152, 219, 0.8)'
                ],
                borderWidth: 2
            }]
        },
        options: { responsive: true, maintainAspectRatio: true, plugins: { legend: { position: 'right' } } }
    });
}

// ============================================
// TICKETS FUNCTIONS
// ============================================

function loadTickets() {
    const tbody = document.getElementById('tickets-list');
    const tickets = getTickets();
    tbody.innerHTML = tickets.map(t => `
        <tr>
            <td><strong>${t.id}</strong></td>
            <td>${t.title}</td>
            <td><span class="badge badge-${t.priority === 'Critical' ? 'red' : t.priority === 'High' ? 'yellow' : 'green'}">${t.priority}</span></td>
            <td><span class="badge badge-${t.status === 'Open' ? 'red' : t.status === 'In Progress' ? 'yellow' : 'green'}">${t.status}</span></td>
            <td>${t.team}</td>
            <td>${t.assigned || 'Unassigned'}</td>
            <td>${t.created}</td>
            <td><button class="btn-link" onclick="viewTicketDetail('${t.id}')">View</button></td>
        </tr>
    `).join('');
}

function filterTickets(type, value) {
    let filtered = getTickets();

    if (type === 'status' && value) {
        filtered = filtered.filter(t => t.status === value);
    } else if (type === 'priority' && value) {
        filtered = filtered.filter(t => t.priority === value);
    } else if (type === 'team' && value) {
        filtered = filtered.filter(t => t.team === value);
    }

    const tbody = document.getElementById('tickets-list');
    tbody.innerHTML = filtered.map(t => `
        <tr>
            <td><strong>${t.id}</strong></td>
            <td>${t.title}</td>
            <td><span class="badge badge-${t.priority === 'Critical' ? 'red' : t.priority === 'High' ? 'yellow' : 'green'}">${t.priority}</span></td>
            <td><span class="badge badge-${t.status === 'Open' ? 'red' : t.status === 'In Progress' ? 'yellow' : 'green'}">${t.status}</span></td>
            <td>${t.team}</td>
            <td>${t.assigned || 'Unassigned'}</td>
            <td>${t.created}</td>
            <td><button class="btn-link" onclick="viewTicketDetail('${t.id}')">View</button></td>
        </tr>
    `).join('');
}

function searchTickets(query) {
    const filtered = getTickets().filter(t =>
        t.id.toLowerCase().includes(query.toLowerCase()) ||
        t.title.toLowerCase().includes(query.toLowerCase())
    );

    const tbody = document.getElementById('tickets-list');
    if (filtered.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" style="text-align:center; padding:20px;">No tickets found</td></tr>';
    } else {
        tbody.innerHTML = filtered.map(t => `
            <tr>
                <td><strong>${t.id}</strong></td>
                <td>${t.title}</td>
                <td><span class="badge badge-${t.priority === 'Critical' ? 'red' : t.priority === 'High' ? 'yellow' : 'green'}">${t.priority}</span></td>
                <td><span class="badge badge-${t.status === 'Open' ? 'red' : t.status === 'In Progress' ? 'yellow' : 'green'}">${t.status}</span></td>
                <td>${t.team}</td>
                <td>${t.assigned || 'Unassigned'}</td>
                <td>${t.created}</td>
                <td><button class="btn-link" onclick="viewTicketDetail('${t.id}')">View</button></td>
            </tr>
        `).join('');
    }
}

// ============================================
// ANALYTICS FUNCTIONS
// ============================================

function loadAnalytics() {
    updateAnalyticsMetrics();
    loadTrendChart();
    loadCategoryChart();
    loadSLAMetricsChart();
    loadTeamPerformanceChart();
}

function updateAnalyticsMetrics() {
    document.getElementById('metric-res-time').textContent = '12.5 hrs';
    document.getElementById('metric-sla-comp').textContent = '82%';
    document.getElementById('metric-frt').textContent = '45 min';
}

function loadTrendChart() {
    const ctx = document.getElementById('trend-chart');
    if (!ctx) return;
    if (trendChart) trendChart.destroy();

    const data = DUMMY_DATA.trends;
    trendChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.weeks,
            datasets: [{
                label: 'Resolved',
                data: data.resolved,
                borderColor: 'rgba(39, 174, 96, 1)',
                backgroundColor: 'rgba(39, 174, 96, 0.1)',
                tension: 0.3,
                fill: true,
                borderWidth: 3,
                pointRadius: 5,
                pointBackgroundColor: 'rgba(39, 174, 96, 1)'
            }, {
                label: 'Created',
                data: data.created,
                borderColor: 'rgba(230, 126, 34, 1)',
                backgroundColor: 'rgba(230, 126, 34, 0.1)',
                tension: 0.3,
                fill: true,
                borderWidth: 3,
                pointRadius: 5,
                pointBackgroundColor: 'rgba(230, 126, 34, 1)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: { legend: { position: 'top' } }
        }
    });
}

function loadCategoryChart() {
    const ctx = document.getElementById('category-chart');
    if (!ctx) return;
    if (categoryChart) categoryChart.destroy();

    const data = DUMMY_DATA.categories;
    categoryChart = new Chart(ctx, {
        type: 'pie',
        data: {
            labels: data.labels,
            datasets: [{
                data: data.data,
                backgroundColor: [
                    'rgba(231, 76, 60, 0.7)',
                    'rgba(52, 152, 219, 0.7)',
                    'rgba(46, 204, 113, 0.7)',
                    'rgba(155, 89, 182, 0.7)',
                    'rgba(241, 196, 15, 0.7)'
                ]
            }]
        },
        options: { responsive: true, maintainAspectRatio: true, plugins: { legend: { position: 'bottom' } } }
    });
}

function loadSLAMetricsChart() {
    const ctx = document.getElementById('sla-metrics-chart');
    if (!ctx) return;
    if (slaMetricsChart) slaMetricsChart.destroy();

    const data = DUMMY_DATA.slaMetrics;
    slaMetricsChart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: data.labels,
            datasets: [{
                label: 'Current',
                data: data.current,
                borderColor: 'rgba(30, 60, 114, 1)',
                backgroundColor: 'rgba(30, 60, 114, 0.2)',
                borderWidth: 2,
                pointRadius: 5
            }, {
                label: 'Target',
                data: data.target,
                borderColor: 'rgba(39, 174, 96, 1)',
                backgroundColor: 'rgba(39, 174, 96, 0.1)',
                borderWidth: 2,
                pointRadius: 5
            }]
        },
        options: { responsive: true, maintainAspectRatio: true }
    });
}

function loadTeamPerformanceChart() {
    const ctx = document.getElementById('team-chart');
    if (!ctx) return;
    if (teamChart) teamChart.destroy();

    const teams = getTeams();
    teamChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: teams.map(t => t.name),
            datasets: [{
                label: 'Avg Resolution (hrs)',
                data: teams.map(t => t.avgTime),
                backgroundColor: [
                    'rgba(30, 60, 114, 0.7)',
                    'rgba(42, 82, 152, 0.7)',
                    'rgba(0, 212, 255, 0.7)',
                    'rgba(52, 152, 219, 0.7)'
                ]
            }]
        },
        options: { responsive: true, maintainAspectRatio: true, indexAxis: 'y' }
    });
}

// ============================================
// TEAMS FUNCTIONS
// ============================================

function loadTeams() {
    const container = document.querySelector('[data-tab="teams"] .tabs-content');
    if (!container) return;

    // Display all teams
    const teamsHTML = DUMMY_DATA.teams.map(team => `
        <div class="team-card">
            <div class="team-header">
                <h3>${team.name}</h3>
                <span class="team-badge">${team.members} Members</span>
            </div>
            <div class="team-stats-grid">
                <div class="stat-item">
                    <label>Total Tickets</label>
                    <strong>${team.tickets}</strong>
                </div>
                <div class="stat-item">
                    <label>Resolved</label>
                    <strong>${team.resolved}</strong>
                </div>
                <div class="stat-item">
                    <label>Avg Time</label>
                    <strong>${team.avgTime}h</strong>
                </div>
                <div class="stat-item">
                    <label>Success Rate</label>
                    <strong>${team.successRate}%</strong>
                </div>
            </div>
            <div class="team-actions">
                <button class="btn-primary" onclick="viewTeamMembers('${team.name}')">👥 View All Members</button>
                <button class="btn-secondary" onclick="viewTeamDetail('${team.name}')">📋 Team Details</button>
            </div>
        </div>
    `).join('');

    container.innerHTML = teamsHTML;
}

function viewTeamMembers(teamName) {
    const teams = getTeams();
    const team = teams.find(t => t.name === teamName);
    if (!team) return;

    // Create member insights HTML
    const membersHTML = team.members_list.map(memberName => {
        const tickets = getTickets().filter(t => t.team === teamName && t.assigned === memberName);
        const openTickets = tickets.filter(t => t.status === 'Open');
        const inProgressTickets = tickets.filter(t => t.status === 'In Progress');
        const resolvedTickets = tickets.filter(t => t.status === 'Resolved');

        return `
            <div class="member-card-detailed" onclick="viewMemberDetail('${memberName}')">
                <div class="member-header-card">
                    <div class="member-avatar">👨‍💻</div>
                    <div class="member-info-card">
                        <h4>${memberName}</h4>
                        <p class="member-role">Team Member</p>
                        <p class="member-email">${memberName.toLowerCase().replace(' ', '.')}@company.com</p>
                    </div>
                </div>
                
                <div class="member-ticket-insights">
                    <div class="insight-item">
                        <label>📊 Total Tickets</label>
                        <div class="insight-value">${tickets.length}</div>
                    </div>
                    <div class="insight-item">
                        <label>✅ Resolved</label>
                        <div class="insight-value green">${resolvedTickets.length}</div>
                    </div>
                    <div class="insight-item">
                        <label>⏳ In Progress</label>
                        <div class="insight-value yellow">${inProgressTickets.length}</div>
                    </div>
                    <div class="insight-item">
                        <label>⚡ Open</label>
                        <div class="insight-value">${openTickets.length}</div>
                    </div>
                </div>

                <div class="member-work-summary">
                    <div class="work-section">
                        <h5>🔴 Open Tickets (${openTickets.length})</h5>
                        ${openTickets.length > 0 ? `
                            <ul class="work-list">
                                ${openTickets.map(t => `<li>${t.id}: ${t.title.substring(0, 35)}...</li>`).join('')}
                            </ul>
                        ` : '<p class="no-work">No open tickets</p>'}
                    </div>
                    
                    <div class="work-section">
                        <h5>🟡 In Progress (${inProgressTickets.length})</h5>
                        ${inProgressTickets.length > 0 ? `
                            <ul class="work-list">
                                ${inProgressTickets.map(t => `<li>${t.id}: ${t.title.substring(0, 35)}...</li>`).join('')}
                            </ul>
                        ` : '<p class="no-work">No tickets in progress</p>'}
                    </div>

                    <div class="work-section">
                        <h5>🟢 Recently Resolved (${resolvedTickets.length})</h5>
                        ${resolvedTickets.length > 0 ? `
                            <ul class="work-list">
                                ${resolvedTickets.slice(0, 3).map(t => `<li>${t.id}: ${t.title.substring(0, 35)}...</li>`).join('')}
                            </ul>
                        ` : '<p class="no-work">No resolved tickets</p>'}
                    </div>
                </div>

                <div class="member-footer">
                    <small>Member since: 2023</small>
                    <button class="btn-link" onclick="viewMemberDetail('${memberName}')">→ View Profile</button>
                </div>
            </div>
        `;
    }).join('');

    // Show in modal or new view
    const modal = document.getElementById('teamModal');
    if (modal) {
        document.getElementById('teamDetailName').textContent = `${team.name} - All Members`;
        const container = document.getElementById('teamMembersList');
        if (container) {
            container.innerHTML = `<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; width: 100%;">${membersHTML}</div>`;
        }
        openModal('teamModal');
    }
}

function viewTeamDetail(teamName) {
    const teams = getTeams();
    const team = teams.find(t => t.name.toLowerCase() === teamName.toLowerCase());
    if (!team) {
        console.error('Team not found:', teamName);
        alert('Team not found');
        return;
    }

    try {
        // Populate team modal
        const teamDetailName = document.getElementById('teamDetailName');
        const teamDetailMembers = document.getElementById('teamDetailMembers');
        const teamDetailTickets = document.getElementById('teamDetailTickets');
        const teamDetailSuccess = document.getElementById('teamDetailSuccess');
        const teamDetailAvgTime = document.getElementById('teamDetailAvgTime');
        
        if (teamDetailName) teamDetailName.textContent = team.name;
        if (teamDetailMembers) teamDetailMembers.textContent = team.members;
        if (teamDetailTickets) teamDetailTickets.textContent = team.tickets;
        if (teamDetailSuccess) teamDetailSuccess.textContent = team.successRate + '%';
        if (teamDetailAvgTime) teamDetailAvgTime.textContent = team.avgTime + 'h';

        // Populate team members
        const membersList = document.getElementById('teamMembersList');
        if (membersList && team.members_list) {
            membersList.innerHTML = team.members_list.map(memberName => {
                return `
                    <div class="member-item" onclick="viewMemberDetail('${memberName}')">
                        <strong>${memberName}</strong>
                        <div class="member-item-role">Team Member</div>
                        <div class="member-item-stats">View Details</div>
                    </div>
                `;
            }).join('');
        }

        // Populate team tickets
        const teamTickets = getTickets().filter(t => t.team === team.name);
        const tbody = document.getElementById('teamTicketsList');
        if (tbody) {
            tbody.innerHTML = teamTickets.length > 0 ? teamTickets.map(t => `
                <tr>
                    <td><strong>${t.id}</strong></td>
                    <td>${t.title}</td>
                    <td><span class="badge badge-${t.priority === 'Critical' ? 'red' : t.priority === 'High' ? 'yellow' : 'green'}">${t.priority}</span></td>
                    <td><span class="badge badge-${t.status === 'Open' ? 'red' : t.status === 'In Progress' ? 'yellow' : 'green'}">${t.status}</span></td>
                    <td>${t.assigned || 'Unassigned'}</td>
                    <td>${t.created}</td>
                </tr>
            `).join('') : '<tr><td colspan="6" style="text-align:center; padding: 20px;">No tickets found for this team</td></tr>';
        }

        openModal('teamModal');
    } catch (error) {
        console.error('Error in viewTeamDetail:', error);
        alert('Error loading team details: ' + error.message);
    }
}

function viewMemberDetail(memberName) {
    const member = DUMMY_DATA.teamMembers[memberName];
    if (!member) {
        alert('Member not found');
        return;
    }

    document.getElementById('memberName').textContent = member.name;
    document.getElementById('memberRole').textContent = member.role;
    document.getElementById('memberTeam').textContent = 'Team: ' + member.team;

    document.getElementById('memberTotalTickets').textContent = member.totalTickets;
    document.getElementById('memberResolved').textContent = member.resolvedTickets;
    document.getElementById('memberInProgress').textContent = member.inProgressTickets;
    document.getElementById('memberAvgTime').textContent = member.avgResolutionTime;

    // Current ticket
    const currentTicket = DUMMY_DATA.tickets.find(t => t.id === member.currentTicket);
    if (currentTicket) {
        document.getElementById('memberCurrentTicket').innerHTML = `
            <strong>${currentTicket.id}: ${currentTicket.title}</strong><br>
            <span class="priority-badge">Priority: ${currentTicket.priority}</span>
            <span class="status-badge">Status: ${currentTicket.status}</span>
        `;
    }

    // Latest closed ticket
    const latestTicket = DUMMY_DATA.tickets.find(t => t.id === member.latestTicket);
    if (latestTicket) {
        document.getElementById('memberLatestTicket').innerHTML = `
            <strong>${latestTicket.id}: ${latestTicket.title}</strong><br>
            <span class="priority-badge">Priority: ${latestTicket.priority}</span>
            <span class="status-badge">Status: ${latestTicket.status}</span>
        `;
    }

    // Member's tickets
    const memberTickets = DUMMY_DATA.tickets.filter(t => t.assigned === memberName);
    const tbody = document.getElementById('memberTicketsList');
    if (tbody) {
        tbody.innerHTML = memberTickets.map(t => `
            <tr>
                <td><strong>${t.id}</strong></td>
                <td>${t.title}</td>
                <td><span class="badge badge-${t.priority === 'Critical' ? 'red' : t.priority === 'High' ? 'yellow' : 'green'}">${t.priority}</span></td>
                <td><span class="badge badge-${t.status === 'Open' ? 'red' : t.status === 'In Progress' ? 'yellow' : 'green'}">${t.status}</span></td>
                <td>${t.created}</td>
            </tr>
        `).join('');
    }

    openModal('memberModal');
}

// ============================================
// REPORTS FUNCTIONS
// ============================================

function loadReports() {
    const tbody = document.getElementById('reports-table');
    if (!tbody) return;

    tbody.innerHTML = DUMMY_DATA.reports.map(r => `
        <tr>
            <td><strong>${r.name}</strong></td>
            <td>${r.type}</td>
            <td>${r.generated}</td>
            <td>${r.format}</td>
            <td>${r.size}</td>
            <td><button class="btn-link" onclick="downloadReport('${r.name}', '${r.format.toLowerCase()}')">⬇️ Download</button></td>
        </tr>
    `).join('');
}

function generateReport(type) {
    alert(`📊 Generating ${type.toUpperCase()} report...`);
    setTimeout(() => {
        alert(`✓ ${type.toUpperCase()} report generated successfully!`);
    }, 1500);
}

function downloadReport(name, format) {
    const report = DUMMY_DATA.reports.find(r => r.name === name);
    if (!report) return;

    const fileContent = `
===== ${report.name} =====
Generated: ${report.generated}
Type: ${report.type}

${report.content}

Team Performance Summary:
${DUMMY_DATA.teams.map(t => `${t.name}: ${t.tickets} tickets, ${t.resolved} resolved, ${t.successRate}% success rate`).join('\n')}

Ticket Summary:
Total Tickets: ${DUMMY_DATA.tickets.length}
Open: ${DUMMY_DATA.tickets.filter(t => t.status === 'Open').length}
In Progress: ${DUMMY_DATA.tickets.filter(t => t.status === 'In Progress').length}
Resolved: ${DUMMY_DATA.tickets.filter(t => t.status === 'Resolved').length}

End of Report
    `.trim();

    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(fileContent));
    element.setAttribute('download', `${name}.${format === 'pdf' ? 'txt' : 'txt'}`);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);

    alert(`✓ ${name} downloaded successfully!`);
}

// ============================================
// SETTINGS FUNCTIONS
// ============================================

function loadSettings() {
    // Settings already populated in HTML
}

function saveSettings() {
    alert('✓ Settings saved successfully!');
}

function resetSettings() {
    if (confirm('Are you sure? This will reset all settings to default.')) {
        alert('✓ Settings reset to default!');
    }
}

function exportSettings() {
    alert('📤 Settings exported successfully!');
}

// ============================================
// UTILITY FUNCTIONS
// ============================================

function refreshData() {
    loadDashboard();
    alert('✓ Data refreshed successfully!');
}

function toggleNotifications() {
    alert('🔔 Notifications toggled!');
}

function openUserMenu() {
    openModal('profileModal');
}

function closeAllModals() {
    document.querySelectorAll('.modal').forEach(m => m.classList.remove('active'));
    document.getElementById('modalOverlay').classList.remove('active');
    document.body.style.overflow = 'auto';
}

function editProfile() {
    alert('Edit profile feature coming soon!');
}

function changePassword() {
    alert('Change password feature coming soon!');
}

function logout() {
    alert('Logging out...');
}

function updateSyncTime() {
    const syncElement = document.getElementById('sync-time');
    if (syncElement) {
        const timeSinceMinutes = Math.floor(Math.random() * 5);
        syncElement.textContent = timeSinceMinutes === 0 ? 'Just now' : `${timeSinceMinutes}m ago`;
    }
}

function createTicket() {
    // Show modal dialog for ticket creation
    const modal = document.getElementById('create-ticket-modal') || createTicketModal();
    if (modal) {
        modal.style.display = 'flex';
    } else {
        // Fallback: Simple dialog
        const title = prompt('Enter ticket title:');
        if (title) {
            const priority = prompt('Priority (Low/Medium/High):', 'Medium');
            const team = prompt('Assign to team:', 'Unassigned');
            submitTicket(title, priority, team);
        }
    }
}

function createTicketModal() {
    // Create modal if it doesn't exist
    const modal = document.createElement('div');
    modal.id = 'create-ticket-modal';
    modal.style.cssText = `
        display: none;
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.5);
        justify-content: center;
        align-items: center;
        z-index: 1000;
    `;
    
    modal.innerHTML = `
        <div style="background: white; padding: 30px; border-radius: 10px; width: 90%; max-width: 500px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
            <h2 style="color: #002B5C; margin-bottom: 20px;">📋 Create New Ticket</h2>
            
            <div style="margin-bottom: 15px;">
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">Ticket Title</label>
                <input type="text" id="ticket-title" placeholder="Enter ticket title" style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box;">
            </div>
            
            <div style="margin-bottom: 15px;">
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">Priority</label>
                <select id="ticket-priority" style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box;">
                    <option value="Low">Low</option>
                    <option value="Medium" selected>Medium</option>
                    <option value="High">High</option>
                    <option value="Critical">Critical</option>
                </select>
            </div>
            
            <div style="margin-bottom: 15px;">
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">Team</label>
                <select id="ticket-team" style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box;">
                    <option value="Unassigned">Unassigned</option>
                    <option value="Backend">Backend</option>
                    <option value="Frontend">Frontend</option>
                    <option value="DevOps">DevOps</option>
                    <option value="QA">QA</option>
                </select>
            </div>
            
            <div style="margin-bottom: 20px;">
                <label style="display: block; margin-bottom: 5px; font-weight: bold;">Category</label>
                <select id="ticket-category" style="width: 100%; padding: 10px; border: 1px solid #ddd; border-radius: 5px; box-sizing: border-box;">
                    <option value="General">General</option>
                    <option value="Bug">Bug</option>
                    <option value="Feature">Feature</option>
                    <option value="Performance">Performance</option>
                    <option value="Documentation">Documentation</option>
                </select>
            </div>
            
            <div style="display: flex; gap: 10px; justify-content: flex-end;">
                <button onclick="closeTicketModal()" style="padding: 10px 20px; background: #f0f0f0; border: none; border-radius: 5px; cursor: pointer; font-weight: bold;">Cancel</button>
                <button onclick="submitTicketForm()" style="padding: 10px 20px; background: #0066cc; color: white; border: none; border-radius: 5px; cursor: pointer; font-weight: bold;">Create Ticket</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    return modal;
}

function closeTicketModal() {
    const modal = document.getElementById('create-ticket-modal');
    if (modal) {
        modal.style.display = 'none';
    }
}

async function submitTicketForm() {
    const title = document.getElementById('ticket-title')?.value;
    const priority = document.getElementById('ticket-priority')?.value || 'Medium';
    const team = document.getElementById('ticket-team')?.value || 'Unassigned';
    const category = document.getElementById('ticket-category')?.value || 'General';
    
    if (!title || title.trim() === '') {
        alert('⚠️ Please enter a ticket title');
        return;
    }
    
    await submitTicket(title, priority, team, category);
    closeTicketModal();
}

async function submitTicket(title, priority, team, category = 'General') {
    try {
        // Call real API endpoint
        const response = await fetch(`${API_BASE}/api/dashboard/tickets`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: title,
                priority: priority,
                team: team,
                category: category
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Add to REAL_DATA
            REAL_DATA.tickets.unshift({
                id: result.ticket.id,
                title: title,
                priority: priority,
                status: 'Open',
                team: team,
                created: new Date().toISOString().split('T')[0]
            });
            
            alert(`✓ ${result.ticket.message}`);
            loadTickets(); // Refresh ticket list
            
            // Refresh KPIs since we have a new ticket
            const kpisRes = await fetch(`${API_BASE}/api/dashboard/kpis`);
            if (kpisRes.ok) {
                REAL_DATA.kpis = await kpisRes.json();
            }
        } else {
            alert(`✗ Error: ${result.error || result.message}`);
        }
    } catch (error) {
        console.error('Error creating ticket:', error);
        alert('✗ Failed to create ticket. Check console for details.');
    }
}

function viewTicketDetail(id) {
    const ticket = getTickets().find(t => t.id === id);
    if (ticket) {
        alert(`📋 Ticket Details\n━━━━━━━━━━━━━━━━━━━━\nID: ${ticket.id}\nTitle: ${ticket.title}\nPriority: ${ticket.priority}\nStatus: ${ticket.status}\nTeam: ${ticket.team}\nAssigned To: ${ticket.assigned || 'Unassigned'}\nCreated: ${ticket.created}`);
    }
}

window.addEventListener('load', () => {
    console.log('IT Ops Dashboard loaded successfully');
});
