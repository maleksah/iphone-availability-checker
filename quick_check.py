#!/usr/bin/env python3
"""
Quick check for iPhone 17 Pro 1TB Blue availability
"""

import requests
import json

def check_availability():
    part_number = "MG8R4F/A"  # iPhone 17 Pro 1TB Blue
    postal_codes = ["75001", "75008", "75015", "92130"]  # Central Paris areas

    print(f"🔍 Checking iPhone 17 Pro 1TB Blue availability...")
    print(f"📱 Part number: {part_number}")
    print()

    available_stores = []

    for zip_code in postal_codes:
        print(f"📍 Checking {zip_code}...")

        url = f"https://www.apple.com/fr/shop/retail/pickup-message?parts.0={part_number}&location={zip_code}"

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
                    part_info = store.get("partsAvailability", {}).get(part_number, {})

                    pickup_quote = part_info.get("pickupSearchQuote", "")
                    product_title = part_info.get("messageTypes", {}).get("regular", {}).get("storePickupProductTitle", "")

                    print(f"  🏪 {store_name} ({city})")
                    print(f"      📱 {product_title}")
                    print(f"      📦 {pickup_quote}")

                    if "disponible" in pickup_quote.lower():
                        available_stores.append({
                            "name": store_name,
                            "city": city,
                            "status": pickup_quote
                        })
                    print()

        except Exception as e:
            print(f"  ❌ Error: {e}")

    print("=" * 50)
    if available_stores:
        print(f"✅ FOUND {len(available_stores)} STORES WITH STOCK:")
        for store in available_stores:
            print(f"  🎉 {store['name']} ({store['city']}) - {store['status']}")
    else:
        print("❌ No stores with available stock found")

if __name__ == "__main__":
    check_availability()