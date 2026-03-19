// Global state
let currentTab = 'dashboard';
let isProcessing = false;
let processingChart = null;
let statusCheckInterval = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM Content Loaded - Initializing application');
    try {
        setupEventListeners();
        refreshStats();
        setupDragDrop();
        loadFiles();
        checkProcessingStatus();
        console.log('Application initialized successfully');
    } catch (error) {
        console.error('Initialization error:', error);
    }
});

// Setup event listeners
function setupEventListeners() {
    console.log('Setting up event listeners...');
    
    // Tab switching
    document.querySelectorAll('.menu-item').forEach(item => {
        item.addEventListener('click', function() {
            const tab = this.getAttribute('data-tab');
            console.log('Switching to tab:', tab);
            switchTab(tab);
        });
    });

    // File input
    const fileInput = document.getElementById('file-input');
    if (fileInput) {
        fileInput.addEventListener('change', handleFileSelect);
        console.log('File input listener added');
    }

    // Threshold slider
    const thresholdSlider = document.getElementById('confidence-threshold');
    if (thresholdSlider) {
        thresholdSlider.addEventListener('input', function() {
            document.getElementById('threshold-value').textContent = this.value;
        });
    }

    // Periodic status check
    statusCheckInterval = setInterval(checkProcessingStatus, 1000);
}

// Switch tabs
function switchTab(tabName) {
    console.log('Switching tab to:', tabName);
    
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    // Remove active from all menu items
    document.querySelectorAll('.menu-item').forEach(item => {
        item.classList.remove('active');
    });

    // Show selected tab
    const targetTab = document.getElementById(tabName);
    if (targetTab) {
        targetTab.classList.add('active');
        console.log('Tab activated:', tabName);
    } else {
        console.error('Tab not found:', tabName);
    }

    // Mark menu item as active
    const menuItem = document.querySelector(`[data-tab="${tabName}"]`);
    if (menuItem) {
        menuItem.classList.add('active');
    }

    currentTab = tabName;

    // Load data for specific tabs
    if (tabName === 'results') {
        loadResults();
    }
}

// Drag and drop setup
function setupDragDrop() {
    const dropZone = document.getElementById('drop-zone');
    
    if (!dropZone) {
        console.warn('Drop zone element not found');
        return;
    }

    dropZone.addEventListener('dragover', function(e) {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', function() {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', function(e) {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        handleFiles(e.dataTransfer.files);
    });
    
    console.log('Drag and drop setup complete');
}

// Handle file selection
function handleFileSelect(e) {
    handleFiles(e.target.files);
}

// Handle files (upload)
async function handleFiles(files) {
    const formData = new FormData();

    for (let file of files) {
        formData.append('files', file);
    }

    // Show upload progress
    document.getElementById('upload-progress').style.display = 'block';
    document.getElementById('drop-zone').style.display = 'none';

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok) {
            showToast(`${data.total} file(s) uploaded successfully!`, 'success');
            loadFiles();
            
            // Show summary
            const summary = document.getElementById('upload-summary');
            document.getElementById('summary-text').innerHTML = `
                <strong>${data.total}</strong> file(s) uploaded successfully<br>
                ${data.errors.length > 0 ? `<span style="color: #e74c3c;">${data.errors.length} error(s) occurred</span>` : ''}
            `;
            summary.style.display = 'block';
        } else {
            showToast('Upload failed: ' + data.error, 'error');
        }

        document.getElementById('upload-progress').style.display = 'none';
        document.getElementById('drop-zone').style.display = 'block';

    } catch (error) {
        showToast('Upload error: ' + error.message, 'error');
        document.getElementById('upload-progress').style.display = 'none';
        document.getElementById('drop-zone').style.display = 'block';
    }
}

// Load files list
async function loadFiles() {
    try {
        const response = await fetch('/api/files');
        const data = await response.json();

        if (data.files && data.files.length > 0) {
            const filesList = document.getElementById('files-list');
            filesList.innerHTML = '';

            data.files.forEach(file => {
                const fileSize = (file.size / 1024 / 1024).toFixed(2);
                const fileDate = new Date(file.modified * 1000).toLocaleDateString();

                const fileItem = document.createElement('div');
                fileItem.className = 'file-item';
                fileItem.innerHTML = `
                    <div class="file-item-info">
                        <div class="file-item-name">${file.name}</div>
                        <div class="file-item-meta">${fileSize} MB • ${fileDate}</div>
                    </div>
                    <div class="file-item-actions">
                        <button class="file-item-delete" onclick="deleteFile('${file.name}')">Delete</button>
                    </div>
                `;
                filesList.appendChild(fileItem);
            });

            document.getElementById('files-list-container').style.display = 'block';
            document.getElementById('stat-files').textContent = data.files.length;
        }
    } catch (error) {
        console.error('Error loading files:', error);
    }
}

// Delete file
async function deleteFile(filename) {
    if (confirm(`Delete ${filename}?`)) {
        try {
            const response = await fetch(`/api/delete-file/${filename}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                showToast('File deleted', 'success');
                loadFiles();
            } else {
                showToast('Delete failed', 'error');
            }
        } catch (error) {
            showToast('Error: ' + error.message, 'error');
        }
    }
}

// Clear input folder
function clearInputFolder() {
    openModal(
        'Clear Input Folder?',
        'This will delete all uploaded documents. This action cannot be undone.',
        'clearInputConfirmed'
    );
}

// Confirmed clear input
async function clearInputConfirmed() {
    try {
        const response = await fetch('/api/clear-input', {
            method: 'POST'
        });

        if (response.ok) {
            showToast('Input folder cleared', 'success');
            loadFiles();
            closeModal();
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'error');
    }
}

// Start processing
async function startProcessing() {
    console.log('Start processing clicked');
    
    if (isProcessing) {
        showToast('Processing already in progress', 'warning');
        return;
    }

    try {
        console.log('Sending process request to server...');
        const response = await fetch('/api/process', {
            method: 'POST'
        });

        const data = await response.json();
        
        if (response.ok) {
            isProcessing = true;
            switchTab('processing');
            updateProcessingUI();
            showToast('Processing started!', 'success');
            console.log('Processing started successfully');
        } else {
            showToast('Error: ' + (data.error || 'Unknown error'), 'error');
            console.error('Processing error:', data);
        }
    } catch (error) {
        showToast('Error: ' + error.message, 'error');
        console.error('Fetch error:', error);
    }
}

// Stop processing
function stopProcessing() {
    console.log('Stop processing clicked');
    isProcessing = false;
    showToast('Processing stopped', 'warning');
    updateProcessingUI();
}

// Check processing status
async function checkProcessingStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();

        if (data.is_processing) {
            isProcessing = true;
            updateProgressBar(data.progress);
            updateCurrentFile(data.current_file);
            updateProcessingUI();
        } else if (isProcessing && data.progress === 100) {
            isProcessing = false;
            updateProgressBar(100);
            updateProcessingUI();
            loadResults();
            showToast('Processing completed!', 'success');
        }

        if (data.errors && data.errors.length > 0) {
            showErrors(data.errors);
        }

    } catch (error) {
        console.error('Error checking status:', error);
    }
}

// Update progress bar
function updateProgressBar(progress) {
    document.getElementById('progress-fill').style.width = progress + '%';
    document.getElementById('main-progress-fill').style.width = progress + '%';
    document.getElementById('progress-percentage').textContent = Math.round(progress) + '%';

    if (progress === 0) {
        document.getElementById('progress-status').textContent = 'Starting...';
    } else if (progress < 50) {
        document.getElementById('progress-status').textContent = 'Processing...';
    } else if (progress < 100) {
        document.getElementById('progress-status').textContent = 'Almost done...';
    } else {
        document.getElementById('progress-status').textContent = 'Complete!';
    }
}

// Update current file
function updateCurrentFile(filename) {
    if (filename) {
        document.getElementById('current-file-info').innerHTML = `
            <div style="text-align: left;">
                <p><strong>File:</strong> ${filename}</p>
                <p><strong>Status:</strong> <span style="color: var(--secondary-color);">Processing...</span></p>
            </div>
        `;
    }
}

// Update processing UI
function updateProcessingUI() {
    console.log('Updating processing UI, isProcessing:', isProcessing);
    
    const startBtn = document.getElementById('btn-start-process');
    const stopBtn = document.getElementById('btn-stop-process');
    const progressContainer = document.getElementById('progress-container');
    const noActivityDiv = document.getElementById('no-activity');

    if (!startBtn || !stopBtn || !progressContainer || !noActivityDiv) {
        console.warn('Some UI elements not found:', {
            startBtn: !!startBtn,
            stopBtn: !!stopBtn,
            progressContainer: !!progressContainer,
            noActivityDiv: !!noActivityDiv
        });
        return;
    }

    if (isProcessing) {
        startBtn.style.display = 'none';
        stopBtn.style.display = 'block';
        progressContainer.style.display = 'block';
        noActivityDiv.style.display = 'none';
        console.log('UI set to processing mode');

        // Animate pipeline steps
        document.querySelectorAll('.pipeline-step').forEach(step => {
            step.classList.remove('active', 'completed');
        });
        const ocrStep = document.getElementById('step-ocr');
        if (ocrStep) {
            ocrStep.classList.add('active');
        }

    } else {
        startBtn.style.display = 'block';
        stopBtn.style.display = 'none';
        
        const progressPercentage = document.getElementById('progress-percentage');
        if (!progressPercentage || progressPercentage.textContent !== '100%') {
            progressContainer.style.display = 'none';
            noActivityDiv.style.display = 'block';
        }
        console.log('UI set to idle mode');
    }
}

// Load results
async function loadResults() {
    try {
        const response = await fetch('/api/results');
        const data = await response.json();

        if (data.total_processed && data.total_processed > 0) {
            displayResults(data);
        } else {
            document.getElementById('results-container').style.display = 'none';
            document.getElementById('no-results').style.display = 'block';
        }
    } catch (error) {
        console.error('Error loading results:', error);
    }
}

// Display results
function displayResults(data) {
    document.getElementById('results-container').style.display = 'block';
    document.getElementById('no-results').style.display = 'none';

    // Update summary
    document.getElementById('result-total').textContent = data.total_processed;
    document.getElementById('result-success').textContent = data.successful;
    document.getElementById('result-failed').textContent = data.failed;

    const successRate = data.total_processed > 0 
        ? Math.round((data.successful / data.total_processed) * 100) 
        : 0;
    document.getElementById('result-rate').textContent = successRate + '%';

    // Display document types
    const typeDetails = document.getElementById('type-details');
    typeDetails.innerHTML = '';

    Object.entries(data.documents_by_type).forEach(([type, count]) => {
        if (count > 0) {
            const typeCard = document.createElement('div');
            typeCard.className = 'type-card';
            typeCard.innerHTML = `
                <h3>${type}</h3>
                <div class="type-count">${count}</div>
                <p>${count === 1 ? 'document' : 'documents'}</p>
            `;
            typeDetails.appendChild(typeCard);
        }
    });

    // Create chart
    createChart(data.documents_by_type);
}

// Create chart
function createChart(documentsByType) {
    const ctx = document.getElementById('type-chart');
    if (!ctx) {
        console.warn('Chart element not found');
        return;
    }

    const labels = Object.keys(documentsByType).filter(k => documentsByType[k] > 0);
    const values = labels.map(k => documentsByType[k]);
    const colors = [
        '#3498db',
        '#2ecc71',
        '#e74c3c',
        '#f39c12',
        '#9b59b6'
    ];

    if (processingChart) {
        processingChart.destroy();
    }

    processingChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: colors.slice(0, labels.length),
                borderColor: '#fff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            }
        }
    });
}

// Download report
function downloadReport(reportType) {
    window.location.href = `/api/download/${reportType}`;
}

// Refresh stats
async function refreshStats() {
    try {
        console.log('Refreshing stats...');
        const response = await fetch('/api/stats');
        const data = await response.json();

        if (data) {
            const filesElement = document.getElementById('stat-files');
            const outputsElement = document.getElementById('stat-outputs');
            
            if (filesElement) filesElement.textContent = data.input_files;
            if (outputsElement) outputsElement.textContent = data.output_files;
            
            console.log('Stats refreshed:', data);
        }
    } catch (error) {
        console.error('Error refreshing stats:', error);
    }
}

// Show errors
function showErrors(errors) {
    const errorContainer = document.getElementById('error-messages');
    const errorList = document.getElementById('error-list');

    if (errors.length > 0) {
        errorList.innerHTML = '';
        errors.forEach(error => {
            const errorItem = document.createElement('div');
            errorItem.className = 'error-item';
            errorItem.textContent = error;
            errorList.appendChild(errorItem);
        });
        errorContainer.style.display = 'block';
    }
}

// Toast notification
function showToast(message, type = 'info') {
    console.log('Toast:', type, message);
    
    const toast = document.getElementById('toast');
    if (!toast) {
        console.warn('Toast element not found');
        alert(message);  // Fallback to alert
        return;
    }
    
    toast.textContent = message;
    toast.className = `toast show ${type}`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// Modal functions
function openModal(title, message, confirmAction) {
    const modal = document.getElementById('modal');
    document.getElementById('modal-title').textContent = title;
    document.getElementById('modal-message').textContent = message;

    const confirmBtn = document.getElementById('modal-confirm-btn');
    confirmBtn.onclick = function() {
        if (typeof window[confirmAction] === 'function') {
            window[confirmAction]();
        }
    };

    modal.classList.add('show');
}

function closeModal() {
    document.getElementById('modal').classList.remove('show');
}

// Confirm actions
function confirmClearInput() {
    openModal(
        'Clear Input Folder?',
        'Delete all uploaded documents? This cannot be undone.',
        'clearInputConfirmed'
    );
}

function confirmClearOutput() {
    openModal(
        'Clear Output Folder?',
        'Delete all generated reports? This cannot be undone.',
        'clearOutputConfirmed'
    );
}

async function clearOutputConfirmed() {
    showToast('Output folder cleared', 'success');
    closeModal();
}

function confirmAction() {
    closeModal();
}

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function formatDate(date) {
    return new Date(date).toLocaleDateString();
}
