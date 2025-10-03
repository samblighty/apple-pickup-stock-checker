# Apple Stock Monitor

A Python script that monitors Apple store availability for specific products and notifies you when items become available for pickup. Uses Chrome browser integration to ensure reliable authentication.

## Features

- 🔍 Monitors Apple store availability in real-time
- 📱 Checks pickup availability only (no delivery monitoring)
- 🌐 Chrome browser integration for fresh cookies
- 🔔 Console notifications with detailed information
- 📧 Gmail email notifications
- 📊 Comprehensive logging with debug mode
- ⚙️ Configurable check intervals and cookie refresh
- 🛡️ Robust error handling and retry logic
- 🔄 Automatic cookie refresh to prevent authentication errors

## Installation

1. Install Python 3.7 or higher
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Chrome Browser Integration

The script uses `browser_cookie3` and `webbrowser` to automatically open Apple's website in Chrome and extract fresh cookies. This ensures you get the most up-to-date authentication cookies.

**How it works:**
1. Opens Apple's iPhone page in Chrome automatically
2. Waits for the page to load and set fresh cookies
3. Extracts cookies from Chrome's cookie database
4. Uses these cookies for API requests

**Requirements:**
- Chrome browser must be installed and set as default
- Chrome should be closed when running the script (to avoid file locking issues)
- The script will automatically open Chrome when refreshing cookies

## Usage

### Basic Usage

Run the script with default settings:
```bash
python stock.py
```

### Configuration

You can modify the configuration in the `main()` function:

```python
# Product Configuration
PART_NUMBERS = [
    "MFY94AH/A",  # iPhone 17 Pro Max 256GB Cosmic Orange
    "MFY84AH/A"   # iPhone 17 Pro Max 256GB Silver
    # Add more part numbers as needed
]

# Location Configuration
LOCATION = "Dubai"         # Location to search (e.g., "Dubai", "New York")
COUNTRY = "ae"             # Country code (e.g., "ae", "us", "uk")

# Monitoring Configuration
CHECK_INTERVAL = 300       # Check every 5 minutes
COOKIE_REFRESH_INTERVAL = 1800  # Refresh cookies every 30 minutes
MAX_CHECKS = None          # None for infinite monitoring
DEBUG_MODE = False         # Set to True for detailed logging
OPEN_BROWSER = True        # Set to False to disable automatic browser opening
```

### Email Notifications (Gmail)

1. **Get Gmail App Password:**
   - Go to [Google Account Security](https://myaccount.google.com/security)
   - Enable 2-Factor Authentication if not already enabled
   - Go to "App passwords" section
   - Generate a new app password for "Mail"
   - Copy the 16-character password

2. **Configure the script:**
   - Open `stock.py`
   - Find the Gmail Configuration section
   - Update these variables:
   ```python
   GMAIL_ADDRESS = "yourname@gmail.com"
   GMAIL_APP_PASSWORD = "your-16-char-app-password"
   NOTIFICATION_EMAIL = "recipient@example.com"
   ```

3. **Run the script:**
   ```bash
   python stock.py
   ```

#### Alternative: Environment Variables
Set these environment variables:
```bash
export EMAIL_USERNAME="your-email@gmail.com"
export EMAIL_PASSWORD="your-app-password"
export EMAIL_TO="recipient@example.com"
```

## How It Works

1. **Initialization**: Opens Apple's iPhone page in Chrome to get fresh cookies
2. **Cookie Management**: Extracts cookies from Chrome and uses them for API requests
3. **Monitoring Loop**: Checks Apple's fulfillment API every 5 minutes (configurable)
4. **Availability Check**: Parses JSON response to find stores with pickup availability
5. **Notification**: Sends alerts when any products become available for pickup
6. **Cookie Refresh**: Automatically refreshes cookies every 30 minutes to prevent authentication errors
7. **Logging**: Records all activity to console and log file

## Output

The script provides:
- Real-time console output with timestamps
- Detailed availability information when items become available
- Store information including name, location, distance, and contact details
- Log file (`apple_stock_monitor.log`) for historical tracking
- Chrome browser integration status

## Example Output

```
Apple Stock Monitor Configuration:
  Products: MFY94AH/A, MFY84AH/A
  Location: Dubai
  Country: ae
  Check Interval: 300 seconds
  Cookie Refresh Interval: 1800 seconds
  Browser Opening: Enabled
  Max Checks: Infinite
  Email Notifications: Enabled

Testing API connection...
✅ API connection successful!
Found 0 stores with availability

🚨 APPLE STOCK AVAILABLE - MFY94AH/A, MFY84AH/A 🚨
============================================================
Products: MFY94AH/A, MFY84AH/A
Location: Dubai
Checked at: 2025-01-28 10:30:15

🏪 PICKUP AVAILABLE:
  • Dubai Mall (Dubai) - 2.1 km
    Phone: 800-04449012
    Address: Apple Dubai Mall
    Available Products:
      - iPhone 17 Pro Max 256GB Cosmic Orange (MFY94AH/A)
        Status: Available for pickup at Apple Dubai Mall
============================================================
```

## Stopping the Monitor

Press `Ctrl+C` to stop the monitoring process.

## Troubleshooting

### Common Issues

**541 Server Error:**
- This usually means cookies have expired
- The script will automatically refresh cookies and retry
- If persistent, try closing Chrome and running the script again

**503 Service Unavailable:**
- Apple's servers are temporarily overloaded
- The script will retry with exponential backoff
- Check your internet connection

**No cookies found in Chrome:**
- Make sure Chrome is closed when running the script
- Visit Apple's website in Chrome at least once before running
- Check that Chrome is set as your default browser

**Browser won't open:**
- Set `OPEN_BROWSER = False` to disable automatic browser opening
- The script will use existing Chrome cookies instead

### Debug Mode

Enable debug mode for detailed logging:
```python
DEBUG_MODE = True  # Set to True in main() function
```

This will show:
- Detailed request/response information
- Cookie refresh process
- API call parameters
- Error details

### Log Files

Check `apple_stock_monitor.log` for detailed error information and debugging.

## License

This script is provided as-is for educational and personal use.
