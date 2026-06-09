/**
 * PII Shield AI Chrome Extension - Content Script
 * VERSION: 4.0 — Complete Debug & Hardened Rewrite
 *
 * FIXES in v4.0:
 *   ✅ run_at changed to document_idle in manifest (content script runs after DOM ready)
 *   ✅ SPA URL-change detection via polling/history patching for ChatGPT re-init
 *   ✅ Robust ChatGPT ProseMirror detection (p[data-placeholder], #prompt-textarea)
 *   ✅ Fixed handleKeydown: properly walks up to root contenteditable
 *   ✅ Fixed isAiSendButton: broad SVG + data-testid matching for all AI sites
 *   ✅ Fixed allowSubmit: uses nativeClick + Enter simulation via execCommand
 *   ✅ Comprehensive console logging at every stage
 *   ✅ Statistics always increment on every scan (prompts_scanned++)
 *   ✅ Modal z-index raised to 2147483647 (max) to appear above all site content
 *   ✅ Approval flow: single processing pass, no loops
 *   ✅ isProcessing watchdog reset to 15s for faster recovery
 */

// ============================================================================
// Constants & Configuration
// ============================================================================

const STORAGE_KEYS = {
    ENABLED: 'piiShield_enabled',
    REQUIRE_APPROVAL: 'piiShield_requireApproval',
    AUTO_REDACT: 'piiShield_autoRedact',
    SHOW_NOTIFICATIONS: 'piiShield_showNotifications',
    BACKEND_URL: 'piiShield_backendUrl',
    TEXT_ANALYZED_COUNT: 'piiShield_textAnalyzedCount',
    PII_DETECTED_COUNT: 'piiShield_piiDetectedCount',
    PII_REDACTED_COUNT: 'piiShield_piiRedactedCount',
    ENTITY_SUMMARY: 'piiShield_entitySummary',
    LATEST_MAPPINGS: 'piiShield_latestMappings'
};

const DEFAULT_SETTINGS = {
    enabled: true,
    requireApproval: true,
    autoRedact: true,
    showNotifications: true,
    backendUrl: 'http://localhost:8000'
};

// Local Regex Patterns for client-side fallback
const LOCAL_REGEX_PATTERNS = {
    EMAIL_ADDRESS: /\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b/g,
    PHONE_NUMBER: /\b(?:\+91[\s-]?)?[6-9]\d{9}\b|\b\+?\d{1,4}[\s.-]?\d{3,4}[\s.-]?\d{4}\b/g,
    AADHAAR: /\b\d{4}\s\d{4}\s\d{4}\b|\b\d{12}\b/g,
    PAN: /\b[A-Z]{5}\d{4}[A-Z]\b/g,
    PASSPORT: /\b[A-Z]{1}\d{8}\b|\b[A-Z]{2}\d{7}\b/g
};

// Mock data for local anonymization fallback
const MOCK_DATA = {
    PERSON: [
        'Arjun Sharma', 'Priya Patel', 'Rahul Verma', 'Sneha Rao', 'Amit Singh',
        'Sunita Reddy', 'Vikram Malhotra', 'Ananya Iyer', 'Karan Mehta', 'Divya Nair',
        'Rohan Gupta', 'Pooja Joshi', 'Suresh Kumar', 'Deepika Pillai', 'Naveen Bose',
        'Kavitha Krishnan', 'Manoj Tiwari', 'Shreya Agarwal', 'Aditya Kapoor', 'Ritu Sinha',
        'Harish Pandey', 'Meena Desai', 'Rajesh Bhatt', 'Lakshmi Chandran', 'Sandeep Mishra',
        'Gayatri Rao', 'Prakash Nayak', 'Anjali Deshpande', 'Varun Trivedi', 'Swati Dubey',
        'Vijay Kumar', 'Nalini Murthy', 'Sanjay Choudhary', 'Radha Krishnamurthy', 'Ganesh Patil',
        'Sudha Venkataraman', 'Ramesh Pillai', 'Usha Narayanan', 'Ashok Banerjee', 'Padma Subramaniam'
    ],
    EMAIL_ADDRESS: [
        'arjun.sharma@example.com', 'priya.patel@example.in', 'rahul.verma@testmail.com',
        'sneha.rao@sampledomain.in', 'amit.singh@demo.org', 'sunita.r@exampleco.com',
        'vikram.m@techcorp.in', 'ananya.iyer@sample.net', 'karan.mehta@example.com',
        'divya.nair@testdomain.in', 'rohan.gupta@dummy.org', 'pooja.joshi@fakeemail.com'
    ],
    PHONE_NUMBER: [
        '+91 9123456789', '+91 9876543210', '+91 9012345678', '+91 9898989898',
        '+91 8123456789', '+91 8765432109', '+91 7123456789', '+91 7654321098',
        '+91 9956139256', '+91 9234567890', '+91 9345678901', '+91 9456789012'
    ],
    MOBILE: [
        '+91 9123456789', '+91 9876543210', '+91 9012345678', '+91 9898989898',
        '+91 8123456789', '+91 8765432109', '+91 9956139256', '+91 9234567890'
    ],
    AADHAAR: ['9876 5432 1012', '1234 5678 9012', '5678 1234 9012', '2345 6789 0123'],
    PAN: ['ABCDE1234F', 'XYZAB5678C', 'JKLMN4321D', 'PQRST9999A'],
    PASSPORT: ['Z1234567', 'A7654321', 'F9876543', 'B2345678'],
    LOCATION: [
        'Bengaluru', 'Mumbai', 'Chennai', 'Hyderabad', 'Pune', 'Jaipur',
        'Ahmedabad', 'Kolkata', 'Noida', 'Coimbatore', 'Mysuru', 'Kochi',
        'Chandigarh', 'Nagpur', 'Indore', 'Bhopal', 'Vadodara', 'Lucknow',
        'Patna', 'Visakhapatnam', 'Surat', 'Kanpur', 'Madurai', 'Tiruchirappalli',
        'Salem', 'Erode', 'Tiruppur', 'Mangaluru', 'Nashik', 'Guwahati'
    ],
    ORGANIZATION: [
        'XYZ Technologies', 'Acme Corporation', 'Tech Solutions Pvt Ltd',
        'Innovate India Ltd', 'Global Systems Inc', 'Bharat Industries',
        'Sunrise Enterprises', 'Apex Software Pvt Ltd', 'Synergy Consulting',
        'Vega InfoTech', 'Stellar Innovations', 'Horizon Analytics'
    ]
};


// AI Platform host patterns
const AI_HOSTS = [
    'chatgpt.com',
    'chat.openai.com',
    'openai.com',
    'gemini.google.com',
    'claude.ai',
    'perplexity.ai',
    'deepseek.com'
];

// ============================================================================
// Global State
// ============================================================================

let settings = { ...DEFAULT_SETTINGS };
let isInitialized = false;
let isBypassing = false;
let isProcessing = false;
let activeModal = null;
let watchdogTimer = null;
let lastUrl = location.href;

const sessionMapping = {};
const processedHashes = new Set();
const MAX_PROCESSED_HASHES = 500;
const observedInputs = new WeakSet();

// ============================================================================
// Debug Logging
// ============================================================================

function log(stage, msg, data) {
    const prefix = `[PII Shield][${stage}]`;
    if (data !== undefined) {
        console.log(prefix, msg, data);
    } else {
        console.log(prefix, msg);
    }
}

function warn(stage, msg, data) {
    const prefix = `[PII Shield][${stage}]`;
    if (data !== undefined) {
        console.warn(prefix, msg, data);
    } else {
        console.warn(prefix, msg);
    }
}

function err(stage, msg, data) {
    const prefix = `[PII Shield][${stage}]`;
    if (data !== undefined) {
        console.error(prefix, msg, data);
    } else {
        console.error(prefix, msg);
    }
}

// ============================================================================
// Utility
// ============================================================================

function simpleHash(str) {
    let h = 0;
    for (let i = 0; i < str.length; i++) {
        h = (Math.imul(31, h) + str.charCodeAt(i)) | 0;
    }
    return String(h);
}

function addProcessedHash(hash) {
    processedHashes.add(hash);
    if (processedHashes.size > MAX_PROCESSED_HASHES) {
        const oldest = processedHashes.values().next().value;
        processedHashes.delete(oldest);
    }
}

function resetWatchdog() {
    if (watchdogTimer !== null) {
        clearTimeout(watchdogTimer);
        watchdogTimer = null;
    }
}

function startWatchdog() {
    resetWatchdog();
    watchdogTimer = setTimeout(() => {
        if (isProcessing || isBypassing) {
            warn('WATCHDOG', 'Resetting stuck processing state after 15s');
            isProcessing = false;
            isBypassing = false;
            if (activeModal) {
                try { activeModal.remove(); } catch (_) {}
                activeModal = null;
            }
        }
        watchdogTimer = null;
    }, 15000);
}

function isAiSite() {
    const host = window.location.hostname;
    return AI_HOSTS.some(h => host.includes(h));
}

// ============================================================================
// Initialization
// ============================================================================

async function initialize() {
    log('INIT', 'Content script loaded on:', window.location.href);

    if (isInitialized) {
        log('INIT', 'Already initialized — skipping duplicate init');
        return;
    }
    isInitialized = true;

    log('INIT', '🛡️ PII Shield AI v4.0 starting...');
    await loadSettings();
    log('INIT', 'Settings loaded:', settings);

    if (!settings.enabled) {
        log('INIT', 'Extension is disabled — not attaching listeners');
        return;
    }

    log('INIT', 'AI site detected:', isAiSite(), '| Host:', window.location.hostname);

    injectModalStyles();
    log('INIT', 'Modal styles injected');

    // Attach submit interceptors
    document.addEventListener('keydown', handleKeydown, true);
    document.addEventListener('click', handleClick, true);
    log('INIT', 'Event listeners attached (keydown + click)');

    // Watch for dynamic input elements (SPA navigation)
    observeNewInputElements();

    // SPA URL change detection (for ChatGPT which doesn't do full page reloads)
    setupUrlChangeDetection();

    // Live settings sync
    chrome.storage.onChanged.addListener((changes, area) => {
        if (area === 'sync') {
            log('SETTINGS', 'Settings changed, reloading...');
            loadSettings();
        }
    });

    // Log detected inputs
    setTimeout(() => {
        const inputs = document.querySelectorAll('textarea, [contenteditable="true"], [role="textbox"]');
        log('INIT', `Found ${inputs.length} input elements on page`);
        inputs.forEach((el, i) => {
            log('INIT', `  Input[${i}]:`, el.tagName, el.id || el.className.slice(0, 50));
        });
    }, 2000);
}

async function loadSettings() {
    try {
        const storage = await chrome.storage.sync.get([
            STORAGE_KEYS.ENABLED,
            STORAGE_KEYS.REQUIRE_APPROVAL,
            STORAGE_KEYS.AUTO_REDACT,
            STORAGE_KEYS.SHOW_NOTIFICATIONS,
            STORAGE_KEYS.BACKEND_URL
        ]);
        settings = {
            enabled: storage[STORAGE_KEYS.ENABLED] !== false,
            requireApproval: storage[STORAGE_KEYS.REQUIRE_APPROVAL] !== false,
            autoRedact: storage[STORAGE_KEYS.AUTO_REDACT] !== false,
            showNotifications: storage[STORAGE_KEYS.SHOW_NOTIFICATIONS] !== false,
            backendUrl: storage[STORAGE_KEYS.BACKEND_URL] || DEFAULT_SETTINGS.backendUrl
        };
    } catch (e) {
        err('SETTINGS', 'Failed to load settings:', e);
    }
}

function setupUrlChangeDetection() {
    // Patch history API for SPA detection
    const origPushState = history.pushState;
    history.pushState = function(...args) {
        origPushState.apply(this, args);
        onUrlChange();
    };
    const origReplaceState = history.replaceState;
    history.replaceState = function(...args) {
        origReplaceState.apply(this, args);
        onUrlChange();
    };
    window.addEventListener('popstate', onUrlChange);
}

function onUrlChange() {
    if (location.href !== lastUrl) {
        lastUrl = location.href;
        log('SPA', 'URL changed — re-scanning for inputs:', lastUrl);
        // Re-scan for new inputs after SPA navigation
        setTimeout(() => {
            const inputs = document.querySelectorAll('textarea, [contenteditable="true"], [role="textbox"]');
            log('SPA', `Found ${inputs.length} input elements after navigation`);
        }, 1500);
    }
}

// ============================================================================
// Platform Input Detection
// ============================================================================

/**
 * Climbs from event target up to the actual editable root element.
 */
function getRootEditableElement(element) {
    if (!element) return null;

    // Walk up the DOM tree
    let current = element;
    while (current && current !== document.body) {
        const tag = current.tagName;
        if (tag === 'TEXTAREA' || tag === 'INPUT') {
            return current;
        }
        // Check for contenteditable
        if (current.getAttribute && current.getAttribute('contenteditable') === 'true') {
            return current;
        }
        // ChatGPT ProseMirror
        if (current.classList && (
            current.classList.contains('ProseMirror') ||
            current.id === 'prompt-textarea'
        )) {
            return current;
        }
        // Gemini ql-editor
        if (current.classList && current.classList.contains('ql-editor')) {
            return current;
        }
        // Role textbox
        if (current.getAttribute && current.getAttribute('role') === 'textbox') {
            return current;
        }
        current = current.parentElement;
    }
    return null;
}

/**
 * Check if an element is an AI chat input box.
 * More permissive: if it's ANY textarea or contenteditable, we process it.
 */
function isAiInput(element) {
    if (!element) return false;

    const isTextarea = element.tagName === 'TEXTAREA';
    const isInput = element.tagName === 'INPUT' && element.type !== 'hidden' && element.type !== 'checkbox' && element.type !== 'radio';
    const isContentEditable = element.getAttribute &&
        (element.getAttribute('contenteditable') === 'true' || element.isContentEditable);
    const isRoleTextbox = element.getAttribute && element.getAttribute('role') === 'textbox';

    if (!isTextarea && !isInput && !isContentEditable && !isRoleTextbox) return false;

    const host = window.location.hostname;

    // On known AI sites, be permissive
    if (isAiSite()) {
        log('INPUT', 'AI site input detected:', element.tagName, element.id || '');
        return true;
    }

    // On unknown sites, only intercept if textarea/contenteditable that looks like a chat input
    // (Don't intercept search boxes, login forms, etc.)
    if (isTextarea) {
        const placeholder = (element.placeholder || '').toLowerCase();
        const chatKeywords = ['message', 'prompt', 'ask', 'type', 'chat', 'query', 'search'];
        if (chatKeywords.some(k => placeholder.includes(k))) return true;
    }

    return false;
}

/**
 * Checks if a button is an AI send button.
 * Much more permissive to catch all variations.
 */
function isAiSendButton(btn) {
    if (!btn) return false;
    const host = window.location.hostname;

    // ChatGPT
    if (host.includes('chatgpt.com') || host.includes('openai.com')) {
        const testId = btn.getAttribute('data-testid') || '';
        const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
        const hasSendTestId = testId.includes('send');
        const hasSendLabel = ariaLabel.includes('send');
        const hasSvg = !!btn.querySelector('svg');
        const isCloseToInput = isButtonNearInput(btn);

        log('BTN', 'ChatGPT button check:', { testId, ariaLabel, hasSvg, isCloseToInput });
        return hasSendTestId || hasSendLabel || (hasSvg && isCloseToInput);
    }

    // Gemini
    if (host.includes('gemini.google.com')) {
        const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
        return ariaLabel.includes('send') || btn.classList.contains('send-button');
    }

    // Claude
    if (host.includes('claude.ai')) {
        const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
        const type = btn.getAttribute('type') || '';
        return ariaLabel.includes('send') || type === 'submit' || !!btn.querySelector('svg');
    }

    // Perplexity
    if (host.includes('perplexity.ai')) {
        const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
        return ariaLabel.includes('submit') || ariaLabel.includes('send') || !!btn.querySelector('svg');
    }

    // DeepSeek
    if (host.includes('deepseek.com')) {
        const ariaLabel = (btn.getAttribute('aria-label') || '').toLowerCase();
        return ariaLabel.includes('send') || btn.classList.contains('ds-input__send-btn') || !!btn.querySelector('svg');
    }

    // Generic fallback
    const label = (btn.getAttribute('aria-label') || '').toLowerCase();
    const testId = (btn.getAttribute('data-testid') || '').toLowerCase();
    return label.includes('send') || testId.includes('send') || btn.type === 'submit';
}

/**
 * Check if a button is visually near an input element (within same container).
 */
function isButtonNearInput(btn) {
    const containers = [
        btn.closest('form'),
        btn.closest('[class*="input"]'),
        btn.closest('[class*="composer"]'),
        btn.closest('[class*="chat"]'),
        btn.closest('[class*="prompt"]'),
        btn.closest('div.relative'),
        btn.parentElement,
        btn.parentElement?.parentElement
    ];
    for (const c of containers) {
        if (!c) continue;
        if (c.querySelector('textarea, [contenteditable="true"], [role="textbox"]')) {
            return true;
        }
    }
    return false;
}

/**
 * Find input related to a send button.
 * Tries multiple strategies.
 */
function findRelatedInput(btn) {
    const host = window.location.hostname;

    // ChatGPT specific
    if (host.includes('chatgpt.com') || host.includes('openai.com')) {
        const textarea = document.querySelector('#prompt-textarea');
        if (textarea) return textarea;
    }

    // Search in button's parent containers
    const containers = [
        btn.closest('form'),
        btn.closest('[class*="input"]'),
        btn.closest('[class*="composer"]'),
        btn.closest('[class*="chat"]'),
        btn.closest('[class*="prompt"]'),
        btn.closest('div.relative'),
        btn.parentElement,
        btn.parentElement?.parentElement,
        btn.parentElement?.parentElement?.parentElement
    ];

    for (const c of containers) {
        if (!c) continue;
        const input = c.querySelector('textarea, [contenteditable="true"], [role="textbox"]');
        if (input && getInputValue(input).trim().length > 0) {
            return input;
        }
    }

    // Global fallback — find any focused input or non-empty input
    const allInputs = document.querySelectorAll('textarea, [contenteditable="true"], [role="textbox"]');
    for (const inp of allInputs) {
        if (getInputValue(inp).trim().length > 0) {
            return inp;
        }
    }

    return null;
}

// ============================================================================
// Event Interception — Submit Only
// ============================================================================

function handleKeydown(e) {
    if (!settings.enabled) return;
    if (isBypassing || isProcessing) return;
    if (e.key !== 'Enter' || e.shiftKey) return;

    const input = getRootEditableElement(e.target);
    if (!input) return;
    if (!isAiInput(input)) return;

    const rawText = getInputValue(input);
    if (!rawText || rawText.trim().length < 2) return;

    log('KEYDOWN', 'Enter key intercepted on input:', input.tagName, input.id || '');
    log('KEYDOWN', 'Message text:', rawText.substring(0, 100));

    e.preventDefault();
    e.stopImmediatePropagation();

    handleSubmitInterception(rawText, input, null);
}

function handleClick(e) {
    if (!settings.enabled) return;
    if (isBypassing || isProcessing) return;

    // Walk up from target to find button
    let btn = e.target;
    let found = null;
    for (let i = 0; i < 5; i++) {
        if (!btn) break;
        const tag = btn.tagName;
        if (tag === 'BUTTON' || btn.getAttribute('role') === 'button') {
            found = btn;
            break;
        }
        btn = btn.parentElement;
    }

    if (!found) return;
    if (!isAiSendButton(found)) return;

    const rawInput = findRelatedInput(found);
    if (!rawInput) {
        warn('CLICK', 'Send button found but no related input detected');
        return;
    }

    const input = getRootEditableElement(rawInput) || rawInput;
    const rawText = getInputValue(input);
    if (!rawText || rawText.trim().length < 2) return;

    log('CLICK', 'Send button intercepted:', found.tagName, found.getAttribute('data-testid') || '');
    log('CLICK', 'Message text:', rawText.substring(0, 100));

    e.preventDefault();
    e.stopImmediatePropagation();

    handleSubmitInterception(rawText, input, found);
}

// ============================================================================
// Core Submit Interception
// ============================================================================

async function handleSubmitInterception(rawText, input, btn) {
    if (isProcessing) {
        warn('INTERCEPT', 'Already processing — ignoring duplicate submit');
        return;
    }

    const textHash = simpleHash(rawText.trim());

    if (processedHashes.has(textHash)) {
        log('INTERCEPT', 'Message already processed — allowing through');
        allowSubmit(input, btn);
        return;
    }

    isProcessing = true;
    startWatchdog();

    log('INTERCEPT', `Scanning message (${rawText.length} chars): "${rawText.substring(0, 80)}${rawText.length > 80 ? '…' : ''}"`);

    try {
        // ── Phase 1 + 2: PII Detection ─────────────────────────────────────
        log('DETECT', 'Running PII detection...');
        const entities = await detectPII(rawText);
        log('DETECT', `Detection complete: ${entities.length} entities found`);

        // Always increment prompts_scanned
        await incrementPromptsScanned();

        if (entities.length === 0) {
            log('DETECT', 'No PII detected — submitting original message');
            addProcessedHash(textHash);
            resetWatchdog();
            isProcessing = false;
            allowSubmit(input, btn);
            return;
        }

        log('DETECT', 'PII entities:', entities.map(e => `${e.entity_type}:"${e.text}"`).join(', '));

        // ── Anonymization ──────────────────────────────────────────────────
        log('ANON', 'Anonymizing detected PII...');
        const result = await anonymizePIIText(rawText, entities);

        if (!result) {
            warn('ANON', 'Anonymization failed — submitting original');
            addProcessedHash(textHash);
            resetWatchdog();
            isProcessing = false;
            allowSubmit(input, btn);
            return;
        }

        const { anonymizedText, mappings } = result;
        const anonHash = simpleHash(anonymizedText.trim());
        log('ANON', `Anonymization complete: ${mappings.length} replacements`);
        log('ANON', 'Mappings:', mappings.map(m => `"${m.original}" → "${m.synthetic}"`).join(', '));

        // Update statistics
        await updateStatistics(entities, mappings);

        // ── User-action routing ────────────────────────────────────────────
        if (settings.requireApproval) {
            log('MODAL', 'Showing approval modal...');
            showApprovalModal(
                rawText,
                anonymizedText,
                mappings,

                // onApprove
                async () => {
                    log('MODAL', 'User approved — replacing text and submitting');
                    log('MODAL', 'Original text captured:', rawText);
                    log('MODAL', 'Anonymized text generated:', anonymizedText);
                    
                    silentSetInputValue(input, anonymizedText);
                    
                    // Wait to allow framework state update (yield control to browser)
                    await new Promise(resolve => setTimeout(resolve, 100));
                    
                    // Verify DOM
                    const currentValue = getInputValue(input);
                    if (currentValue.trim() === anonymizedText.trim()) {
                        log('MODAL', 'DOM verification successful');
                    } else {
                        warn('MODAL', 'DOM verification failed/mismatch', {
                            expected: anonymizedText,
                            actual: currentValue
                        });
                        // Fallback: force set it again
                        if (input.tagName === 'TEXTAREA' || input.tagName === 'INPUT') {
                            input.value = anonymizedText;
                        } else {
                            input.innerText = anonymizedText;
                        }
                    }
                    
                    isBypassing = true;
                    addProcessedHash(anonHash);
                    addProcessedHash(textHash);
                    resetWatchdog();
                    log('MODAL', 'Message submission triggered');
                    allowSubmit(input, btn);
                },

                // onBypass (Send Original)
                () => {
                    log('MODAL', 'User chose Send Original');
                    log('MODAL', 'Original text captured:', rawText);
                    isBypassing = true;
                    addProcessedHash(textHash);
                    resetWatchdog();
                    log('MODAL', 'Message submission triggered');
                    allowSubmit(input, btn);
                },

                // onEdit
                () => {
                    log('MODAL', 'User chose Edit — placing anonymized text in input');
                    log('MODAL', 'Original text captured:', rawText);
                    log('MODAL', 'Anonymized text generated:', anonymizedText);
                    addProcessedHash(anonHash);
                    addProcessedHash(textHash);
                    isBypassing = true;
                    silentSetInputValue(input, anonymizedText);
                    isBypassing = false;
                    isProcessing = false;
                    input.focus();
                }
            );
            // isProcessing stays true while modal is open

        } else if (settings.autoRedact) {
            log('AUTO', 'Auto-redact enabled — replacing and submitting');
            log('AUTO', 'Original text captured:', rawText);
            log('AUTO', 'Anonymized text generated:', anonymizedText);
            
            silentSetInputValue(input, anonymizedText);
            
            // Wait to allow framework state update (yield control to browser)
            await new Promise(resolve => setTimeout(resolve, 100));
            
            // Verify DOM
            const currentValue = getInputValue(input);
            if (currentValue.trim() === anonymizedText.trim()) {
                log('AUTO', 'DOM verification successful');
            } else {
                warn('AUTO', 'DOM verification failed/mismatch', {
                    expected: anonymizedText,
                    actual: currentValue
                });
                // Fallback: force set it again
                if (input.tagName === 'TEXTAREA' || input.tagName === 'INPUT') {
                    input.value = anonymizedText;
                } else {
                    input.innerText = anonymizedText;
                }
            }
            
            isBypassing = true;
            addProcessedHash(anonHash);
            addProcessedHash(textHash);
            resetWatchdog();
            log('AUTO', 'Message submission triggered');
            allowSubmit(input, btn);

        } else {
            log('PASSTHROUGH', 'Detection-only mode — submitting as-is');
            addProcessedHash(textHash);
            resetWatchdog();
            isProcessing = false;
            allowSubmit(input, btn);
        }

    } catch (error) {
        err('ERROR', 'Processing error — submitting original to avoid blocking user:', error);
        addProcessedHash(textHash);
        resetWatchdog();
        isProcessing = false;
        allowSubmit(input, btn);
    } finally {
        if (!activeModal && isProcessing) {
            isProcessing = false;
        }
    }
}

/**
 * Find the send button on the page.
 */
function findSendButton() {
    const buttons = document.querySelectorAll('button, [role="button"]');
    for (const btn of buttons) {
        if (isAiSendButton(btn)) {
            return btn;
        }
    }
    return null;
}

/**
 * Allow the message to submit.
 * Uses btn.click() if button available, otherwise simulates Enter key.
 */
function allowSubmit(input, btn) {
    isBypassing = true;

    let targetBtn = btn;
    if (!targetBtn) {
        targetBtn = findSendButton();
        if (targetBtn) {
            log('SUBMIT', 'Found send button fallback:', targetBtn.tagName, targetBtn.getAttribute('data-testid') || '');
        }
    }

    log('SUBMIT', 'Allowing submit via', targetBtn ? 'button click' : 'Enter key simulation');

    try {
        if (targetBtn) {
            // Use MouseEvent to simulate a real click
            const clickEvent = new MouseEvent('click', {
                bubbles: true,
                cancelable: true,
                view: window
            });
            targetBtn.dispatchEvent(clickEvent);
        } else {
            // Try Enter key on the input
            ['keydown', 'keypress', 'keyup'].forEach(evType => {
                const ev = new KeyboardEvent(evType, {
                    key: 'Enter',
                    code: 'Enter',
                    keyCode: 13,
                    which: 13,
                    bubbles: true,
                    cancelable: false
                });
                input.dispatchEvent(ev);
            });
        }
    } catch (e) {
        err('SUBMIT', 'allowSubmit error:', e);
    } finally {
        setTimeout(() => {
            isBypassing = false;
            isProcessing = false;
            log('SUBMIT', 'Submit complete — ready for next message');
        }, 600);
    }
}

// ============================================================================
// Input Value Read / Write
// ============================================================================

function getInputValue(input) {
    if (!input) return '';
    if (input.tagName === 'TEXTAREA' || input.tagName === 'INPUT') {
        return input.value || '';
    }
    // For contenteditable, prefer innerText (preserves line breaks)
    return input.innerText || input.textContent || '';
}

/**
 * Write value to input silently without triggering PII re-detection.
 */
function silentSetInputValue(input, val) {
    if (!input) return false;
    log('WRITE', 'Writing to input element:', input.tagName, input.id || '');

    try {
        if (input.tagName === 'TEXTAREA' || input.tagName === 'INPUT') {
            // Use native setter to bypass React's synthetic event system
            const nativeSetter = Object.getOwnPropertyDescriptor(
                Object.getPrototypeOf(input), 'value'
            )?.set;

            if (nativeSetter) {
                nativeSetter.call(input, val);
            } else {
                input.value = val;
            }

            // Fire input event so React updates its state
            const inputEvent = new InputEvent('input', {
                bubbles: true,
                cancelable: false,
                inputType: 'insertText',
                data: val
            });
            inputEvent._piiShieldSilent = true;
            input.dispatchEvent(inputEvent);

            // Also fire change event
            const changeEvent = new Event('change', { bubbles: true });
            changeEvent._piiShieldSilent = true;
            input.dispatchEvent(changeEvent);

            log('WRITE', 'TEXTAREA/INPUT value set successfully');
            return true;
        }

        if (input.isContentEditable || input.getAttribute('contenteditable') === 'true') {
            input.focus();

            // Select all existing content
            const sel = window.getSelection();
            const range = document.createRange();
            range.selectNodeContents(input);
            sel.removeAllRanges();
            sel.addRange(range);

            // Use execCommand (deprecated but still works in extensions)
            let success = false;
            try {
                success = document.execCommand('insertText', false, val);
            } catch (_) {
                success = false;
            }

            if (!success) {
                // Fallback: direct innerText assignment
                input.innerText = val;
                // Place cursor at end
                const r = document.createRange();
                r.selectNodeContents(input);
                r.collapse(false);
                sel.removeAllRanges();
                sel.addRange(r);
            }

            // Fire input event so frameworks update state
            const ev = new InputEvent('input', {
                bubbles: true,
                cancelable: false,
                inputType: 'insertText',
                data: val
            });
            ev._piiShieldSilent = true;
            input.dispatchEvent(ev);

            log('WRITE', 'ContentEditable value set successfully');
            return true;
        }

        warn('WRITE', 'Unknown input type — cannot set value');
        return false;

    } catch (e) {
        err('WRITE', 'silentSetInputValue failed:', e);
        return false;
    }
}

// ============================================================================
// PII Detection (Phase 1: Local Regex + Phase 2: Backend API)
// ============================================================================

async function detectPII(text) {
    // Phase 1: Local regex scan
    const localEntities = runLocalRegexScan(text);
    log('DETECT', `Phase 1 (local regex): ${localEntities.length} entities`);

    // Phase 2: Backend API scan
    let apiEntities = [];
    try {
        log('DETECT', `Phase 2: calling backend at ${settings.backendUrl}/analyze`);
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 5000);

        const response = await fetch(`${settings.backendUrl}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, language: 'en' }),
            signal: controller.signal
        });
        clearTimeout(timeout);

        if (response.ok) {
            const data = await response.json();
            apiEntities = data.detected_entities || [];
            log('DETECT', `Phase 2 (backend): ${apiEntities.length} entities`);
        } else {
            warn('DETECT', `Backend returned HTTP ${response.status} — using local only`);
        }
    } catch (e) {
        if (e.name === 'AbortError') {
            warn('DETECT', 'Backend timeout (5s) — using local detection only');
        } else {
            warn('DETECT', 'Backend offline — using local detection only:', e.message);
        }
    }

    const all = [...localEntities, ...apiEntities];
    const deduped = deduplicateEntities(all);
    log('DETECT', `Total after dedup: ${deduped.length} entities`);
    return deduped;
}

function runLocalRegexScan(text) {
    const entities = [];
    for (const [type, regex] of Object.entries(LOCAL_REGEX_PATTERNS)) {
        regex.lastIndex = 0;
        let match;
        while ((match = regex.exec(text)) !== null) {
            const matchVal = match[0];
            let valid = true;

            if (type === 'AADHAAR') {
                const clean = matchVal.replace(/\s/g, '');
                if (clean.length !== 12 || /^(.)\1{11}$/.test(clean)) valid = false;
            } else if (type === 'PAN') {
                if (matchVal.length !== 10) valid = false;
            } else if (type === 'PASSPORT') {
                if (matchVal.length !== 9) valid = false;
            }

            if (valid) {
                entities.push({
                    entity_type: type,
                    start: match.index,
                    end: match.index + matchVal.length,
                    score: 0.95,
                    text: matchVal,
                    source: 'local'
                });
            }
        }
    }
    return entities;
}

function deduplicateEntities(entities) {
    const PRIORITY = {
        AADHAAR: 100, PAN: 100, PASSPORT: 100,
        EMAIL_ADDRESS: 90, MOBILE: 85, PHONE_NUMBER: 80,
        PERSON: 70, LOCATION: 60, ORGANIZATION: 50,
        DEFAULT: 40
    };

    const sorted = [...entities].sort((a, b) => {
        const pa = PRIORITY[a.entity_type] || PRIORITY.DEFAULT;
        const pb = PRIORITY[b.entity_type] || PRIORITY.DEFAULT;
        if (pb !== pa) return pb - pa;
        if (b.score !== a.score) return b.score - a.score;
        return (b.end - b.start) - (a.end - a.start);
    });

    const seen = [];
    const final = [];
    for (const ent of sorted) {
        const overlaps = seen.some(s => ent.start < s.end && ent.end > s.start);
        if (!overlaps) {
            seen.push(ent);
            final.push(ent);
        }
    }

    return final.sort((a, b) => a.start - b.start);
}

// ============================================================================
// PII Anonymization
// ============================================================================

async function anonymizePIIText(text, entities) {
    try {
        log('ANON', `Calling backend at ${settings.backendUrl}/anonymize`);
        const controller = new AbortController();
        const timeout = setTimeout(() => controller.abort(), 5000);

        const response = await fetch(`${settings.backendUrl}/anonymize`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, entities, language: 'en' }),
            signal: controller.signal
        });
        clearTimeout(timeout);

        if (response.ok) {
            const data = await response.json();
            if (data.replacements) {
                data.replacements.forEach(r => {
                    if (r.original && r.synthetic) {
                        sessionMapping[r.original] = r.synthetic;
                    }
                });
            }
            log('ANON', 'Backend anonymization successful');
            return {
                anonymizedText: data.anonymized_text,
                mappings: data.replacements || []
            };
        } else {
            warn('ANON', `Backend anonymize returned HTTP ${response.status} — using local fallback`);
        }
    } catch (e) {
        if (e.name === 'AbortError') {
            warn('ANON', 'Backend anonymize timeout — using local fallback');
        } else {
            warn('ANON', 'Backend anonymizer unavailable — using local fallback:', e.message);
        }
    }

    log('ANON', 'Using local fallback anonymizer');
    return localAnonymize(text, entities);
}

function localAnonymize(text, entities) {
    const mappings = [];
    const reversed = [...entities].sort((a, b) => b.start - a.start);
    let anonymized = text;

    for (const ent of reversed) {
        const orig = ent.text;
        const type = ent.entity_type;

        let synth;
        if (sessionMapping[orig]) {
            synth = sessionMapping[orig];
        } else {
            synth = pickMockValue(orig, type);
            sessionMapping[orig] = synth;
        }

        anonymized = anonymized.slice(0, ent.start) + synth + anonymized.slice(ent.end);
        mappings.unshift({
            original: orig,
            synthetic: synth,
            entity_type: type,
            position: { start: ent.start, end: ent.end }
        });
    }

    return { anonymizedText: anonymized, mappings };
}

function pickMockValue(orig, type) {
    const list = MOCK_DATA[type] || MOCK_DATA.PERSON;
    let h = 0;
    for (let i = 0; i < orig.length; i++) {
        h = (Math.imul(31, h) + orig.charCodeAt(i)) | 0;
    }
    const idx = Math.abs(h) % list.length;
    return list[idx];
}

// ============================================================================
// Statistics
// ============================================================================

async function incrementPromptsScanned() {
    try {
        const storage = await chrome.storage.local.get([STORAGE_KEYS.TEXT_ANALYZED_COUNT]);
        const count = (storage[STORAGE_KEYS.TEXT_ANALYZED_COUNT] || 0) + 1;
        await chrome.storage.local.set({ [STORAGE_KEYS.TEXT_ANALYZED_COUNT]: count });
        log('STATS', 'Prompts scanned:', count);
    } catch (e) {
        err('STATS', 'Failed to increment prompts_scanned:', e);
    }
}

async function updateStatistics(entities, mappings) {
    try {
        const storage = await chrome.storage.local.get([
            STORAGE_KEYS.PII_DETECTED_COUNT,
            STORAGE_KEYS.PII_REDACTED_COUNT,
            STORAGE_KEYS.ENTITY_SUMMARY
        ]);

        const summary = storage[STORAGE_KEYS.ENTITY_SUMMARY] || {};
        entities.forEach(e => { summary[e.entity_type] = (summary[e.entity_type] || 0) + 1; });

        await chrome.storage.local.set({
            [STORAGE_KEYS.PII_DETECTED_COUNT]: (storage[STORAGE_KEYS.PII_DETECTED_COUNT] || 0) + entities.length,
            [STORAGE_KEYS.PII_REDACTED_COUNT]: (storage[STORAGE_KEYS.PII_REDACTED_COUNT] || 0) + mappings.length,
            [STORAGE_KEYS.ENTITY_SUMMARY]: summary,
            [STORAGE_KEYS.LATEST_MAPPINGS]: mappings
        });

        log('STATS', `Stats updated: +${entities.length} detected, +${mappings.length} redacted`);

        if (settings.showNotifications && mappings.length > 0) {
            chrome.runtime.sendMessage({
                type: 'showNotification',
                title: '🛡️ PII Shield — Message Protected',
                message: `Anonymized ${mappings.length} sensitive value${mappings.length !== 1 ? 's' : ''} before sending.`
            }).catch(() => {});
        }
    } catch (e) {
        err('STATS', 'Failed to update statistics:', e);
    }
}

// ============================================================================
// Approval Modal (In-Page)
// ============================================================================

function injectModalStyles() {
    if (document.getElementById('pii-shield-modal-styles')) return;

    const style = document.createElement('style');
    style.id = 'pii-shield-modal-styles';
    style.textContent = `
        #pii-shield-modal-wrapper {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            width: 100vw !important;
            height: 100vh !important;
            background: rgba(8, 9, 12, 0.80) !important;
            backdrop-filter: blur(12px) !important;
            -webkit-backdrop-filter: blur(12px) !important;
            z-index: 2147483647 !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            opacity: 0;
            transition: opacity 0.25s ease;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif !important;
            color: #f8fafc !important;
            box-sizing: border-box !important;
        }
        #pii-shield-modal-wrapper.pii-visible {
            opacity: 1 !important;
        }
        .pii-modal-box {
            background: linear-gradient(135deg, #101424 0%, #0d0f1a 100%) !important;
            border: 1px solid rgba(255,255,255,0.10) !important;
            border-radius: 20px !important;
            width: 620px !important;
            max-width: 92vw !important;
            max-height: 90vh !important;
            box-shadow: 0 25px 60px rgba(0,0,0,0.7), 0 0 0 1px rgba(99,102,241,0.15) !important;
            display: flex !important;
            flex-direction: column !important;
            overflow: hidden !important;
            transform: scale(0.93);
            transition: transform 0.28s cubic-bezier(0.34, 1.56, 0.64, 1);
        }
        #pii-shield-modal-wrapper.pii-visible .pii-modal-box {
            transform: scale(1) !important;
        }
        .pii-modal-header {
            padding: 18px 24px !important;
            border-bottom: 1px solid rgba(255,255,255,0.08) !important;
            display: flex !important;
            align-items: center !important;
            justify-content: space-between !important;
            flex-shrink: 0 !important;
        }
        .pii-modal-header-logo {
            display: flex !important;
            align-items: center !important;
            gap: 10px !important;
        }
        .pii-logo-badge {
            background: linear-gradient(135deg, #6366f1, #4f46e5) !important;
            padding: 5px 12px !important;
            border-radius: 8px !important;
            font-size: 13px !important;
            font-weight: 800 !important;
            color: #fff !important;
            letter-spacing: 0.02em !important;
        }
        .pii-modal-header h3 {
            font-size: 15px !important;
            font-weight: 700 !important;
            margin: 0 !important;
            color: #f8fafc !important;
        }
        .pii-modal-body {
            padding: 20px 24px !important;
            overflow-y: auto !important;
            max-height: 55vh !important;
            display: flex !important;
            flex-direction: column !important;
            gap: 14px !important;
        }
        .pii-modal-body p {
            font-size: 13px !important;
            color: #94a3b8 !important;
            margin: 0 !important;
            line-height: 1.6 !important;
        }
        .pii-modal-table-container {
            border: 1px solid rgba(255,255,255,0.08) !important;
            border-radius: 10px !important;
            overflow: hidden !important;
            background: rgba(0,0,0,0.20) !important;
        }
        .pii-modal-table {
            width: 100% !important;
            border-collapse: collapse !important;
            font-size: 12px !important;
            text-align: left !important;
        }
        .pii-modal-table th {
            background: rgba(255,255,255,0.04) !important;
            color: #94a3b8 !important;
            padding: 9px 14px !important;
            font-weight: 600 !important;
            border-bottom: 1px solid rgba(255,255,255,0.08) !important;
            font-size: 11px !important;
            text-transform: uppercase !important;
            letter-spacing: 0.04em !important;
        }
        .pii-modal-table td {
            padding: 10px 14px !important;
            border-bottom: 1px solid rgba(255,255,255,0.04) !important;
            color: #e2e8f0 !important;
        }
        .pii-modal-table tr:last-child td { border-bottom: none !important; }
        .pii-val-red { color: #f87171 !important; text-decoration: line-through !important; word-break: break-all !important; }
        .pii-val-green { color: #34d399 !important; font-weight: 600 !important; word-break: break-all !important; }
        .pii-type-badge {
            background: rgba(99,102,241,0.12) !important;
            color: #a5b4fc !important;
            padding: 2px 8px !important;
            border-radius: 4px !important;
            font-size: 10px !important;
            font-weight: 600 !important;
            letter-spacing: 0.03em !important;
            white-space: nowrap !important;
        }
        .pii-modal-preview-title {
            font-size: 11px !important;
            font-weight: 700 !important;
            color: #64748b !important;
            text-transform: uppercase !important;
            letter-spacing: 0.06em !important;
        }
        .pii-modal-preview-box {
            background: rgba(0,0,0,0.35) !important;
            border: 1px solid rgba(255,255,255,0.06) !important;
            border-radius: 8px !important;
            padding: 12px !important;
            font-size: 13px !important;
            line-height: 1.5 !important;
            color: #e2e8f0 !important;
            white-space: pre-wrap !important;
            word-break: break-word !important;
            max-height: 120px !important;
            overflow-y: auto !important;
        }
        .pii-modal-footer {
            padding: 16px 24px !important;
            border-top: 1px solid rgba(255,255,255,0.08) !important;
            display: flex !important;
            justify-content: flex-end !important;
            gap: 8px !important;
            background: rgba(0,0,0,0.12) !important;
            flex-wrap: wrap !important;
            flex-shrink: 0 !important;
        }
        .pii-modal-btn {
            padding: 9px 18px !important;
            border-radius: 8px !important;
            font-size: 12px !important;
            font-weight: 700 !important;
            cursor: pointer !important;
            border: none !important;
            transition: all 0.18s ease !important;
            outline: none !important;
            letter-spacing: 0.02em !important;
        }
        .pii-btn-cancel {
            background: rgba(255,255,255,0.05) !important;
            color: #94a3b8 !important;
            border: 1px solid rgba(255,255,255,0.08) !important;
        }
        .pii-btn-cancel:hover { background: rgba(255,255,255,0.10) !important; color: #f8fafc !important; }
        .pii-btn-edit {
            background: rgba(245,158,11,0.12) !important;
            color: #fde68a !important;
            border: 1px solid rgba(245,158,11,0.25) !important;
        }
        .pii-btn-edit:hover { background: rgba(245,158,11,0.22) !important; }
        .pii-btn-warning {
            background: rgba(239,68,68,0.10) !important;
            color: #fca5a5 !important;
            border: 1px solid rgba(239,68,68,0.25) !important;
        }
        .pii-btn-warning:hover { background: rgba(239,68,68,0.20) !important; }
        .pii-btn-approve {
            background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
            color: #fff !important;
            box-shadow: 0 4px 14px rgba(99,102,241,0.35) !important;
        }
        .pii-btn-approve:hover { transform: translateY(-1px) !important; box-shadow: 0 6px 18px rgba(99,102,241,0.5) !important; }
        .pii-modal-entity-count {
            font-size: 11px !important;
            color: #818cf8 !important;
            font-weight: 700 !important;
            background: rgba(99,102,241,0.12) !important;
            padding: 3px 10px !important;
            border-radius: 20px !important;
        }
        .pii-arrow { color: #475569 !important; font-weight: bold !important; }
    `;
    document.head.appendChild(style);
    log('MODAL', 'Modal styles injected into document head');
}

function showApprovalModal(origText, anonText, mappings, onApprove, onBypass, onEdit) {
    // Remove any existing modal
    if (activeModal) {
        try { activeModal.remove(); } catch (_) {}
        activeModal = null;
    }

    log('MODAL', `Showing approval modal with ${mappings.length} mappings`);

    let tableRows = '';
    mappings.forEach(m => {
        tableRows += `
            <tr>
                <td class="pii-val-red">${escapeHtml(m.original)}</td>
                <td class="pii-arrow">→</td>
                <td class="pii-val-green">${escapeHtml(m.synthetic)}</td>
                <td><span class="pii-type-badge">${escapeHtml(m.entity_type)}</span></td>
            </tr>
        `;
    });

    const wrapper = document.createElement('div');
    wrapper.id = 'pii-shield-modal-wrapper';
    wrapper.innerHTML = `
        <div class="pii-modal-box">
            <div class="pii-modal-header">
                <div class="pii-modal-header-logo">
                    <span class="pii-logo-badge">🛡️ PII Shield AI</span>
                    <h3>Sensitive Data Detected</h3>
                </div>
                <span class="pii-modal-entity-count">${mappings.length} item${mappings.length !== 1 ? 's' : ''} found</span>
            </div>
            <div class="pii-modal-body">
                <p>PII Shield AI intercepted your message before it was sent. Review the detected personal information and choose how to proceed.</p>
                <div class="pii-modal-table-container">
                    <table class="pii-modal-table">
                        <thead>
                            <tr>
                                <th>Original Value</th>
                                <th></th>
                                <th>Anonymized Value</th>
                                <th>Type</th>
                            </tr>
                        </thead>
                        <tbody>${tableRows}</tbody>
                    </table>
                </div>
                <div class="pii-modal-preview-title">📋 Anonymized Preview</div>
                <div class="pii-modal-preview-box">${escapeHtml(anonText)}</div>
            </div>
            <div class="pii-modal-footer">
                <button id="pii-cancel-btn" class="pii-modal-btn pii-btn-cancel">✕ Cancel</button>
                <button id="pii-edit-btn" class="pii-modal-btn pii-btn-edit">✏️ Edit First</button>
                <button id="pii-bypass-btn" class="pii-modal-btn pii-btn-warning">⚠️ Send Original</button>
                <button id="pii-approve-btn" class="pii-modal-btn pii-btn-approve">✅ Approve & Send</button>
            </div>
        </div>
    `;

    document.body.appendChild(wrapper);
    activeModal = wrapper;
    log('MODAL', 'Modal appended to document.body');

    // Trigger animation after paint
    requestAnimationFrame(() => {
        requestAnimationFrame(() => {
            wrapper.classList.add('pii-visible');
            log('MODAL', 'Modal made visible');
        });
    });

    const closeModal = (clearProcessing = true) => {
        if (!activeModal) return;
        activeModal.classList.remove('pii-visible');
        const modalToRemove = activeModal;
        setTimeout(() => {
            try { modalToRemove.remove(); } catch (_) {}
            if (activeModal === modalToRemove) activeModal = null;
            if (clearProcessing) isProcessing = false;
        }, 280);
        log('MODAL', 'Modal closing');
    };

    wrapper.querySelector('#pii-cancel-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        closeModal(true);
        log('MODAL', 'User cancelled — message NOT sent');
    });

    wrapper.querySelector('#pii-bypass-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        closeModal(false);
        onBypass();
    });

    wrapper.querySelector('#pii-edit-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        closeModal(true);
        onEdit();
    });

    wrapper.querySelector('#pii-approve-btn').addEventListener('click', (e) => {
        e.stopPropagation();
        closeModal(false);
        onApprove();
    });

    // Close on backdrop click
    wrapper.addEventListener('click', (e) => {
        if (e.target === wrapper) {
            closeModal(true);
            log('MODAL', 'User clicked backdrop — modal closed');
        }
    });
}

function escapeHtml(text) {
    if (!text) return '';
    return String(text)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// ============================================================================
// MutationObserver — Track new input elements (SPA navigation)
// ============================================================================

function observeNewInputElements() {
    const processEl = (el) => {
        if (!el || observedInputs.has(el)) return;
        const tag = el.tagName;
        if (tag === 'TEXTAREA'
            || (el.getAttribute && el.getAttribute('contenteditable') === 'true')
            || (el.getAttribute && el.getAttribute('role') === 'textbox')) {
            observedInputs.add(el);
            log('DOM', 'New input element detected:', tag, el.id || el.className.slice(0, 40));
        }
    };

    // Initial scan
    document.querySelectorAll('textarea, [contenteditable="true"], [role="textbox"]').forEach(processEl);

    const mo = new MutationObserver(muts => {
        if (isBypassing) return;
        for (const m of muts) {
            if (!m.addedNodes || !m.addedNodes.length) continue;
            m.addedNodes.forEach(node => {
                if (node.nodeType !== 1) return;
                if (node.matches && (
                    node.matches('textarea') ||
                    node.matches('[contenteditable="true"]') ||
                    node.matches('[role="textbox"]')
                )) {
                    processEl(node);
                }
                if (node.querySelectorAll) {
                    node.querySelectorAll('textarea, [contenteditable="true"], [role="textbox"]').forEach(processEl);
                }
            });
        }
    });

    const target = document.body || document.documentElement;
    mo.observe(target, { childList: true, subtree: true });
    log('DOM', 'MutationObserver attached for new input elements');
}

// ============================================================================
// Boot
// ============================================================================

log('BOOT', 'Content script executing on:', window.location.href);
log('BOOT', 'Document readyState:', document.readyState);

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize);
    log('BOOT', 'Waiting for DOMContentLoaded...');
} else {
    initialize();
}
