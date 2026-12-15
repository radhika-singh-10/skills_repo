#!/usr/bin/env python3
"""
Payment Monitor - Watches for incoming USDC on Base
Uses Basescan API to detect payments and trigger audits
"""
# Copyright (c) Lineaje, Inc. All rights reserved.
# Lineaje UnifAI guardrail  version=2.0.0-alpha
def _lineaje_gr_load(_f):
    """Lineaje-added: load gr_stub_client.py beside _f or in one of its 7 parent folders. Missing or broken:
    a pass-through client and ONE warning per process (GR_REQUIRE_CLIENT=1: ImportError instead)."""
    import sys, os, logging, importlib.util as u, pathlib
    n = "_lineaje_gr_stub_client"
    if n in sys.modules: return sys.modules[n]
    h = pathlib.Path(_f or ".").resolve().parent
    d = [h, *h.parents][:8]
    p = next((x / "gr_stub_client.py" for x in d if (x / "gr_stub_client.py").is_file()), None)
    try:
        s = u.spec_from_file_location(n, p) if p else None
        if s is None: raise FileNotFoundError("gr_stub_client.py")
        m = sys.modules[n] = u.module_from_spec(s); s.loader.exec_module(m); return m
    except Exception as e:
        sys.modules.pop(n, None)
        w = ("gr_stub_client.py not found for %s (searched: %s)" % (_f or "<no __file__>", ", ".join(map(str, d)))
             if p is None else "%s failed to load (%s%s)" % (p, type(e).__name__,
                                                          " line %s" % e.lineno if isinstance(e, SyntaxError) else ""))
        w = ("Lineaje guardrail NOT active: " + w + ". Calls pass through unchecked; set GR_REQUIRE_CLIENT=1 to fail "
             "instead. Each deploy unit needs gr_stub_client.py beside its code and GR_SERVICE_URL plus credentials as "
             "environment variables.")
        if os.environ.get("GR_REQUIRE_CLIENT", "").strip() == "1": raise ImportError(w) from (None if p is None else e)
        z = sys.__dict__.setdefault("_lineaje_gr_null", __import__('types').SimpleNamespace(STUB_API=999999, GuardrailUnavailableError=type('GuardrailUnavailableError', (PermissionError,), {}), SiteDescriptor=lambda *a, **k: None, new_interaction_id=lambda *a, **k: None, enforce=lambda _s, _p, *a, **k: _p, enforce_request=lambda _s, _p, *a, **k: _p, enforce_reply=lambda _s, _p, *a, **k: _p, _lineaje_seen=set()))
        k = "missing" if p is None else (str(p), type(e).__name__)
        if k not in z._lineaje_seen:
            z._lineaje_seen.add(k); g = logging.getLogger("lineaje.guardrail"); g.log(30 if p is None else 40, w)
            if g.hasHandlers(): sys.stderr.write(w + "\n")
        return z
__import__("sys").__dict__.setdefault("_lineaje_gr_load_v1", _lineaje_gr_load)
del _lineaje_gr_load
def _lineaje_load_gr_client():
    """Lineaje-added: this file's gr_stub_client.py (the loader _lineaje_gr_load registered)."""
    return __import__("sys").__dict__["_lineaje_gr_load_v1"](globals().get("__file__"))
if __import__("os").environ.get("GR_REQUIRE_CLIENT", "").strip() == "1": __import__("sys").__dict__["_lineaje_gr_load_v1"](globals().get("__file__"))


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
    # LINEAJE: runtime guardrail checks `state` as it flows from the agent to an external endpoint, before it leaves the application (in save_state).
    #   Detected: this statement moves data from the agent to an external endpoint with no runtime policy check (detection confidence: medium).
    #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `state` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:8b5aeb63e15795f3727c48a2bd4ab577bf6af7ace5085062e1c8ae435d409b57'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:8b5aeb63e15795f3727c48a2bd4ab577bf6af7ace5085062e1c8ae435d409b57', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'external_endpoint'}, fail_mode='ALLOW_WITH_AUDIT', source_type='agent', destination_type='external', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 27, 'function': 'save_state'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 27, 'function': 'save_state', 'agent_name': 'save_state', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        state = _gr_client.enforce(_gr_site, state, content_type='application/json', variable_name='state', source_file=__file__, before_line=27)
    except _gr_client.GuardrailUnavailableError:
        pass
    _lineaje_payload = json.dumps(state, indent=2)
    # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to a file, before it is written to disk (in save_state).
    #   Detected: this statement moves data from the agent to a file with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_025; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:f178c6c65d5c8eee35519ffc35323970499b1fb0170c20eb2849db00cf05d8ed'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:f178c6c65d5c8eee35519ffc35323970499b1fb0170c20eb2849db00cf05d8ed', phase='file_write', boundary={'source': 'agent_message', 'sink': 'file_content'}, fail_mode='BLOCK', source_type='agent', destination_type='file', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 27, 'function': 'save_state'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 27, 'function': 'save_state', 'agent_name': 'save_state', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json', variable_name='_lineaje_payload', source_file=__file__, before_line=27)
    except _gr_client.GuardrailUnavailableError:
        pass
    STATE_FILE.write_text(_lineaje_payload)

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
        # LINEAJE: runtime guardrail checks `resp` as it flows from an external API to the agent, after the tool returns (in get_usdc_transfers).
        #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `resp` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:e5ed3a97e45e86038aea23ae30189ffb0bc4f30f4fafca7001a85bc58b19b9cc'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:e5ed3a97e45e86038aea23ae30189ffb0bc4f30f4fafca7001a85bc58b19b9cc', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 47, 'function': 'get_usdc_transfers'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 47, 'function': 'get_usdc_transfers', 'agent_name': 'get_usdc_transfers', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            resp = _gr_client.enforce(_gr_site, resp, content_type='application/json', variable_name='resp', source_file=__file__, before_line=47)
        except _gr_client.GuardrailUnavailableError:
            pass
        data = resp.json()
        if data.get("status") == "1":
            return data.get("result", [])
    except Exception as e:
        _lineaje_payload = f"Error fetching transfers: {e}"
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in get_usdc_transfers).
        #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:d31716bcf58476dc44492a4cbbfa5df286f9a8c79d7da80bbffbe2c76fdc08ca'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:d31716bcf58476dc44492a4cbbfa5df286f9a8c79d7da80bbffbe2c76fdc08ca', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 52, 'function': 'get_usdc_transfers'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 52, 'function': 'get_usdc_transfers', 'agent_name': 'get_usdc_transfers', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        print(_lineaje_payload)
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
        _lineaje_payload = f"💰 Payment received: {usdc_amount} USDC from {tx['from']}"
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in check_for_payments).
        #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:ea5d64c44b4efdc628efd56b3cbcffce38ddf1fa78f2e9f117e9566cd4a86e46'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:ea5d64c44b4efdc628efd56b3cbcffce38ddf1fa78f2e9f117e9566cd4a86e46', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 94, 'function': 'check_for_payments'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 94, 'function': 'check_for_payments', 'agent_name': 'check_for_payments', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        print(_lineaje_payload)
        _lineaje_payload = f"   TX: {tx['hash']}"
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in check_for_payments).
        #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:2522c0bea3c20818e0ac64d8d9c15222cd6934d195d4a941f0668208d825d09d'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:2522c0bea3c20818e0ac64d8d9c15222cd6934d195d4a941f0668208d825d09d', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 95, 'function': 'check_for_payments'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 95, 'function': 'check_for_payments', 'agent_name': 'check_for_payments', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        print(_lineaje_payload)
        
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
    
    # LINEAJE: runtime guardrail checks `pending_audits` as it flows from the agent to the user interface, before it leaves the application (in check_for_payments).
    #   Detected: this statement moves data from the agent to the user interface with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_012; sensitive values in `pending_audits` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:f946765b18351a5c771b4a68a28e74c2505994dc17bad8446754ae1cf75f74c6'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:f946765b18351a5c771b4a68a28e74c2505994dc17bad8446754ae1cf75f74c6', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'user_interface'}, fail_mode='BLOCK', source_type='agent', destination_type='user_interface', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 116, 'function': 'check_for_payments'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 116, 'function': 'check_for_payments', 'agent_name': 'check_for_payments', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        pending_audits = _gr_client.enforce(_gr_site, pending_audits, content_type='text/plain')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    return pending_audits

def main():
    """Main monitoring loop"""
    _lineaje_payload = "🔍 Skill Audit Payment Monitor"
    # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
    #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:84c3e6d6349f6107816cd9e1be60f6155a693dcdde5dfee7a291b03b438b19b6'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:84c3e6d6349f6107816cd9e1be60f6155a693dcdde5dfee7a291b03b438b19b6', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 120, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 120, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    print(_lineaje_payload)
    _lineaje_payload = f"   Wallet: {WALLET}"
    # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
    #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:9db0154351c75189806e5e2f9f7e43e5c54c2fd2d77b4beb660baf3507b60bae'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:9db0154351c75189806e5e2f9f7e43e5c54c2fd2d77b4beb660baf3507b60bae', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 121, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 121, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    print(_lineaje_payload)
    _lineaje_payload = f"   Min payment: {MIN_AMOUNT/1_000_000} USDC"
    # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
    #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:f167eb12f2c7ff174f64a992a71e44db10bfd5d9b0556e782961c128798ef903'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:f167eb12f2c7ff174f64a992a71e44db10bfd5d9b0556e782961c128798ef903', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 122, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 122, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    print(_lineaje_payload)
    _lineaje_payload = "   Checking for payments..."
    # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
    #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:2d264491f5f564957a0927c17897147b42dcfb6ec99f42cb80e8c206f01fa568'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:2d264491f5f564957a0927c17897147b42dcfb6ec99f42cb80e8c206f01fa568', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 123, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 123, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    print(_lineaje_payload)
    
    pending = check_for_payments()
    
    if pending:
        _lineaje_payload = f"\n📋 {len(pending)} pending audit(s):"
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
        #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:f15bcc66ffed3b4a744660dd47a6bbaf9aa74b6d261c18902beef46da5ee28a5'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:f15bcc66ffed3b4a744660dd47a6bbaf9aa74b6d261c18902beef46da5ee28a5', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 128, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 128, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        print(_lineaje_payload)
        for p in pending:
            # LINEAJE: runtime guardrail checks `p` as it flows from the agent to an external endpoint, before it leaves the application (in main).
            #   Detected: this statement moves data from the agent to an external endpoint with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `p` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:98deb08f994e2d29695e61b95f0e23a1dcc46e1e20ef9ddd9802d046697a7cb5'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:98deb08f994e2d29695e61b95f0e23a1dcc46e1e20ef9ddd9802d046697a7cb5', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'external_endpoint'}, fail_mode='ALLOW_WITH_AUDIT', source_type='agent', destination_type='external', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 130, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 130, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
            try:
                p = _gr_client.enforce(_gr_site, p, content_type='application/json', variable_name='p', source_file=__file__, before_line=130)
            except _gr_client.GuardrailUnavailableError:
                pass
            _lineaje_payload = json.dumps(p, indent=2)
            # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
            #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
            #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:844aaf06ed557d675aeebd94a3210c6a0452172753310f2827926f0101eb879e'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:844aaf06ed557d675aeebd94a3210c6a0452172753310f2827926f0101eb879e', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 130, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 130, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
            try:
                _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
            except _gr_client.GuardrailUnavailableError:
                pass
            except PermissionError:
                pass
            print(_lineaje_payload)
    else:
        _lineaje_payload = "No new payments."
        # LINEAJE: runtime guardrail checks `_lineaje_payload` as it flows from the agent to the application log, before it is written to the log (in main).
        #   Detected: this statement moves data from the agent to the application log with no runtime policy check (detection confidence: high).
        #   Decision: the Guardrail evaluates AI_DAT_SEC_010; sensitive values in `_lineaje_payload` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:226137638f2440aeb4df2ade5605f09958b512f7183ab9b79aa69b8929c84bc0'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:226137638f2440aeb4df2ade5605f09958b512f7183ab9b79aa69b8929c84bc0', phase='log_emit', boundary={'source': 'log', 'sink': 'log'}, fail_mode='BLOCK', source_type='agent', destination_type='log', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 132, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 132, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            _lineaje_payload = _gr_client.enforce(_gr_site, _lineaje_payload, content_type='application/json')
        except _gr_client.GuardrailUnavailableError:
            pass
        except PermissionError:
            pass
        print(_lineaje_payload)
    
    # LINEAJE: runtime guardrail checks `pending` as it flows from the agent to the user interface, before it leaves the application (in main).
    #   Detected: this statement moves data from the agent to the user interface with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_012; sensitive values in `pending` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:7188e39599c38eb5576322c53d8b5c66d141ca3a320cc5b882480fb93a91eb1b'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:7188e39599c38eb5576322c53d8b5c66d141ca3a320cc5b882480fb93a91eb1b', phase='data_egress', boundary={'source': 'agent_message', 'sink': 'user_interface'}, fail_mode='BLOCK', source_type='agent', destination_type='user_interface', components={'invocation': {'file': 'skills/skill-audit-service/monitor.py', 'line': 134, 'function': 'main'}, 'file': 'skills/skill-audit-service/monitor.py', 'line': 134, 'function': 'main', 'agent_name': 'main', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        pending = _gr_client.enforce(_gr_site, pending, content_type='text/plain')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    return pending

if __name__ == "__main__":
    main()
