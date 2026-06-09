/**
 * PII Shield AI Chrome Extension - Popup Controller
 * 
 * Manages the settings panel, displays privacy statistics, lists detected
 * entities, shows real-time replacement mappings, and handles API connection tests.
 */

// ============================================================================
// Constants & Keys
// ============================================================================

const STORAGE_KEYS = {
    // Sync storage settings
    ENABLED: 'piiShield_enabled',
    AUTO_REDACT: 'piiShield_autoRedact',
    REQUIRE_APPROVAL: 'piiShield_requireApproval',
    SHOW_NOTIFICATIONS: 'piiShield_showNotifications',
    BACKEND_URL: 'piiShield_backendUrl',
    
    // Local storage stats & mappings
    TEXT_ANALYZED_COUNT: 'piiShield_textAnalyzedCount',
    PII_DETECTED_COUNT: 'piiShield_piiDetectedCount',
    PII_REDACTED_COUNT: 'piiShield_piiRedactedCount',
    ENTITY_SUMMARY: 'piiShield_entitySummary',
    LATEST_MAPPINGS: 'piiShield_latestMappings'
};

const DEFAULT_SETTINGS = {
    enabled: true,
    autoRedact: true,
    requireApproval: true,
    showNotifications: true,
    backendUrl: 'http://localhost:8000'
};

// ============================================================================
// DOM Elements Map
// ============================================================================

const elements = {
    enableExtension: document.getElementById('enableExtension'),
    requireApproval: document.getElementById('requireApproval'),
    autoRedact: document.getElementById('autoRedact'),
    showNotifications: document.getElementById('showNotifications'),
    backendUrl: document.getElementById('backendUrl'),
    statusIndicator: document.getElementById('statusIndicator'),
    docFileInput: document.getElementById('docFileInput'),
    analyzeDocBtn: document.getElementById('analyzeDocBtn'),
    downloadAnonymized: document.getElementById('downloadAnonymized'),
    docPreviewContainer: document.getElementById('docPreviewContainer'),
    docOriginalText: document.getElementById('docOriginalText'),
    docAnonymizedText: document.getElementById('docAnonymizedText'),
    
    textAnalyzedCount: document.getElementById('textAnalyzedCount'),
    piiDetectedCount: document.getElementById('piiDetectedCount'),
    piiRedactedCount: document.getElementById('piiRedactedCount'),
    
    recentMappings: document.getElementById('recentMappings'),
    entityList: document.getElementById('entityList'),
    
    resetStats: document.getElementById('resetStats'),
    exportData: document.getElementById('exportData'),
    statusMessage: document.getElementById('statusMessage'),
    
    viewLogsLink: document.getElementById('viewLogsLink'),
    helpLink: document.getElementById('helpLink')
};

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('PII Shield AI Popup Dashboard Initializing...');
    
    // 1. Load configuration and state
    await loadSettings();
    
    // 2. Load dashboard stats
    await loadStatistics();
    
    // 3. Populate recent mappings
    await loadRecentMappings();
    
    // 4. Run API status connection check
    await checkBackendHealth();
    
    // 5. Setup event listener bindings
    setupEventListeners();
});

// ============================================================================
// Settings Manager
// ============================================================================

/**
 * Load configuration from sync storage
 */
async function loadSettings() {
    try {
        const settings = await chrome.storage.sync.get([
            STORAGE_KEYS.ENABLED,
            STORAGE_KEYS.REQUIRE_APPROVAL,
            STORAGE_KEYS.AUTO_REDACT,
            STORAGE_KEYS.SHOW_NOTIFICATIONS,
            STORAGE_KEYS.BACKEND_URL
        ]);
        
        elements.enableExtension.checked = settings[STORAGE_KEYS.ENABLED] !== false;
        elements.requireApproval.checked = settings[STORAGE_KEYS.REQUIRE_APPROVAL] !== false;
        elements.autoRedact.checked = settings[STORAGE_KEYS.AUTO_REDACT] !== false;
        elements.showNotifications.checked = settings[STORAGE_KEYS.SHOW_NOTIFICATIONS] !== false;
        elements.backendUrl.value = settings[STORAGE_KEYS.BACKEND_URL] || DEFAULT_SETTINGS.backendUrl;
        
    } catch (error) {
        console.error('Error loading settings:', error);
        showToast('Error loading configuration', 'error');
    }
}

/**
 * Persist setting value change
 */
async function saveSetting(key, value) {
    try {
        await chrome.storage.sync.set({ [key]: value });
    } catch (error) {
        console.error(`Error saving setting ${key}:`, error);
        showToast('Failed to save settings', 'error');
    }
}

/**
 * Setup input and button action listeners
 */
function setupEventListeners() {
    // Toggles
    elements.enableExtension.addEventListener('change', (e) => {
        saveSetting(STORAGE_KEYS.ENABLED, e.target.checked);
        updateIconState(e.target.checked);
    });
    
    elements.requireApproval.addEventListener('change', (e) => {
        saveSetting(STORAGE_KEYS.REQUIRE_APPROVAL, e.target.checked);
    });
    
    elements.autoRedact.addEventListener('change', (e) => {
        saveSetting(STORAGE_KEYS.AUTO_REDACT, e.target.checked);
    });
    
    elements.showNotifications.addEventListener('change', (e) => {
        saveSetting(STORAGE_KEYS.SHOW_NOTIFICATIONS, e.target.checked);
    });
    
    // API Endpoint Change with debounce & health check
    let urlTimer = null;
    elements.backendUrl.addEventListener('input', (e) => {
        clearTimeout(urlTimer);
        urlTimer = setTimeout(async () => {
            const url = e.target.value.trim() || DEFAULT_SETTINGS.backendUrl;
            await saveSetting(STORAGE_KEYS.BACKEND_URL, url);
            await checkBackendHealth();
        }, 800);
    });
    
    // Actions
    elements.resetStats.addEventListener('click', resetStatistics);
    elements.exportData.addEventListener('click', exportData);

    // Document anonymization
    elements.analyzeDocBtn.addEventListener('click', handleDocumentAnalyze);
    
    // Info Links
    elements.viewLogsLink.addEventListener('click', (e) => {
        e.preventDefault();
        showToast('Auditor Logs: Safe local sandbox.', 'success');
    });
    elements.helpLink.addEventListener('click', (e) => {
        e.preventDefault();
        chrome.tabs.create({ url: 'https://github.com' });
    });
}

// ============================================================================
// Analytics & Stats Display
// ============================================================================

/**
 * Read and draw numbers on the dashboard
 */
async function loadStatistics() {
    try {
        const storage = await chrome.storage.local.get([
            STORAGE_KEYS.TEXT_ANALYZED_COUNT,
            STORAGE_KEYS.PII_DETECTED_COUNT,
            STORAGE_KEYS.PII_REDACTED_COUNT,
            STORAGE_KEYS.ENTITY_SUMMARY
        ]);
        
        const analyzed = storage[STORAGE_KEYS.TEXT_ANALYZED_COUNT] || 0;
        const detected = storage[STORAGE_KEYS.PII_DETECTED_COUNT] || 0;
        const redacted = storage[STORAGE_KEYS.PII_REDACTED_COUNT] || 0;
        const entitySummary = storage[STORAGE_KEYS.ENTITY_SUMMARY] || {};
        
        elements.textAnalyzedCount.textContent = analyzed;
        elements.piiDetectedCount.textContent = detected;
        elements.piiRedactedCount.textContent = redacted;
        
        updateEntityChips(entitySummary);
    } catch (error) {
        console.error('Error fetching statistics:', error);
    }
}

/**
 * Display entity breakdown using chips
 */
function updateEntityChips(summary) {
    const container = elements.entityList;
    
    if (!summary || Object.keys(summary).length === 0) {
        container.innerHTML = '<p class="no-entities">No data categories intercepted yet</p>';
        return;
    }
    
    let html = '';
    for (const [entity, count] of Object.entries(summary)) {
        if (count > 0) {
            html += `
                <div class="entity-chip">
                    <span class="entity-chip-name">${formatEntityType(entity)}</span>
                    <span class="entity-chip-count">${count}</span>
                </div>
            `;
        }
    }
    
    container.innerHTML = html || '<p class="no-entities">No data categories intercepted yet</p>';
}

/**
 * Format entity names to readable strings
 */
function formatEntityType(type) {
    // e.g., EMAIL_ADDRESS -> Email, AADHAAR -> Aadhaar
    return type
        .toLowerCase()
        .split('_')
        .map(word => word.charAt(0).toUpperCase() + word.slice(1))
        .join(' ');
}

// ============================================================================
// Recent Mappings List
// ============================================================================

/**
 * Load and display the mapping from the last prompt
 */
async function loadRecentMappings() {
    try {
        const storage = await chrome.storage.local.get(STORAGE_KEYS.LATEST_MAPPINGS);
        const mappings = storage[STORAGE_KEYS.LATEST_MAPPINGS];
        
        const container = elements.recentMappings;
        
        if (!mappings || mappings.length === 0) {
            container.innerHTML = `
                <div class="no-mappings">
                    <span class="lock-icon">🔒</span>
                    <p>No PII mapped yet. Your prompts are safe!</p>
                </div>
            `;
            return;
        }
        
        let html = '';
        mappings.forEach(m => {
            html += `
                <div class="mapping-row">
                    <span class="mapping-orig" title="${m.original}">${m.original}</span>
                    <span class="mapping-arrow">→</span>
                    <span class="mapping-synth" title="${m.synthetic}">${m.synthetic}</span>
                    <span class="mapping-badge">${formatEntityType(m.entity_type)}</span>
                </div>
            `;
        });
        
        container.innerHTML = html;
    } catch (error) {
        console.error('Error loading recent mappings:', error);
    }
}

/**
 * Reset statistics database
 */
async function resetStatistics() {
    if (confirm('Reset privacy dashboard statistics and mappings?')) {
        try {
            await chrome.storage.local.set({
                [STORAGE_KEYS.TEXT_ANALYZED_COUNT]: 0,
                [STORAGE_KEYS.PII_DETECTED_COUNT]: 0,
                [STORAGE_KEYS.PII_REDACTED_COUNT]: 0,
                [STORAGE_KEYS.ENTITY_SUMMARY]: {},
                [STORAGE_KEYS.LATEST_MAPPINGS]: []
            });
            
            await loadStatistics();
            await loadRecentMappings();
            showToast('Dashboard cleared', 'success');
        } catch (error) {
            console.error('Error resetting statistics:', error);
            showToast('Failed to clear dashboard', 'error');
        }
    }
}

// ============================================================================
// API Connection Checks
// ============================================================================

/**
 * Query backend health endpoint
 */
async function checkBackendHealth() {
    const backendUrl = elements.backendUrl.value.trim() || DEFAULT_SETTINGS.backendUrl;
    setStatus('checking', 'Checking...');
    
    try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 3000);
        
        const response = await fetch(`${backendUrl}/health`, {
            method: 'GET',
            signal: controller.signal
        });
        
        clearTimeout(timeoutId);
        
        if (response.ok) {
            setStatus('connected', 'API Connected');
        } else {
            setStatus('error', 'API Response Error');
        }
    } catch (error) {
        console.log('Backend offline, defaulting to client-side regex mode:', error);
        setStatus('disconnected', 'Client-Side Mode');
    }
}


/**
 * Handle document upload and anonymization via backend
 */
async function handleDocumentAnalyze() {
    const fileInput = elements.docFileInput;
    if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
        showToast('Select a file first', 'error');
        return;
    }

    const file = fileInput.files[0];
    const backendUrl = elements.backendUrl.value.trim() || DEFAULT_SETTINGS.backendUrl;

    try {
        showToast('Uploading and analyzing document...', 'success');
        const form = new FormData();
        form.append('file', file, file.name);

        const resp = await fetch(`${backendUrl}/document-anonymize`, {
            method: 'POST',
            body: form
        });

        if (!resp.ok) {
            const errorData = await resp.json().catch(() => ({}));
            showToast(errorData.detail || 'Server failed to anonymize document', 'error');
            return;
        }

        const data = await resp.json();
        
        // 1. Populate Text Previews
        elements.docOriginalText.value = data.original_text || '';
        elements.docAnonymizedText.value = data.anonymized_text || '';
        elements.docPreviewContainer.style.display = 'block';

        // 2. Format & Display Mappings on Dashboard
        const mappings = (data.replacements || []).map(r => ({
            original: r.original,
            synthetic: r.synthetic,
            entity_type: r.entity_type
        }));
        
        await chrome.storage.local.set({ [STORAGE_KEYS.LATEST_MAPPINGS]: mappings });
        await loadRecentMappings();

        // 3. Update Dashboard Stats
        const currentStats = await chrome.storage.local.get([
            STORAGE_KEYS.TEXT_ANALYZED_COUNT,
            STORAGE_KEYS.PII_DETECTED_COUNT,
            STORAGE_KEYS.PII_REDACTED_COUNT,
            STORAGE_KEYS.ENTITY_SUMMARY
        ]);

        const newAnalyzed = (currentStats[STORAGE_KEYS.TEXT_ANALYZED_COUNT] || 0) + 1;
        const newDetected = (currentStats[STORAGE_KEYS.PII_DETECTED_COUNT] || 0) + mappings.length;
        const newRedacted = (currentStats[STORAGE_KEYS.PII_REDACTED_COUNT] || 0) + mappings.length;
        
        const summary = currentStats[STORAGE_KEYS.ENTITY_SUMMARY] || {};
        mappings.forEach(m => {
            summary[m.entity_type] = (summary[m.entity_type] || 0) + 1;
        });

        await chrome.storage.local.set({
            [STORAGE_KEYS.TEXT_ANALYZED_COUNT]: newAnalyzed,
            [STORAGE_KEYS.PII_DETECTED_COUNT]: newDetected,
            [STORAGE_KEYS.PII_REDACTED_COUNT]: newRedacted,
            [STORAGE_KEYS.ENTITY_SUMMARY]: summary
        });
        await loadStatistics();

        // 4. Create Anonymized File Blob from Base64
        const binaryString = atob(data.file_base64);
        const bytes = new Uint8Array(binaryString.length);
        for (let i = 0; i < binaryString.length; i++) {
            bytes[i] = binaryString.charCodeAt(i);
        }
        
        const blob = new Blob([bytes], { type: data.mimetype });
        const url = URL.createObjectURL(blob);
        
        const a = elements.downloadAnonymized;
        a.href = url;
        a.download = data.filename;
        a.style.display = 'block';
        a.textContent = `📥 Download Anonymized ${file.name.split('.').pop().toUpperCase()}`;
        
        showToast('Document processed successfully!', 'success');
    } catch (e) {
        console.error('Document anonymize error:', e);
        showToast('Error anonymizing document', 'error');
    }
}

/**
 * Set the status bar style and text
 */
function setStatus(status, text) {
    const pill = elements.statusIndicator;
    pill.className = 'status-indicator-pill';
    
    if (status === 'connected') {
        pill.classList.add('status-connected');
    } else if (status === 'disconnected') {
        pill.classList.add('status-disconnected');
    } else {
        pill.classList.add('status-error');
    }
    
    pill.querySelector('.status-text').textContent = text;
}

/**
 * Tell background page to update icon based on enable setting
 */
function updateIconState(enabled) {
    try {
        chrome.runtime.sendMessage({
            type: 'updateBadge',
            text: enabled ? '' : 'OFF'
        });
    } catch (e) {
        console.error(e);
    }
}

// ============================================================================
// Audit Data Export
// ============================================================================

/**
 * Generate privacy audit log download
 */
async function exportData() {
    try {
        const localData = await chrome.storage.local.get();
        const syncData = await chrome.storage.sync.get();
        
        const auditLog = {
            export_timestamp: new Date().toISOString(),
            engine_status: elements.statusIndicator.querySelector('.status-text').textContent,
            settings: {
                active_shield: syncData[STORAGE_KEYS.ENABLED] !== false,
                require_approval: syncData[STORAGE_KEYS.REQUIRE_APPROVAL] !== false,
                auto_redact_generic: syncData[STORAGE_KEYS.AUTO_REDACT] !== false,
                show_notifications: syncData[STORAGE_KEYS.SHOW_NOTIFICATIONS] !== false,
                api_endpoint: syncData[STORAGE_KEYS.BACKEND_URL] || DEFAULT_SETTINGS.backendUrl
            },
            analytics: {
                prompts_scanned: localData[STORAGE_KEYS.TEXT_ANALYZED_COUNT] || 0,
                pii_intercepted: localData[STORAGE_KEYS.PII_DETECTED_COUNT] || 0,
                anonymizations: localData[STORAGE_KEYS.PII_REDACTED_COUNT] || 0,
                categories: localData[STORAGE_KEYS.ENTITY_SUMMARY] || {}
            },
            session_cache: localData[STORAGE_KEYS.LATEST_MAPPINGS] || []
        };
        
        const json = JSON.stringify(auditLog, null, 2);
        const blob = new Blob([json], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        
        const a = document.createElement('a');
        a.href = url;
        a.download = `pii_shield_audit_log_${Date.now()}.json`;
        a.click();
        
        URL.revokeObjectURL(url);
        showToast('Privacy audit exported!', 'success');
        
    } catch (error) {
        console.error('Error generating privacy audit:', error);
        showToast('Export failed', 'error');
    }
}

// ============================================================================
// UI Feedback Notification
// ============================================================================

/**
 * Draw custom toast message
 */
function showToast(message, type = 'success') {
    const toast = elements.statusMessage;
    toast.textContent = message;
    toast.className = 'toast-feedback';
    toast.classList.add(`toast-${type}`, 'show');
    
    setTimeout(() => {
        toast.className = 'toast-feedback';
        toast.textContent = '';
    }, 3000);
}

// Refresh stats and health checks periodically when popup is open
setInterval(loadStatistics, 3000);
setInterval(loadRecentMappings, 3000);
setInterval(checkBackendHealth, 8000);
