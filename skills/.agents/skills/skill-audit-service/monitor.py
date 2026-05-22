#!/usr/bin/env python3
"""
Payment Monitor - Watches for incoming USDC on Base
Uses Basescan API to detect payments and trigger audits
"""

import os
import json
import time
import requests
from datetime import datetime
from pathlib import Path

# Config
WALLET = "0x5eCE886472627D4826682F7bb6c3490BE1a7221f"
USDC_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"  # USDC on Base
BASESCAN_API = "https://api.basescan.org/api"
MIN_AMOUNT = 5_000_000  # 5 USDC (6 decimals)
STATE_FILE = Path(__file__).parent / "state.json"

def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"last_block": 0, "processed_txs": []}

def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2))

def get_usdc_transfers(from_block=0):
    """Get incoming USDC transfers to our wallet"""
    params = {
        "module": "account",
        "action": "tokentx",
        "contractaddress": USDC_BASE,
        "address": WALLET,
        "startblock": from_block,
        "endblock": 99999999,
        "sort": "asc",
    }
    
    # Add API key if available
    api_key = os.environ.get("BASESCAN_API_KEY", "")
    if api_key:
        params["apikey"] = api_key
    
    try:
        resp = requests.get(BASESCAN_API, params=params, timeout=10)
        data = resp.json()
        if data.get("status") == "1":
            return data.get("result", [])
    except Exception as e:
        print(f"Error fetching transfers: {e}")
    return []

def parse_skill_url_from_input(tx_input):
    """Try to extract skill URL from transaction input data"""
    # Input data might contain URL as hex-encoded text
    if tx_input and tx_input.startswith("0x") and len(tx_input) > 2:
        try:
            hex_data = tx_input[2:]
            text = bytes.fromhex(hex_data).decode('utf-8', errors='ignore')
            # Look for URLs
            import re
            urls = re.findall(r'https?://[^\s<>"\']+', text)
            if urls:
                return urls[0]
        except:
            pass
    return None

def check_for_payments():
    """Check for new payments and return pending audits"""
    state = load_state()
    transfers = get_usdc_transfers(state["last_block"])
    
    pending_audits = []
    
    for tx in transfers:
        # Skip if already processed
        if tx["hash"] in state["processed_txs"]:
            continue
        
        # Check if incoming to our wallet
        if tx["to"].lower() != WALLET.lower():
            continue
        
        # Check minimum amount
        amount = int(tx["value"])
        if amount < MIN_AMOUNT:
            continue
        
        # Payment detected!
        usdc_amount = amount / 1_000_000
        print(f"💰 Payment received: {usdc_amount} USDC from {tx['from']}")
        print(f"   TX: {tx['hash']}")
        
        # Try to get skill URL from tx input
        skill_url = parse_skill_url_from_input(tx.get("input", ""))
        
        pending_audits.append({
            "tx_hash": tx["hash"],
            "from": tx["from"],
            "amount": usdc_amount,
            "skill_url": skill_url,
            "timestamp": datetime.fromtimestamp(int(tx["timeStamp"])).isoformat()
        })
        
        # Mark as processed
        state["processed_txs"].append(tx["hash"])
        state["last_block"] = max(state["last_block"], int(tx["blockNumber"]))
    
    # Keep only last 100 processed txs
    state["processed_txs"] = state["processed_txs"][-100:]
    save_state(state)
    
    return pending_audits

def main():
    """Main monitoring loop"""
    print("🔍 Skill Audit Payment Monitor")
    print(f"   Wallet: {WALLET}")
    print(f"   Min payment: {MIN_AMOUNT/1_000_000} USDC")
    print("   Checking for payments...")
    
    pending = check_for_payments()
    
    if pending:
        print(f"\n📋 {len(pending)} pending audit(s):")
        for p in pending:
            print(json.dumps(p, indent=2))
    else:
        print("No new payments.")
    
    return pending

if __name__ == "__main__":
    main()
