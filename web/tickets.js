// ==========================================
// TICKET CREATION & FILTERING MODULE
// ==========================================

// Global state for tickets
const TICKET_STATE = {
    allTickets: [],
    filteredTickets: [],
    filterOptions: {},
    currentFilters: {}
};

// ==========================================
// MODAL MANAGEMENT
// ==========================================

function showCreateTicketModal() {
    const modal = document.getElementById('createTicketModal') || createTicketModal();
    modal.style.display = 'block';
    document.body.style.overflow = 'hidden'; // Prevent scrolling
}

function closeCreateTicketModal() {
    const modal = document.getElementById('createTicketModal');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = 'auto';
        // Reset form
        document.getElementById('ticketForm').reset();
    }
}

function createTicketModal() {
    const modal = document.createElement('div');
    modal.id = 'createTicketModal';
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h2>🎟️ Create New Ticket</h2>
                <button class="modal-close" onclick="closeCreateTicketModal()">&times;</button>
            </div>
            <div class="modal-body">
                <form id="ticketForm" onsubmit="submitCreateTicket(event)">
                    <!-- Row 1: Title -->
                    <div class="form-group">
                        <label for="ticket-title">Ticket Title *</label>
                        <input 
                            type="text" 
                            id="ticket-title" 
                            name="title" 
                            placeholder="Brief description of the issue"
                            minlength="5" 
                            maxlength="255" 
                            required
                        >
                        <small>5-255 characters</small>
                    </div>

                    <!-- Row 2: Description -->
                    <div class="form-group">
                        <label for="ticket-description">Description</label>
                        <textarea 
                            id="ticket-description" 
                            name="description" 
                            placeholder="Detailed description of the issue"
                            maxlength="2000"
                            rows="4"
                        ></textarea>
                        <small>Optional, max 2000 characters</small>
                    </div>

                    <!-- Row 3: Priority & Category -->
                    <div class="form-row">
                        <div class="form-group">
                            <label for="ticket-priority">Priority *</label>
                            <select id="ticket-priority" name="priority" required>
                                <option value="Critical">🔴 Critical</option>
                                <option value="High">🟠 High</option>
                                <option value="Medium" selected>🟡 Medium</option>
                                <option value="Low">🟢 Low</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label for="ticket-category">Category *</label>
                            <select id="ticket-category" name="category" required>
                                <option value="Bug">🐛 Bug</option>
                                <option value="Feature">✨ Feature</option>
                                <option value="Enhancement">⬆️ Enhancement</option>
                                <option value="Support">🆘 Support</option>
                                <option value="Infrastructure">🏗️ Infrastructure</option>
                                <option value="Security">🔒 Security</option>
                                <option value="Documentation">📚 Documentation</option>
                                <option value="Other" selected>❓ Other</option>
                            </select>
                        </div>
                    </div>

                    <!-- Row 4: Team & Assignee -->
                    <div class="form-row">
                        <div class="form-group">
                            <label for="ticket-team">Team *</label>
                            <select id="ticket-team" name="team" required>
                                <option value="">Select Team</option>
                                <option value="Backend">Backend</option>
                                <option value="Frontend">Frontend</option>
                                <option value="DevOps">DevOps</option>
                                <option value="Infrastructure">Infrastructure</option>
                                <option value="Security">Security</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label for="ticket-assignee">Assignee</label>
                            <input 
                                type="text" 
                                id="ticket-assignee" 
                                name="assignee" 
                                placeholder="Name or leave empty"
                                maxlength="100"
                            >
                        </div>
                    </div>

                    <!-- Row 5: Due Date & Tags -->
                    <div class="form-row">
                        <div class="form-group">
                            <label for="ticket-duedate">Due Date</label>
                            <input 
                                type="date" 
                                id="ticket-duedate" 
                                name="due_date"
                            >
                        </div>
                        <div class="form-group">
                            <label for="ticket-tags">Tags (comma-separated)</label>
                            <input 
                                type="text" 
                                id="ticket-tags" 
                                name="tags" 
                                placeholder="urgent, database, api"
                                maxlength="500"
                            >
                        </div>
                    </div>

                    <!-- Form Actions -->
                    <div class="form-actions">
                        <button type="button" class="btn-secondary" onclick="closeCreateTicketModal()">Cancel</button>
                        <button type="submit" class="btn-primary">✅ Create Ticket</button>
                    </div>

                    <!-- Error Message -->
                    <div id="ticketFormError" class="form-error" style="display:none;"></div>
                    <div id="ticketFormSuccess" class="form-success" style="display:none;"></div>
                </form>
            </div>
        </div>
    `;
    
    // Close modal when clicking outside
    modal.onclick = function(event) {
        if (event.target === modal) {
            closeCreateTicketModal();
        }
    };
    
    document.body.appendChild(modal);
    return modal;
}

// ==========================================
// CREATE TICKET SUBMISSION
// ==========================================

async function submitCreateTicket(event) {
    event.preventDefault();
    
    const form = event.target;
    const errorDiv = document.getElementById('ticketFormError');
    const successDiv = document.getElementById('ticketFormSuccess');
    
    // Hide messages
    errorDiv.style.display = 'none';
    successDiv.style.display = 'none';
    
    try {
        // Collect form data
        const ticketData = {
            title: document.getElementById('ticket-title').value,
            description: document.getElementById('ticket-description').value,
            priority: document.getElementById('ticket-priority').value,
            category: document.getElementById('ticket-category').value,
            team: document.getElementById('ticket-team').value,
            assignee: document.getElementById('ticket-assignee').value || null,
            due_date: document.getElementById('ticket-duedate').value || null,
            tags: document.getElementById('ticket-tags').value
                ? document.getElementById('ticket-tags').value.split(',').map(t => t.trim())
                : []
        };
        
        // Validate
        if (!ticketData.title || !ticketData.team) {
            throw new Error('Title and Team are required');
        }
        
        if (ticketData.title.length < 5) {
            throw new Error('Title must be at least 5 characters');
        }
        
        // Show loading state
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.disabled = true;
        submitBtn.textContent = '⏳ Creating...';
        
        // Submit to API
        const response = await fetch(`${API_BASE}/api/tickets/create`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(ticketData)
        });
        
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create ticket');
        }
        
        const createdTicket = await response.json();
        
        // Show success message
        successDiv.textContent = `✅ Ticket ${createdTicket.ticket_id} created successfully!`;
        successDiv.style.display = 'block';
        
        // Reset form
        form.reset();
        
        // Close modal after 2 seconds
        setTimeout(() => {
            closeCreateTicketModal();
            // Refresh ticket list
            loadTickets();
        }, 2000);
        
    } catch (error) {
        console.error('Error creating ticket:', error);
        errorDiv.textContent = `❌ Error: ${error.message}`;
        errorDiv.style.display = 'block';
    }
}

// ==========================================
// LOAD FILTER OPTIONS
// ==========================================

async function loadFilterOptions() {
    try {
        const response = await fetch(`${API_BASE}/api/tickets/options/all`);
        if (!response.ok) throw new Error('Failed to load filter options');
        
        TICKET_STATE.filterOptions = await response.json();
        populateFilterDropdowns();
        
    } catch (error) {
        console.error('Error loading filter options:', error);
    }
}

function populateFilterDropdowns() {
    const options = TICKET_STATE.filterOptions;
    
    // Populate status filter
    const statusFilter = document.getElementById('filter-status');
    if (statusFilter && options.predefined) {
        statusFilter.innerHTML = '<option value="">All Statuses</option>';
        options.predefined.statuses?.forEach(status => {
            const option = document.createElement('option');
            option.value = status;
            option.textContent = status;
            statusFilter.appendChild(option);
        });
    }
    
    // Populate priority filter
    const priorityFilter = document.getElementById('filter-priority');
    if (priorityFilter && options.predefined) {
        priorityFilter.innerHTML = '<option value="">All Priorities</option>';
        options.predefined.priorities?.forEach(priority => {
            const option = document.createElement('option');
            option.value = priority;
            option.textContent = priority;
            priorityFilter.appendChild(option);
        });
    }
    
    // Populate category filter
    const categoryFilter = document.getElementById('filter-category');
    if (categoryFilter && options.predefined) {
        categoryFilter.innerHTML = '<option value="">All Categories</option>';
        options.predefined.categories?.forEach(category => {
            const option = document.createElement('option');
            option.value = category;
            option.textContent = category;
            categoryFilter.appendChild(option);
        });
    }
    
    // Populate team filter
    const teamFilter = document.getElementById('filter-team');
    if (teamFilter && options.teams) {
        teamFilter.innerHTML = '<option value="">All Teams</option>';
        options.teams.forEach(team => {
            const option = document.createElement('option');
            option.value = team;
            option.textContent = team;
            teamFilter.appendChild(option);
        });
    }
}

// ==========================================
// LOAD & FILTER TICKETS
// ==========================================

async function loadTickets(applyFilters = false) {
    try {
        // Build query parameters
        let url = `${API_BASE}/api/tickets/list?limit=100`;
        
        // Apply filters if requested
        if (applyFilters) {
            const status = document.getElementById('filter-status')?.value;
            const priority = document.getElementById('filter-priority')?.value;
            const category = document.getElementById('filter-category')?.value;
            const team = document.getElementById('filter-team')?.value;
            const search = document.getElementById('filter-search')?.value;
            const sortBy = document.getElementById('filter-sort')?.value || 'created_at';
            
            if (status) url += `&status=${status}`;
            if (priority) url += `&priority=${priority}`;
            if (category) url += `&category=${category}`;
            if (team) url += `&team=${team}`;
            if (search) url += `&search=${encodeURIComponent(search)}`;
            url += `&sort_by=${sortBy}&sort_order=desc`;
        }
        
        const response = await fetch(url);
        if (!response.ok) throw new Error('Failed to load tickets');
        
        const data = await response.json();
        TICKET_STATE.allTickets = data.tickets;
        TICKET_STATE.filteredTickets = data.tickets;
        
        displayTickets(data.tickets);
        updateTicketStats(data);
        
    } catch (error) {
        console.error('Error loading tickets:', error);
        displayTicketError('Failed to load tickets');
    }
}

function displayTickets(tickets) {
    const tableBody = document.getElementById('tickets-list');
    
    if (!tickets || tickets.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="8" style="text-align:center; padding:20px;">
                    📭 No tickets found
                </td>
            </tr>
        `;
        return;
    }
    
    tableBody.innerHTML = tickets.map(ticket => `
        <tr class="ticket-row" onclick="viewTicketDetail('${ticket.ticket_id}')">
            <td><code>${ticket.ticket_id}</code></td>
            <td><strong>${ticket.title}</strong></td>
            <td>
                <span class="priority-badge priority-${ticket.priority.toLowerCase()}">
                    ${ticket.priority}
                </span>
            </td>
            <td>
                <span class="status-badge status-${ticket.status.toLowerCase().replace(' ', '-')}">
                    ${ticket.status}
                </span>
            </td>
            <td>${ticket.team}</td>
            <td>${ticket.assignee || '-'}</td>
            <td>${new Date(ticket.created_at).toLocaleDateString()}</td>
            <td>
                <button class="btn-icon-small" onclick="editTicket('${ticket.ticket_id}', event)" title="Edit">✏️</button>
                <button class="btn-icon-small" onclick="deleteTicket('${ticket.ticket_id}', event)" title="Delete">🗑️</button>
            </td>
        </tr>
    `).join('');
}

function updateTicketStats(data) {
    const statsDiv = document.getElementById('ticket-stats');
    if (statsDiv) {
        statsDiv.innerHTML = `
            <div class="stats-row">
                <span>Total: ${data.total}</span>
                <span>|</span>
                <span>Displayed: ${data.page_info.returned}</span>
                <span>|</span>
                <span>Pages: ${data.page_info.total_pages}</span>
            </div>
        `;
    }
}

function displayTicketError(message) {
    const tableBody = document.getElementById('tickets-list');
    tableBody.innerHTML = `
        <tr>
            <td colspan="8" style="text-align:center; padding:20px; color:red;">
                ❌ ${message}
            </td>
        </tr>
    `;
}

// ==========================================
// FILTER OPERATIONS
// ==========================================

function applyFilters() {
    console.log('Applying filters...');
    loadTickets(true);
}

function clearFilters() {
    // Reset all filter inputs
    document.getElementById('filter-status').value = '';
    document.getElementById('filter-priority').value = '';
    document.getElementById('filter-category').value = '';
    document.getElementById('filter-team').value = '';
    document.getElementById('filter-search').value = '';
    document.getElementById('filter-sort').value = 'created_at';
    
    // Reload tickets
    loadTickets(false);
}

// ==========================================
// TICKET DETAIL & EDITING
// ==========================================

async function viewTicketDetail(ticketId) {
    try {
        const response = await fetch(`${API_BASE}/api/tickets/${ticketId}`);
        if (!response.ok) throw new Error('Failed to load ticket');
        
        const ticket = await response.json();
        showTicketDetailModal(ticket);
        
    } catch (error) {
        console.error('Error loading ticket:', error);
        alert('Failed to load ticket details');
    }
}

function showTicketDetailModal(ticket) {
    // Implementation for showing ticket details
    alert(`
    Ticket: ${ticket.ticket_id}
    Title: ${ticket.title}
    Status: ${ticket.status}
    Priority: ${ticket.priority}
    Team: ${ticket.team}
    Created: ${new Date(ticket.created_at).toLocaleString()}
    `);
}

function editTicket(ticketId, event) {
    event.stopPropagation();
    alert(`Edit functionality for ticket ${ticketId}`);
    // TODO: Implement edit modal
}

function deleteTicket(ticketId, event) {
    event.stopPropagation();
    if (confirm(`Are you sure you want to delete ticket ${ticketId}?`)) {
        // TODO: Implement delete operation
        console.log(`Deleting ticket ${ticketId}`);
    }
}

// ==========================================
// INITIALIZATION
// ==========================================

function initTicketSystem() {
    console.log('Initializing ticket system...');
    loadFilterOptions();
    loadTickets();
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    // Check if ticket elements exist before initializing
    if (document.getElementById('tickets-list')) {
        initTicketSystem();
    }
});
