/**
 * RAG (Retrieval-Augmented Generation) AI Assistant
 * Handles chat interface, document upload, and query processing
 */

const RAG_STATE = {
    messages: [],
    documents: [],
    queryCount: 0,
    isLoading: false
};

// Initialize RAG system when page loads
document.addEventListener('DOMContentLoaded', () => {
    initializeRAG();
});

function initializeRAG() {
    console.log('Initializing RAG AI Assistant...');
    loadDocuments();
    loadRAGStats();
    setupRAGEventListeners();
}

function setupRAGEventListeners() {
    const ragInput = document.getElementById('ragQuestion');
    const sendBtn = document.getElementById('ragSendBtn');
    
    if (ragInput && sendBtn) {
        ragInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendRagQuery();
            }
        });
        
        sendBtn.addEventListener('click', sendRagQuery);
    }
}

/**
 * Send query to RAG system
 */
async function sendRagQuery() {
    const question = document.getElementById('ragQuestion').value.trim();
    
    if (!question) {
        showRAGError('Please enter a question');
        return;
    }
    
    // Add user message to chat
    addRAGMessage(question, 'user');
    document.getElementById('ragQuestion').value = '';
    
    // Show loading indicator
    RAG_STATE.isLoading = true;
    RAG_STATE.queryCount++;
    updateRAGStats();
    showRAGLoadingMessage();
    
    try {
        const response = await fetch('/api/rag/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                question: question,
                top_k: 5,
                include_context: true
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Remove loading message
        removeRAGLoadingMessage();
        
        // Add assistant response
        addRAGMessage(data.answer, 'assistant');
        
        // Add context if available
        if (data.context && data.context.length > 0) {
            addRAGContext(data.context, data.sources, data.confidence);
        }
        
    } catch (error) {
        console.error('Error querying RAG:', error);
        removeRAGLoadingMessage();
        showRAGError(`Error: ${error.message}`);
    } finally {
        RAG_STATE.isLoading = false;
    }
}

function addRAGMessage(content, role = 'assistant') {
    const messagesDiv = document.getElementById('ragChatMessages');
    const messageEl = document.createElement('div');
    messageEl.className = `rag-message ${role}`;
    
    const contentEl = document.createElement('div');
    contentEl.className = 'message-content';
    contentEl.innerHTML = formatMessageContent(content);
    
    messageEl.appendChild(contentEl);
    messagesDiv.appendChild(messageEl);
    
    // Scroll to bottom
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
    
    // Store in state
    RAG_STATE.messages.push({ content, role, timestamp: new Date() });
}

function showRAGLoadingMessage() {
    const messagesDiv = document.getElementById('ragChatMessages');
    const messageEl = document.createElement('div');
    messageEl.className = 'rag-message assistant';
    messageEl.id = 'ragLoading';
    
    const contentEl = document.createElement('div');
    contentEl.className = 'message-content message-loading';
    contentEl.innerHTML = '<span></span><span></span><span></span>';
    
    messageEl.appendChild(contentEl);
    messagesDiv.appendChild(messageEl);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

function removeRAGLoadingMessage() {
    const loadingEl = document.getElementById('ragLoading');
    if (loadingEl) {
        loadingEl.remove();
    }
}

function addRAGContext(context, sources, confidence) {
    const messagesDiv = document.getElementById('ragChatMessages');
    const lastMessage = messagesDiv.lastElementChild;
    
    if (lastMessage && lastMessage.querySelector('.message-content')) {
        const contentEl = lastMessage.querySelector('.message-content');
        
        let contextHTML = '<div class="context-section">';
        contextHTML += `<div class="context-header">📚 Sources (Confidence: ${(confidence * 100).toFixed(0)}%)</div>`;
        
        context.forEach((ctx, i) => {
            contextHTML += `<div class="context-item">
                <strong>${ctx.filename}</strong> (${(ctx.similarity * 100).toFixed(0)}% match)
                <br><small>${ctx.content}</small>
            </div>`;
        });
        
        contextHTML += '</div>';
        contentEl.innerHTML += contextHTML;
    }
}

function formatMessageContent(content) {
    // Basic markdown-like formatting
    return content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>')
        .replace(/```(.*?)```/gs, '<pre>$1</pre>');
}

function showRAGError(message) {
    const messagesDiv = document.getElementById('ragChatMessages');
    const messageEl = document.createElement('div');
    messageEl.className = 'rag-message system';
    
    const contentEl = document.createElement('div');
    contentEl.className = 'message-content';
    contentEl.innerHTML = `❌ ${message}`;
    
    messageEl.appendChild(contentEl);
    messagesDiv.appendChild(messageEl);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
}

/**
 * Handle document upload
 */
async function handleDocumentUpload(event) {
    const files = event.target.files;
    
    for (const file of files) {
        await uploadDocument(file);
    }
    
    // Reset input
    event.target.value = '';
}

function handleDocumentDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    
    const dt = event.dataTransfer;
    const files = dt.files;
    
    for (const file of files) {
        uploadDocument(file);
    }
    
    // Remove drag-over styling
    event.currentTarget.classList.remove('dragover');
}

async function uploadDocument(file) {
    // Validate file type
    const allowedTypes = ['application/pdf', 'text/plain', 'application/json'];
    if (!allowedTypes.includes(file.type)) {
        showRAGError(`File type not supported: ${file.name}. Allowed: PDF, TXT, JSON`);
        return;
    }
    
    // Validate file size (max 10MB)
    if (file.size > 10 * 1024 * 1024) {
        showRAGError(`File too large: ${file.name}. Max 10MB`);
        return;
    }
    
    // Show upload progress
    console.log(`Uploading: ${file.name}`);
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('/api/rag/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            throw new Error(`Upload failed: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log('Upload successful:', data);
        
        // Reload documents list
        loadDocuments();
        loadRAGStats();
        
        // Add system message
        addRAGMessage(`✅ Document "${file.name}" uploaded successfully with ${data.chunks} chunks`, 'system');
        
    } catch (error) {
        console.error('Upload error:', error);
        showRAGError(`Failed to upload ${file.name}: ${error.message}`);
    }
}

/**
 * Load and display documents
 */
async function loadDocuments() {
    try {
        const response = await fetch('/api/rag/documents');
        if (!response.ok) {
            throw new Error('Failed to fetch documents');
        }
        
        const data = await response.json();
        RAG_STATE.documents = data.documents;
        
        displayDocuments(data.documents);
        
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

function displayDocuments(documents) {
    const listDiv = document.getElementById('documentsList');
    
    if (documents.length === 0) {
        listDiv.innerHTML = '<p style="text-align:center;color:#999;">No documents uploaded</p>';
        return;
    }
    
    listDiv.innerHTML = '';
    
    documents.forEach(doc => {
        const docEl = document.createElement('div');
        docEl.className = 'document-item';
        
        const name = document.createElement('span');
        name.className = 'document-name';
        name.textContent = doc.filename;
        name.title = doc.filename;
        
        const info = document.createElement('span');
        info.className = 'document-size';
        info.textContent = `${doc.chunks} chunks`;
        
        const deleteBtn = document.createElement('button');
        deleteBtn.className = 'document-delete';
        deleteBtn.textContent = '🗑️';
        deleteBtn.onclick = () => deleteDocument(doc.id);
        
        docEl.appendChild(name);
        docEl.appendChild(info);
        docEl.appendChild(deleteBtn);
        listDiv.appendChild(docEl);
    });
}

async function deleteDocument(docId) {
    if (!confirm('Are you sure you want to delete this document?')) {
        return;
    }
    
    try {
        const response = await fetch(`/api/rag/documents/${docId}`, {
            method: 'DELETE'
        });
        
        if (!response.ok) {
            throw new Error('Failed to delete document');
        }
        
        loadDocuments();
        loadRAGStats();
        addRAGMessage('Document deleted successfully', 'system');
        
    } catch (error) {
        showRAGError(`Failed to delete document: ${error.message}`);
    }
}

/**
 * Update RAG statistics
 */
async function loadRAGStats() {
    try {
        const response = await fetch('/api/rag/stats');
        if (!response.ok) {
            throw new Error('Failed to fetch stats');
        }
        
        const stats = await response.json();
        updateRAGStatsDisplay(stats);
        
    } catch (error) {
        console.error('Error loading RAG stats:', error);
    }
}

function updateRAGStatsDisplay(stats) {
    document.getElementById('statDocs').textContent = stats.documents || 0;
    document.getElementById('statChunks').textContent = stats.total_chunks || 0;
    document.getElementById('statQueries').textContent = RAG_STATE.queryCount;
}

function updateRAGStats() {
    document.getElementById('statQueries').textContent = RAG_STATE.queryCount;
}

/**
 * Drag and drop handling
 */
document.addEventListener('dragover', (e) => {
    e.preventDefault();
    const uploadArea = document.querySelector('.upload-area');
    if (uploadArea) {
        uploadArea.classList.add('dragover');
    }
});

document.addEventListener('dragleave', (e) => {
    e.preventDefault();
    const uploadArea = document.querySelector('.upload-area');
    if (uploadArea) {
        uploadArea.classList.remove('dragover');
    }
});

document.addEventListener('drop', (e) => {
    e.preventDefault();
    const uploadArea = document.querySelector('.upload-area');
    if (uploadArea) {
        uploadArea.classList.remove('dragover');
    }
});
