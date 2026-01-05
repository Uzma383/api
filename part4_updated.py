"""
Part 4: Robust Error Handling
=============================
Difficulty: Intermediate+

Learn:
- Try/except blocks for API requests
- Handling network errors
- Timeout handling
- Response validation
"""

import requests
from requests.exceptions import (
    ConnectionError,
    Timeout,
    HTTPError,
    RequestException
)


import time
import logging


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def safe_api_request(url, timeout=5, retries=3):
    """Make an API request with retry, logging, and proper error handling."""

    logging.info(f"Starting request: {url}")

    for attempt in range(1, retries + 1):
        try:
            logging.info(f"Attempt {attempt} for URL: {url}")

            response = requests.get(url, timeout=timeout)
            response.raise_for_status()

            logging.info(f"Request successful: {url}")
            return {"success": True, "data": response.json()}

        except (ConnectionError, Timeout) as e:
            logging.warning(f"Attempt {attempt} failed due to network issue: {e}")

            if attempt < retries:
                logging.info("Retrying after 1 second...")
                time.sleep(1)
            else:
                logging.error(f"All {retries} attempts failed for {url}")
                return {
                    "success": False,
                    "error": f"Failed after {retries} attempts: {str(e)}"
                }

        except HTTPError as e:
            status_code = e.response.status_code if e.response else "Unknown"
            logging.error(f"HTTP error {status_code} for {url}")
            return {
                "success": False,
                "error": f"HTTP Error: {status_code}"
            }

        except RequestException as e:
            logging.error(f"Request exception for {url}: {e}")
            return {
                "success": False,
                "error": f"Request failed: {str(e)}"
            }




def validate_crypto_response(data):
    """Validate crypto API response structure."""
    try:
        quotes = data["quotes"]
        usd = quotes["USD"]

        required_fields = ["price", "percent_change_24h"]
        for field in required_fields:
            if field not in usd:
                return False, f"Missing field: {field}"

        return True, None

    except KeyError as e:
        return False, f"Missing key: {e}"





def demo_error_handling():
    """Demonstrate different error scenarios."""
    print("=== Error Handling Demo ===\n")

    # Test 1: Successful request
    print("--- Test 1: Valid URL ---")
    result = safe_api_request("https://jsonplaceholder.typicode.com/posts/1")
    if result["success"]:
        print(f"Success! Got post: {result['data']['title'][:30]}...")
    else:
        print(f"Failed: {result['error']}")

    # Test 2: 404 Error
    print("\n--- Test 2: Non-existent Resource (404) ---")
    result = safe_api_request("https://jsonplaceholder.typicode.com/posts/99999")
    if result["success"]:
        print(f"Success! Data: {result['data']}")
    else:
        print(f"Failed: {result['error']}")

    # Test 3: Invalid domain
    print("\n--- Test 3: Invalid Domain ---")
    result = safe_api_request("https://this-domain-does-not-exist-12345.com/api")
    if result["success"]:
        print(f"Success!")
    else:
        print(f"Failed: {result['error']}")

    # Test 4: Timeout (using very short timeout)
    print("\n--- Test 4: Timeout Simulation ---")
    result = safe_api_request("https://httpstat.us/200?sleep=5000", timeout=1)
    if result["success"]:
        print(f"Success!")
    else:
        print(f"Failed: {result['error']}")


def fetch_crypto_safely():
    print("\n=== Safe Crypto Price Checker ===\n")

    coin = input("Enter coin (btc-bitcoin, eth-ethereum): ").strip().lower()

    if not coin:
        print("Error: Please enter a coin name.")
        return

    url = f"https://api.coinpaprika.com/v1/tickers/{coin}"
    result = safe_api_request(url)

    if result["success"]:
        data = result["data"]
        is_valid, error = validate_crypto_response(data)

        if not is_valid:
            print(f"❌ Invalid response: {error}")
            return

        usd = data["quotes"]["USD"]
        print(f"\n{data['name']} ({data['symbol']})")
        print(f"Price: ${usd['price']:,.2f}")
        print(f"24h Change: {usd['percent_change_24h']:+.2f}%")

    else:
        print(f"\nError: {result['error']}")


def validate_json_response():
    """Demonstrate JSON validation."""
    print("\n=== JSON Validation Demo ===\n")

    url = "https://jsonplaceholder.typicode.com/users/1"

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        # Validate expected fields exist
        required_fields = ["name", "email", "phone"]
        missing = [f for f in required_fields if f not in data]

        if missing:
            print(f"Warning: Missing fields: {missing}")
        else:
            print("All required fields present!")
            print(f"Name: {data['name']}")
            print(f"Email: {data['email']}")
            print(f"Phone: {data['phone']}")

    except requests.exceptions.JSONDecodeError:
        print("Error: Response is not valid JSON")

    except Exception as e:
        print(f"Error: {e}")


def main():
    """Run all demos."""
    demo_error_handling()
    print("\n" + "=" * 40 + "\n")
    validate_json_response()
    print("\n" + "=" * 40 + "\n")
    fetch_crypto_safely()


if __name__ == "__main__":
    main()


# --- EXERCISES ---
#
# Exercise 1: Add retry logic - if request fails, try again up to 3 times
#             Hint: Use a for loop and time.sleep() between retries
#
# Exercise 2: Create a function that validates crypto response
#             Check that 'quotes' and 'USD' keys exist before accessing
#
# Exercise 3: Add logging to track all API requests
#             import logging
#             logging.basicConfig(level=logging.INFO)
