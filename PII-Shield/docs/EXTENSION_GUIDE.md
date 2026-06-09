# PII Shield - Extension Installation Guide

## Loading the Chrome Extension in Developer Mode

### Prerequisites
- Google Chrome browser (version 88+)
- Downloaded PII Shield extension folder
- Backend server running (http://localhost:8000)

---

## Step-by-Step Installation

### Step 1: Open Chrome Extensions Page

**Method A**: Using Menu
1. Click the three-dot menu (⋮) in the top-right corner of Chrome
2. Select **Settings**
3. Click **Extensions** in the left sidebar
4. Select **Manage extensions**

**Method B**: Using URL
1. Type `chrome://extensions/` in the address bar
2. Press Enter

---

### Step 2: Enable Developer Mode

1. Look for the **Developer mode** toggle in the top-right corner
2. Click to enable it (toggle should turn blue/on)

*Screenshot placeholder: Show Developer mode toggle*

---

### Step 3: Load Unpacked Extension

1. Click the **Load unpacked** button that appears after enabling Developer mode
2. Navigate to the **extension** folder in your PII Shield project
   - Path: `PII-Shield/extension/`
3. Click **Select Folder**

---

### Step 4: Verify Installation

After loading, you should see:
- **PII Shield** extension listed in your extensions
- A **blue puzzle piece icon** in your Chrome toolbar
- Status showing **enabled**

*Screenshot placeholder: Show PII Shield in extensions list*

---

## Accessing Extension Features

### Popup Interface

1. Click the **PII Shield icon** in your toolbar
2. The extension popup will open showing:
   - **Status**: Backend connection status
   - **Settings**: Toggle on/off various features
   - **Statistics**: Track detected and redacted PII
   - **Action buttons**: Reset stats, export data

---

## Configuration

### Backend URL

1. Open the extension popup
2. In the **Settings** section, find **Backend URL**
3. Update if your backend is running on a different address:
   - Default: `http://localhost:8000`
   - Alternative: `http://127.0.0.1:8000`
   - Remote: `https://your-domain.com:8000`

### Extension Settings

**Enable PII Shield**
- Toggle to turn detection on/off globally

**Auto Redact Before Submit**
- When enabled, attempts to redact PII before form submission
- Shows warning if PII is detected

**Show Notifications**
- Display browser notifications when PII is detected
- Notifications appear in browser notification center

---

## Troubleshooting

### Issue 1: "Extension is corrupted" or "Could not load"

**Solution**:
1. Verify all required files exist in extension folder:
   - `manifest.json`
   - `popup.html`, `popup.js`
   - `content.js`
   - `background.js`
   - `styles.css`

2. Check manifest.json for syntax errors:
   ```bash
   # On Windows, you can use VS Code to validate JSON
   # File → Open File → manifest.json
   ```

3. Reload the extension:
   - Click reload icon (↻) on extension card

---

### Issue 2: "Cannot connect to backend"

**Solution**:
1. Verify backend is running:
   ```bash
   curl http://localhost:8000/health
   ```

2. Check backend URL in extension settings
3. Ensure correct port (default: 8000)
4. Check firewall settings allow port 8000

---

### Issue 3: Extension doesn't appear in toolbar

**Solution**:
1. Verify Developer mode is enabled
2. Check extensions list for PII Shield
3. Click the **pin icon** next to extension name to show it in toolbar
4. Reload extension

---

### Issue 4: Notifications not appearing

**Solution**:
1. Check **Show Notifications** is enabled in popup
2. Check Chrome notification settings:
   - Chrome menu → Settings → Privacy and security → Notifications
   - Add `chrome-extension://` to allowed sites

---

### Issue 5: "Blocked by CORS policy"

**Solution**:
1. This occurs when backend doesn't have proper CORS headers
2. Verify backend is running with CORS enabled
3. Check backend logs for CORS errors
4. Ensure backend URL is correct

---

## Uninstalling Extension

1. Open `chrome://extensions/`
2. Find **PII Shield** in the list
3. Click the **Remove** button (trash icon)
4. Confirm removal

---

## Advanced Configuration

### Running on Different Machine

If backend is on a different machine (e.g., 192.168.1.100):

1. Update backend configuration:
   ```python
   # In backend/main.py
   uvicorn.run(
       app,
       host="0.0.0.0",  # Listen on all interfaces
       port=8000
   )
   ```

2. Update extension Backend URL:
   ```
   http://192.168.1.100:8000
   ```

3. Ensure firewall allows port 8000

---

### Using HTTPS

For production deployment with HTTPS:

1. Obtain SSL certificate (e.g., from Let's Encrypt)
2. Update backend:
   ```python
   uvicorn.run(
       app,
       ssl_keyfile="key.pem",
       ssl_certfile="cert.pem",
       host="0.0.0.0",
       port=8000
   )
   ```

3. Update extension Backend URL:
   ```
   https://your-domain.com:8000
   ```

---

## Testing the Extension

### Test Case 1: Basic Detection

1. Visit any website with a form (e.g., contact form)
2. Type in an email address: `john@example.com`
3. You should see:
   - Input field highlighted in red
   - Browser notification
   - Statistics updated in popup

### Test Case 2: Multiple PII Types

1. Type a longer text with multiple PII types
2. Example:
   ```
   Name: John Smith
   Email: john@example.com
   Phone: +91 9876543210
   ```

3. Verify all PII is detected and highlighted

### Test Case 3: Form Submission

1. Try to submit a form with PII
2. If **Auto Redact** is enabled, extension will log the event
3. Check extension popup for updated statistics

---

## Data Privacy

### Important Notes

- **No data is stored** on extension servers
- **All analysis** is sent to your backend (can be local)
- **No tracking** or analytics
- **Full user control** over all settings
- Can disable at any time with a single toggle

### Export Your Data

1. Open extension popup
2. Click **Export Data** button
3. JSON file will be downloaded with:
   - Statistics
   - Settings
   - Timestamp

---

## Keyboard Shortcuts

You can add custom keyboard shortcuts:

1. Open `chrome://extensions/shortcuts`
2. Find PII Shield
3. Set shortcuts for quick access

Example shortcut:
- **Ctrl+Shift+P**: Open PII Shield popup

---

## Support & Issues

If you encounter issues:

1. Check [Troubleshooting](#troubleshooting) section above
2. Review browser console logs:
   - Right-click → Inspect → Console tab
3. Check backend logs for errors
4. Create an issue on GitHub with:
   - Error message
   - Steps to reproduce
   - Chrome version
   - Backend logs (if applicable)

---

## Next Steps

1. **Configure settings** in extension popup
2. **Test on sample websites** to verify detection
3. **Review statistics** to monitor usage
4. **Export data** periodically for backup

---

## Additional Resources

- [Main README](../README.md) - Project overview
- [API Documentation](API_DOCUMENTATION.md) - API reference
- [Examples](EXAMPLES.md) - Usage examples

---

**Last Updated**: June 2, 2026
**Version**: 1.0.0
