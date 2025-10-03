#!/usr/bin/env python3
"""
Apple Stock Monitor
Monitors Apple store availability for specific products and notifies when items become available.
"""

import requests
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import browser_cookie3
import webbrowser
import subprocess
import platform

# Configure logging
def setup_logging(debug=False):
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('apple_stock_monitor.log'),
            logging.StreamHandler()
        ]
    )
logger = logging.getLogger(__name__)

class AppleStockMonitor:
    def __init__(self, part_numbers: List[str], location: str = "Dubai", country: str = "ae", open_browser: bool = True):
        self.part_numbers = part_numbers if isinstance(part_numbers, list) else [part_numbers]
        self.location = location
        self.country = country
        self.open_browser = open_browser
        self.base_url = f"https://www.apple.com/{country}/shop/fulfillment-messages"
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br, zstd',
            'Accept-Language': 'en-US,en;q=0.9',
            'Priority': 'u=0, i',
            'Sec-Ch-Ua': '"Chromium";v="140", "Not=A?Brand";v="24", "Google Chrome";v="140"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"macOS"',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Upgrade-Insecure-Requests': '1',
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36'
        })
        
        # Initialize cookies by visiting Apple's website
        self.refresh_cookies()
        
        # Email configuration (optional)
        self.email_config = {
            'enabled': False,
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'username': '',
            'password': '',
            'to_email': ''
        }
        
        # Load email config from environment variables if available
        self._load_email_config()
    
    def _load_email_config(self):
        """Load email configuration from environment variables"""
        if os.getenv('EMAIL_USERNAME'):
            self.email_config.update({
                'enabled': True,
                'smtp_server': os.getenv('EMAIL_SMTP_SERVER', 'smtp.gmail.com'),
                'smtp_port': int(os.getenv('EMAIL_SMTP_PORT', '587')),
                'username': os.getenv('EMAIL_USERNAME'),
                'password': os.getenv('EMAIL_PASSWORD'),
                'to_email': os.getenv('EMAIL_TO')
            })
    
    def setup_gmail(self, gmail_address: str, app_password: str, to_email: str):
        """Setup Gmail SMTP configuration"""
        self.email_config.update({
            'enabled': True,
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'username': gmail_address,
            'password': app_password,
            'to_email': to_email
        })
        logger.info(f"Gmail configuration set up for {gmail_address}")
    
    def open_apple_page_in_chrome(self):
        """Open Apple's iPhone page in Chrome to refresh cookies"""
        try:
            logger.info("Opening Apple iPhone page in Chrome to refresh cookies...")
            
            # URL to open in Chrome
            apple_url = f"https://www.apple.com/{self.country}/shop/buy-iphone/iphone-17-pro/6.9-inch-display-256gb-cosmic-orange"
            
            # Try to open in Chrome specifically
            webbrowser.get('chrome')
            webbrowser.open(apple_url,new=0, autoraise=True)
            
            logger.info("✅ Apple page opened in Chrome")
            return True
            
        except Exception as e:
            logger.warning(f"Failed to open Apple page in Chrome: {e}")
            return False

    def refresh_cookies(self):
        """Refresh cookies by opening Apple page in Chrome and then extracting them"""
        try:
            logger.info("Refreshing cookies by opening Apple page in Chrome...")
            
            # First, open the Apple page in Chrome to refresh cookies (if enabled)
            if self.open_browser:
                if not self.open_apple_page_in_chrome():
                    logger.warning("Failed to open Apple page in Chrome, proceeding with existing cookies")
                
                # Wait a moment for the page to load and cookies to be set
                logger.info("Waiting for Chrome to load page and set cookies...")
                time.sleep(5)
            else:
                logger.info("Browser opening disabled, using existing Chrome cookies")
            
            # Clear existing cookies first
            self.session.cookies.clear()
            
            # Extract cookies from Chrome for Apple domain
            apple_domain = f"apple.com"
            cj = browser_cookie3.chrome(domain_name=apple_domain)
            
            # Add cookies to the session
            for cookie in cj:
                self.session.cookies.set_cookie(cookie)
            
            # Update the session headers with the new cookies
            cookie_string = '; '.join([f"{name}={value}" for name, value in self.session.cookies.items()])
            if cookie_string:
                self.session.headers.update({'Cookie': cookie_string})
                logger.info(f"✅ Cookies refreshed from Chrome. Cookie count: {len(self.session.cookies)}")
                logger.debug(f"Cookie string: {cookie_string[:200]}...")  # Log first 200 chars
            else:
                logger.warning("No cookies were found in Chrome for Apple domain")
            
            return True
            
        except Exception as e:
            logger.warning(f"Failed to refresh cookies from Chrome: {e}")
            # Fallback to visiting Apple website if Chrome cookies fail
            return self._fallback_cookie_refresh()
    
    def _fallback_cookie_refresh(self):
        """Fallback method to refresh cookies by visiting Apple's website"""
        try:
            logger.info("Falling back to website visit for cookie refresh...")
            
            # Clear existing cookies first
            self.session.cookies.clear()
            
            # Visit a specific product page to get more relevant cookies
            product_url = f"https://www.apple.com/{self.country}/shop/buy-iphone/iphone-17-pro"
            response = self.session.get(product_url, timeout=30)
            response.raise_for_status()
            
            # Update the session headers with the new cookies
            cookie_string = '; '.join([f"{name}={value}" for name, value in self.session.cookies.items()])
            if cookie_string:
                self.session.headers.update({'Cookie': cookie_string})
                logger.info(f"✅ Fallback cookies refreshed. Cookie count: {len(self.session.cookies)}")
            else:
                logger.warning("No cookies were received from Apple website")
            
            return True
            
        except Exception as e:
            logger.warning(f"Failed to refresh cookies via fallback: {e}")
            return False

    def check_availability(self, max_retries: int = 3) -> Dict:
        """Check product availability at Apple stores"""
        params = {
            'fae': 'true',
            'pl': 'true',
            'mts.0': 'regular',
            'location': self.location
        }
        
        # Add all part numbers to the request
        for i, part_number in enumerate(self.part_numbers):
            params[f'parts.{i}'] = part_number
        
        for attempt in range(max_retries):
            try:
                logger.debug(f"Attempt {attempt + 1}/{max_retries} - Fetching data from: {self.base_url}")
                logger.debug(f"Request params: {params}")
                
                response = self.session.get(self.base_url, params=params, timeout=30)
                
                # Log response details for debugging
                logger.debug(f"Response status: {response.status_code}")
                logger.debug(f"Response headers: {dict(response.headers)}")
                
                if response.status_code == 503:
                    logger.warning(f"503 Service Unavailable (attempt {attempt + 1}/{max_retries})")
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 5  # Exponential backoff: 5, 10, 15 seconds
                        logger.info(f"Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                    else:
                        logger.error("All retry attempts failed with 503 error")
                        return None
                
                elif response.status_code == 541:
                    logger.warning(f"541 Server Error - Cookies may be expired (attempt {attempt + 1}/{max_retries})")
                    if attempt < max_retries - 1:
                        logger.info("Refreshing cookies and retrying...")
                        if self.refresh_cookies():
                            time.sleep(2)  # Brief pause after cookie refresh
                            continue
                        else:
                            logger.warning("Cookie refresh failed, retrying with existing cookies...")
                            time.sleep(5)
                            continue
                    else:
                        logger.error("All retry attempts failed with 541 error")
                        return None
                
                response.raise_for_status()
                return response.json()
                
            except requests.exceptions.Timeout as e:
                logger.warning(f"Timeout error (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    logger.error("All retry attempts failed due to timeout")
                    return None
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                else:
                    logger.error("All retry attempts failed")
                    return None
                    
        return None
    
    def parse_availability(self, data: Dict) -> List[Dict]:
        """Parse availability data and extract store information"""
        if not data or 'body' not in data:
            return []
        
        stores = data['body']['content']['pickupMessage']['stores']
        available_stores = []
        
        for store in stores:
            store_name = store.get('storeName', 'Unknown Store')
            store_city = store.get('city', 'Unknown City')
            store_distance = store.get('storeDistanceWithUnit', 'Unknown Distance')
            
            # Check pickup availability for all part numbers
            parts_availability = store.get('partsAvailability', {})
            available_products = []
            
            for part_number in self.part_numbers:
                part_data = parts_availability.get(part_number, {})
                pickup_available = part_data.get('buyability', {}).get('isBuyable', False)
                pickup_display = part_data.get('pickupDisplay', 'unknown')
                pickup_quote = part_data.get('messageTypes', {}).get('regular', {}).get('storePickupQuote', 'No quote available')
                product_title = part_data.get('messageTypes', {}).get('regular', {}).get('storePickupProductTitle', part_number)
                
                if pickup_available:
                    available_products.append({
                        'part_number': part_number,
                        'product_title': product_title,
                        'pickup_display': pickup_display,
                        'pickup_quote': pickup_quote
                    })
            
            # Only include store if it has any available products
            if available_products:
                store_info = {
                    'name': store_name,
                    'city': store_city,
                    'distance': store_distance,
                    'phone': store.get('phoneNumber', 'N/A'),
                    'address': store.get('address', {}).get('address', 'N/A'),
                    'available_products': available_products
                }
                available_stores.append(store_info)
        
        return available_stores
    
    def send_notification(self, message: str, subject: str = "Apple Stock Alert"):
        """Send notification via console and optionally email"""
        # Console notification
        print(f"\n{'='*60}")
        print(f"🚨 {subject.upper()} 🚨")
        print(f"{'='*60}")
        print(message)
        print(f"{'='*60}\n")
        
        # Email notification
        if self.email_config['enabled']:
            self._send_email(subject, message)
    
    def _send_email(self, subject: str, message: str):
        """Send email notification"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_config['username']
            msg['To'] = self.email_config['to_email']
            msg['Subject'] = subject
            
            msg.attach(MIMEText(message, 'plain'))
            
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['username'], self.email_config['password'])
            text = msg.as_string()
            server.sendmail(self.email_config['username'], self.email_config['to_email'], text)
            server.quit()
            
            logger.info("Email notification sent successfully")
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")
    
    def format_availability_message(self, stores: List[Dict]) -> str:
        """Format availability information into a readable message"""
        message = f"Products: {', '.join(self.part_numbers)}\n"
        message += f"Location: {self.location}\n"
        message += f"Checked at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        if stores:
            message += "🏪 PICKUP AVAILABLE:\n"
            for store in stores:
                message += f"  • {store['name']} ({store['city']}) - {store['distance']}\n"
                message += f"    Phone: {store['phone']}\n"
                message += f"    Address: {store['address']}\n"
                message += f"    Available Products:\n"
                for product in store['available_products']:
                    message += f"      - {product['product_title']} ({product['part_number']})\n"
                    message += f"        Status: {product['pickup_quote']}\n"
                message += "\n"
        else:
            message += "❌ No pickup availability found for any products at any stores\n"
        
        return message
    
    def monitor(self, check_interval: int = 300, max_checks: Optional[int] = None, cookie_refresh_interval: int = 1800):
        """Start monitoring for availability"""
        logger.info(f"Starting Apple stock monitor for {', '.join(self.part_numbers)}")
        logger.info(f"Check interval: {check_interval} seconds")
        logger.info(f"Cookie refresh interval: {cookie_refresh_interval} seconds")
        logger.info(f"Location: {self.location}")
        
        check_count = 0
        last_cookie_refresh = time.time()
        
        try:
            while True:
                check_count += 1
                logger.info(f"Check #{check_count} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                # Proactively refresh cookies if it's been a while
                current_time = time.time()
                if current_time - last_cookie_refresh > cookie_refresh_interval:
                    logger.info("Proactively refreshing cookies...")
                    if self.refresh_cookies():
                        last_cookie_refresh = current_time
                    else:
                        logger.warning("Proactive cookie refresh failed, continuing with existing cookies")
                
                # Check availability
                data = self.check_availability()
                if not data:
                    logger.warning("Failed to fetch data, retrying in next interval")
                    time.sleep(check_interval)
                    continue
                
                stores = self.parse_availability(data)
                
                # Send notification if any stores have availability
                if stores:
                    message = self.format_availability_message(stores)
                    self.send_notification(message, f"Apple Stock Available - {', '.join(self.part_numbers)}")
                    logger.info(f"Found availability at {len(stores)} stores")
                else:
                    logger.info("No stores currently have pickup availability")
                
                # Check if we've reached max checks
                if max_checks and check_count >= max_checks:
                    logger.info(f"Reached maximum checks ({max_checks}), stopping monitor")
                    break
                
                # Wait for next check
                logger.info(f"Waiting {check_interval} seconds until next check...")
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Unexpected error in monitoring: {e}")
            raise

def main():
    """Main function to run the stock monitor"""
    # Configuration - You can modify this list to check multiple products
    PART_NUMBERS = [
        "MFY94AH/A",  # iPhone 17 Pro Max 256GB Cosmic Orange
        "MFY84AH/A"  # iPhone 17 Pro Max 256GB Silver
    ]
    LOCATION = "" # Example: "Dubai"
    COUNTRY = "" # Example: "ae"
    CHECK_INTERVAL = 300  # 5 minutes
    MAX_CHECKS = None  # None for infinite monitoring
    COOKIE_REFRESH_INTERVAL = 1800  # 30 minutes - refresh cookies every 30 minutes
    DEBUG_MODE = False  # Set to True for detailed logging
    
    # Gmail Configuration (Optional)
    # Set these to enable email notifications
    GMAIL_ADDRESS = ""  # Your Gmail address (e.g., "yourname@gmail.com")
    GMAIL_APP_PASSWORD = ""  # Your Gmail App Password (not your regular password)
    NOTIFICATION_EMAIL = ""  # Email address to receive notifications
    
    # Setup logging
    setup_logging(DEBUG_MODE)
    
    # Create monitor instance
    OPEN_BROWSER = True  # Set to False to disable automatic browser opening
    monitor = AppleStockMonitor(PART_NUMBERS, LOCATION, COUNTRY, OPEN_BROWSER)
    
    # Setup Gmail if credentials are provided
    if GMAIL_ADDRESS and GMAIL_APP_PASSWORD and NOTIFICATION_EMAIL:
        monitor.setup_gmail(GMAIL_ADDRESS, GMAIL_APP_PASSWORD, NOTIFICATION_EMAIL)
        print("✅ Gmail notifications enabled")
    else:
        print("ℹ️  Gmail notifications disabled (set GMAIL_ADDRESS, GMAIL_APP_PASSWORD, and NOTIFICATION_EMAIL to enable)")
    
    # Print configuration
    print("Apple Stock Monitor Configuration:")
    print(f"  Products: {', '.join(PART_NUMBERS)}")
    print(f"  Location: {LOCATION}")
    print(f"  Country: {COUNTRY}")
    print(f"  Check Interval: {CHECK_INTERVAL} seconds")
    print(f"  Cookie Refresh Interval: {COOKIE_REFRESH_INTERVAL} seconds")
    print(f"  Browser Opening: {'Enabled' if OPEN_BROWSER else 'Disabled'}")
    print(f"  Max Checks: {'Infinite' if MAX_CHECKS is None else MAX_CHECKS}")
    print(f"  Email Notifications: {'Enabled' if monitor.email_config['enabled'] else 'Disabled'}")
    print("\nPress Ctrl+C to stop monitoring\n")
    
    # Test the API call first
    print("Testing API connection...")
    test_data = monitor.check_availability()
    if test_data:
        print("✅ API connection successful!")
        stores = monitor.parse_availability(test_data)
        print(f"Found {len(stores)} stores with availability")
    else:
        print("❌ API connection failed. Check the logs for details.")
        print("You may want to enable DEBUG_MODE = True for more details.")
        return
    
    # Start monitoring
    monitor.monitor(CHECK_INTERVAL, MAX_CHECKS, COOKIE_REFRESH_INTERVAL)

if __name__ == "__main__":
    main()
