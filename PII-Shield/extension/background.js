/**
 * PII Shield Chrome Extension - Background Service Worker
 * VERSION: 2.0.0
 *
 * Handles:
 * - Extension installation/updates
 * - Notification management
 * - Message routing between content/popup scripts
 * - Icon badge management
 * - Storage initialization with defaults
 */

// ============================================================================
// Constants
// ============================================================================

const DEFAULT_ICON = 'images/icon-48.png';

// ============================================================================
// Installation
// ============================================================================

chrome.runtime.onInstalled.addListener((details) => {
    console.log('[PII Shield BG] Extension event:', details.reason);

    // Initialize storage with defaults on fresh install
    if (details.reason === 'install') {
        chrome.storage.sync.set({
            'piiShield_enabled': true,
            'piiShield_autoRedact': true,
            'piiShield_requireApproval': true,
            'piiShield_showNotifications': true,
            'piiShield_backendUrl': 'http://localhost:8000'
        }, () => {
            console.log('[PII Shield BG] Default settings stored');
        });
    }

    // Create context menus (remove first to avoid duplicates on update)
    chrome.contextMenus.removeAll(() => {
        chrome.contextMenus.create({
            id: 'piiShield-analyze',
            title: 'Analyze with PII Shield',
            contexts: ['selection']
        });
        chrome.contextMenus.create({
            id: 'piiShield-settings',
            title: 'PII Shield Settings',
            contexts: ['all']
        });
        console.log('[PII Shield BG] Context menus created');
    });
});

// ============================================================================
// Message Handling
// ============================================================================

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log('[PII Shield BG] Message received:', request.type, '| from tab:', sender.tab?.id);

    switch (request.type) {
        case 'showNotification':
            handleShowNotification(request, sender, sendResponse);
            return true;

        case 'updateBadge':
            handleUpdateBadge(request, sender, sendResponse);
            return true;

        case 'getSettings':
            handleGetSettings(request, sender, sendResponse);
            return true;

        case 'logEvent':
            console.log(`[PII Shield BG][EVENT] ${request.event}:`, request.data);
            sendResponse({ success: true });
            return true;

        case 'piiDetected':
            // Content script notifies that PII was detected
            console.log('[PII Shield BG] PII detected event:', request.data);
            // Update badge on active tab
            if (sender.tab?.id) {
                chrome.action.setBadgeText({ text: '!', tabId: sender.tab.id });
                chrome.action.setBadgeBackgroundColor({ color: '#ef4444', tabId: sender.tab.id });
            }
            sendResponse({ success: true });
            return true;

        case 'piiCleared':
            // Content script notifies that submission went through
            if (sender.tab?.id) {
                chrome.action.setBadgeText({ text: '', tabId: sender.tab.id });
            }
            sendResponse({ success: true });
            return true;

        default:
            console.log('[PII Shield BG] Unknown message type:', request.type);
            sendResponse({ success: false, error: 'Unknown message type' });
            return false;
    }
});

// ============================================================================
// Notification Handler
// ============================================================================

async function handleShowNotification(request, sender, sendResponse) {
    try {
        const notifId = `pii-shield-${Date.now()}`;
        await chrome.notifications.create(notifId, {
            type: 'basic',
            iconUrl: DEFAULT_ICON,
            title: request.title || 'PII Shield AI',
            message: request.message || 'PII detected',
            priority: 2,
            requireInteraction: false
        });
        console.log('[PII Shield BG] Notification shown:', notifId);
        sendResponse({ success: true, notifId });
    } catch (error) {
        console.error('[PII Shield BG] Error showing notification:', error);
        sendResponse({ success: false, error: error.message });
    }
}

// ============================================================================
// Badge Handler
// ============================================================================

async function handleUpdateBadge(request, sender, sendResponse) {
    try {
        const tabId = sender.tab?.id || null;
        const opts = tabId ? { tabId } : {};

        if (request.text) {
            await chrome.action.setBadgeText({ text: String(request.text), ...opts });
            await chrome.action.setBadgeBackgroundColor({ color: request.color || '#ef4444', ...opts });
        } else {
            await chrome.action.setBadgeText({ text: '', ...opts });
        }
        sendResponse({ success: true });
    } catch (error) {
        console.error('[PII Shield BG] Error updating badge:', error);
        sendResponse({ success: false, error: error.message });
    }
}

// ============================================================================
// Settings Handler
// ============================================================================

async function handleGetSettings(request, sender, sendResponse) {
    try {
        const settings = await chrome.storage.sync.get([
            'piiShield_enabled',
            'piiShield_autoRedact',
            'piiShield_requireApproval',
            'piiShield_showNotifications',
            'piiShield_backendUrl'
        ]);
        sendResponse({ success: true, settings });
    } catch (error) {
        console.error('[PII Shield BG] Error fetching settings:', error);
        sendResponse({ success: false, error: error.message });
    }
}

// ============================================================================
// Notification Click Handler
// ============================================================================

chrome.notifications.onClicked.addListener((notificationId) => {
    chrome.notifications.clear(notificationId);
});

// ============================================================================
// Tab Monitoring
// ============================================================================

chrome.tabs.onActivated.addListener(async (activeInfo) => {
    try {
        const storage = await chrome.storage.sync.get('piiShield_enabled');
        const enabled = storage['piiShield_enabled'] !== false;
        // Set badge to show status
        await chrome.action.setBadgeText({
            text: enabled ? '' : 'OFF',
            tabId: activeInfo.tabId
        });
        if (!enabled) {
            await chrome.action.setBadgeBackgroundColor({ color: '#6b7280', tabId: activeInfo.tabId });
        }
    } catch (error) {
        // Non-critical — ignore
    }
});

// ============================================================================
// Context Menu Handler
// ============================================================================

chrome.contextMenus.onClicked.addListener((info, tab) => {
    if (info.menuItemId === 'piiShield-analyze') {
        chrome.tabs.sendMessage(tab.id, {
            type: 'analyzeSelection',
            text: info.selectionText
        }).catch(e => console.warn('[PII Shield BG] Could not send to content script:', e));
    } else if (info.menuItemId === 'piiShield-settings') {
        chrome.runtime.openOptionsPage();
    }
});

// ============================================================================
// Boot Log
// ============================================================================

console.log('[PII Shield BG] Background service worker v2.0.0 loaded ✅');
