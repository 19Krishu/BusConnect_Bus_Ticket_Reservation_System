import asyncio
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.on('console', lambda msg: print('CONSOLE', msg.type, msg.text))
    page.on('pageerror', lambda err: print('PAGE_ERROR', err))
    
    print("Navigating to search results...")
    page.goto('http://127.0.0.1:8000/search-buses/?from=Ahmedabad&to=Amreli&journey_date=2026-04-09&return_date=')
    page.wait_for_timeout(2000)
    
    print("Clicking select bus...")
    buttons = page.locator('.btn-select-bus')
    if buttons.count() > 0:
        buttons.nth(0).click()
        page.wait_for_timeout(1000)
        
        print("Selecting seat...")
        seats = page.locator('.seat.available')
        if seats.count() > 0:
            seats.nth(0).click()
            page.wait_for_timeout(500)
            
            page.fill('input[name="passenger_name"]', 'Test Name')
            page.fill('input[name="passenger_age"]', '30')
            
            confirm = page.locator('.btn-confirm-booking:not([disabled])')
            if confirm.count() > 0:
                print("Confirming...")
                confirm.nth(0).click()
                page.wait_for_timeout(2000)
                
                print("Current URL:", page.url)
                
                print("Clicking method-upi...")
                method_upi = page.locator('#method-upi')
                method_upi.click()
                page.wait_for_timeout(1000)
                
                pay_btn = page.locator('#payBtn')
                print("Pay btn disabled?", pay_btn.is_disabled())
            else:
                print("No confirm button")
    browser.close()
