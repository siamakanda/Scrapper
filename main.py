from playwright.sync_api import sync_playwright
import time
import os
from dotenv import load_dotenv # <-- FIX 1: Correctly import load_dotenv from dotenv

# Load environment variables from the .env file
load_dotenv()

# Retrieve a variable using os.getenv() and provide the key
Email = os.getenv("EMAIL") # <-- FIX 2: os.getenv() requires a key
Password = os.getenv("PASSWORD") 

print(f"Loaded Email: {Email}")
print(f"Loaded Password: {'*' * len(Password) if Password else 'Not Found'}")

# --- Rest of your Playwright script continues here ---

portal_url = "https://instacall.peeredge.com/"
report_url = "https://instacall.peeredge.com/reportings/relationship/termination"
# NOTE: Using hardcoded credentials is not recommended for production.

# 1. Start Playwright synchronously
p = sync_playwright().start()

try:
    # 2. Launch a browser (Chromium) - Keep headless=False!
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    # 3. Navigate to a specific URL
    page.goto(portal_url, wait_until="networkidle") 
    print(f"Navigating to {page.title()}...")
    print(f"Current page title: {page.title()}")

    # 4. Login Action ---
    print("Attempting login...")
    
    # Fill username and password fields
    page.locator("#basic_email").fill(Email)
    page.locator("#basic_password").fill(Password)
    
    # Click the Sign In button (Auto-Wait handles visibility)
    page.get_by_role("button", name="Sign In").click()
    
    # Wait for the post-login page to finish loading
    page.wait_for_load_state("domcontentloaded")
    print("Network settled after Sign In click.")
    
    
    # --- 5. Verification (Optional but Recommended) ---
    try:
        # Wait for the dashboard to be visible (up to 10 seconds)
        dashboard_locator = page.get_by_text("Dashboard", exact=True).first
        dashboard_locator.wait_for(state="visible")
        print("✅ Login successful! Dashboard header found.")
    except Exception:
        print("❌ Login failed or took too long. Dashboard header not found.")    
    
    # NOTE: Hardcoded sleeps are highly discouraged. Rely on explicit waits.
    time.sleep(2) 
    
    # Navigate directly to the reports URL
    page.goto(report_url, wait_until="domcontentloaded")
    
    # --- FIX 1: Click Reports (Addressing Timeout Error and NoneType Error) ---
    reports_locator = page.get_by_text("Reports", exact=True)
    # Increased timeout to 45 seconds to ensure the element appears after navigation
    reports_locator.wait_for(state="visible", timeout=45000)
    reports_locator.click() 

    # --- FIX 2: Click Termination Media (Addressing NoneType Error) ---
    term_media_locator = page.get_by_text("Termination Media", exact=True)
    term_media_locator.wait_for(state="visible")
    term_media_locator.click()
    
    # --- FIX 3: Click Vendor (Addressing NoneType Error) ---
    vendor_locator = page.get_by_text("Vendor", exact=True)
    vendor_locator.wait_for(state="visible")
    vendor_locator.click()
    
    # --- FIX 4: Click Relationship (Addressing Strict Mode Violation) ---
    # Use .first to select the main navigation element and skip the table header.
    page.get_by_text("Relationship", exact=True).first.click()
    
    # This locator is highly dependent on how the element is semantically used
    # It attempts to target an element that acts like a button but only contains a graphic.
    page.get_by_role("button", has=page.locator("svg")).click()

    
    # 6. Pause for inspection
    print("\nBrowser is open. Press Enter in this terminal to close the browser and exit.")
    input()

finally:
    # 7. Clean up
    if 'browser' in locals():
        print("Closing browser...")
        browser.close()
    p.stop()