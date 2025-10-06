#!/usr/bin/env python3
"""
iPhone 17 Pro 1TB Blue Availability Checker - FINAL VERSION
===========================================================
Correctly identifies available stores near Paris
"""

import requests
import time
import json
import sys
import os
from datetime import datetime

# Configuration
PART_NUMBER = "MG8G4F/A"  # iPhone 17 Pro 256 GB Argent
CHECK_INTERVAL = 120  # 2 minutes
ALERT_BEEPS = 200

# Paris postal codes
# PARIS_CODES = ["75001", "75008", "75015", "92130", "92200", "94300"]
PARIS_CODES = ["92200"]

# Stores to ignore (case-insensitive partial match)
IGNORED_STORES = [
    # "Apple Opéra",
    # "Apple Carrousel du Louvre",
]

def log(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

def play_alert():
    log(f"🚨 STOCK FOUND! Playing {ALERT_BEEPS} alerts...")
    for i in range(ALERT_BEEPS):
        print(f"🔔 {i+1}/{ALERT_BEEPS}")
        if sys.platform != "win32":
            os.system('printf "\\a"')
        time.sleep(0.3)

def check_availability():
    """Check all Paris locations and return available stores"""
    available_stores = []

    for postal_code in PARIS_CODES:
        log(f"📍 Checking {postal_code}...")

        url = f"https://www.apple.com/fr/shop/retail/pickup-message?parts.0={PART_NUMBER}&location={postal_code}"

        try:
            resp = requests.get(url, headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            }, timeout=10)

            if resp.status_code == 200:
                data = resp.json()
                stores = data.get("body", {}).get("stores", [])

                for store in stores:
                    store_name = store.get("storeName", "Unknown")
                    city = store.get("city", "")
                    phone = store.get("phoneNumber", "")

                    # Skip ignored stores
                    if any(ignored.lower() in store_name.lower() for ignored in IGNORED_STORES):
                        log(f"  ⏭️  {store_name} ({city}): Ignored")
                        continue

                    part_info = store.get("partsAvailability", {}).get(PART_NUMBER, {})

                    pickup_quote = part_info.get("pickupSearchQuote", "")
                    pickup_display = part_info.get("pickupDisplay", "")
                    store_selection_enabled = part_info.get("messageTypes", {}).get("regular", {}).get("storeSelectionEnabled", False)
                    is_buyable = part_info.get("buyability", {}).get("isBuyable", False)

                    # CORRECT logic: Available if pickup is enabled and buyable
                    is_available = (
                        pickup_display == "available" and
                        store_selection_enabled and
                        is_buyable and
                        "disponible" in pickup_quote.lower()
                    )

                    log(f"  🏪 {store_name} ({city}): {pickup_quote}")

                    if is_available:
                        # Avoid duplicates
                        if not any(s['name'] == store_name for s in available_stores):
                            available_stores.append({
                                'name': store_name,
                                'city': city,
                                'phone': phone,
                                'status': pickup_quote
                            })

        except Exception as e:
            log(f"  ❌ Error: {e}")

        time.sleep(1)  # Rate limiting

    return available_stores

def main():
    log("🚀 iPhone 17 Pro 256Go Argent Checker - Paris Area")
    log(f"📱 Part: {PART_NUMBER}")

    while True:
        log("\n🔍 Checking availability...")

        available_stores = check_availability()

        if available_stores:
            log(f"\n✅ FOUND {len(available_stores)} STORE(S) WITH STOCK!")
            for store in available_stores:
                log(f"  🎉 {store['name']} ({store['city']})")
                log(f"     📞 {store['phone']}")
                log(f"     📦 {store['status']}")

            play_alert()
            log("🎯 Stock found - monitoring complete!")
            break

        else:
            log("❌ No stock found")
            log(f"⏳ Waiting {CHECK_INTERVAL}s for next check...")
            time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("\n👋 Stopped by user")
    except Exception as e:
        log(f"💥 Error: {e}")