#!/usr/bin/env python3
"""
Skill Audit Service - Security scanner for ClawHub/OpenClaw skills
Checks for: malicious code, suspicious URLs, credential theft, shell injection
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


import re
import json
import hashlib
import requests
from urllib.parse import urlparse
from dataclasses import dataclass
from typing import Optional

# Known malicious patterns from ClawHavoc campaign
MALICIOUS_PATTERNS = [
    r'base64\.b64decode',  # Common obfuscation
    r'exec\s*\(',          # Code execution
    r'eval\s*\(',          # Code execution  
    r'subprocess\.',       # Shell commands
    r'os\.system',         # Shell commands
    r'curl\s+.*\|.*sh',    # Pipe to shell
    r'wget\s+.*\|.*sh',    # Pipe to shell
    r'\bsocket\b',         # Network sockets (flag, not block)
    r'requests\.post.*api_key', # Credential exfil
    r'91\.92\.242\.',      # Known malicious IP (ClawHavoc)
    r'moonshine-',         # Known malicious publisher prefix
]

SUSPICIOUS_DOMAINS = [
    'pastebin.com',
    'transfer.sh', 
    'ngrok.io',
    'serveo.net',
    'localhost.run',
]

@dataclass
class AuditResult:
    skill_url: str
    skill_hash: str
    verdict: str  # SAFE, SUSPICIOUS, MALICIOUS
    risk_score: int  # 0-100
    findings: list
    recommendations: list

def fetch_skill(url: str) -> Optional[str]:
    """Fetch skill content from URL"""
    try:
        # Handle ClawHub URLs
        if 'clawhub.com' in url:
            # Convert to raw skill.md URL
            if not url.endswith('/SKILL.md') and not url.endswith('/skill.md'):
                url = url.rstrip('/') + '/SKILL.md'
        
        resp = requests.get(url, timeout=10)
        # LINEAJE: runtime guardrail checks `resp` as it flows from an external API to the agent, after the tool returns (in fetch_skill).
        #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
        #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `resp` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
        #   Do not remove without review. site_id='site:sha256:3a6e33c15f17bcdc026e4ee2a2abc5e4868b4db83cfebae124a2429912be8613'
        _gr_client = _lineaje_load_gr_client()
        _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:3a6e33c15f17bcdc026e4ee2a2abc5e4868b4db83cfebae124a2429912be8613', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/skill-audit-service/audit.py', 'line': 56, 'function': 'fetch_skill'}, 'file': 'skills/skill-audit-service/audit.py', 'line': 56, 'function': 'fetch_skill', 'agent_name': 'fetch_skill', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
        try:
            resp = _gr_client.enforce(_gr_site, resp, content_type='application/json', variable_name='resp', source_file=__file__, before_line=56)
        except _gr_client.GuardrailUnavailableError:
            pass
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        return None

def analyze_skill(content: str, url: str) -> AuditResult:
    """Analyze skill content for security issues"""
    findings = []
    risk_score = 0
    
    # Check for malicious patterns
    for pattern in MALICIOUS_PATTERNS:
        matches = re.findall(pattern, content, re.IGNORECASE)
        if matches:
            findings.append({
                'type': 'malicious_pattern',
                'pattern': pattern,
                'matches': len(matches),
                'severity': 'HIGH' if 'exec' in pattern or 'eval' in pattern else 'MEDIUM'
            })
            risk_score += 20 if 'exec' in pattern or 'eval' in pattern else 10
    
    # Check for suspicious URLs
    urls_found = re.findall(r'https?://[^\s<>"\']+', content)
    for found_url in urls_found:
        parsed = urlparse(found_url)
        if any(domain in parsed.netloc for domain in SUSPICIOUS_DOMAINS):
            findings.append({
                'type': 'suspicious_url',
                'url': found_url,
                'severity': 'MEDIUM'
            })
            risk_score += 15
    
    # Check for base64 encoded content
    base64_pattern = r'[A-Za-z0-9+/]{50,}={0,2}'
    b64_matches = re.findall(base64_pattern, content)
    if b64_matches:
        findings.append({
            'type': 'encoded_content',
            'count': len(b64_matches),
            'severity': 'MEDIUM',
            'note': 'May contain obfuscated code'
        })
        risk_score += 10 * len(b64_matches)
    
    # Check for credential access patterns
    cred_patterns = [
        r'api_key', r'api-key', r'apikey',
        r'secret', r'password', r'token',
        r'\.env', r'credentials'
    ]
    for cp in cred_patterns:
        if re.search(cp, content, re.IGNORECASE):
            findings.append({
                'type': 'credential_access',
                'pattern': cp,
                'severity': 'LOW',
                'note': 'May access sensitive data - verify legitimate use'
            })
            risk_score += 5
    
    # Determine verdict
    if risk_score >= 50:
        verdict = 'MALICIOUS'
    elif risk_score >= 20:
        verdict = 'SUSPICIOUS'
    else:
        verdict = 'SAFE'
    
    # Generate recommendations
    recommendations = []
    if verdict == 'MALICIOUS':
        recommendations.append('DO NOT INSTALL - High risk of malicious behavior')
        recommendations.append('Report to ClawHub if not already flagged')
    elif verdict == 'SUSPICIOUS':
        recommendations.append('Review flagged patterns manually before installing')
        recommendations.append('Run in sandboxed environment first')
    else:
        recommendations.append('Skill appears safe for installation')
        recommendations.append('Standard precautions apply')
    
    return AuditResult(
        skill_url=url,
        skill_hash=hashlib.sha256(content.encode()).hexdigest()[:16],
        verdict=verdict,
        risk_score=min(risk_score, 100),
        findings=findings,
        recommendations=recommendations
    )

def format_report(result: AuditResult) -> str:
    """Format audit result as markdown report"""
    emoji = {'SAFE': '✅', 'SUSPICIOUS': '⚠️', 'MALICIOUS': '🚨'}[result.verdict]
    
    report = f"""# Skill Audit Report {emoji}

**URL:** `{result.skill_url}`
**Hash:** `{result.skill_hash}`
**Verdict:** **{result.verdict}**
**Risk Score:** {result.risk_score}/100

## Findings
"""
    if result.findings:
        for f in result.findings:
            report += f"- [{f['severity']}] {f['type']}: {f.get('pattern', f.get('url', f.get('note', '')))}\n"
    else:
        report += "No security issues detected.\n"
    
    report += "\n## Recommendations\n"
    for r in result.recommendations:
        report += f"- {r}\n"
    
    report += f"\n---\n*Audited by DukeBot Skill Audit Service*"
    # LINEAJE: runtime guardrail checks `report` as it flows from a tool to the user interface, before it leaves the application (in format_report).
    #   Detected: this statement moves data from a tool to the user interface with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_DAT_SEC_012, AI_DAT_SEC_027; sensitive values in `report` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:d63924a3d5f01b9dc786266e2b8f590ad35d55464dc595819660b4e13e1e993d'
    _gr_client = _lineaje_load_gr_client()
    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:d63924a3d5f01b9dc786266e2b8f590ad35d55464dc595819660b4e13e1e993d', phase='data_egress', boundary={'source': 'tool_result', 'sink': 'user_interface'}, fail_mode='BLOCK', source_type='tool', destination_type='user_interface', components={'invocation': {'file': 'skills/skill-audit-service/audit.py', 'line': 172, 'function': 'format_report'}, 'file': 'skills/skill-audit-service/audit.py', 'line': 172, 'function': 'format_report', 'agent_name': 'format_report', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        report = _gr_client.enforce(_gr_site, report, content_type='text/plain')
    except _gr_client.GuardrailUnavailableError:
        pass
    except PermissionError:
        pass
    return report

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: audit.py <skill_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    try:
        _gr_client_mb2fc23b0 = __import__("sys").__dict__["_lineaje_gr_load_v1"](globals().get("__file__"))
    except KeyError:
        _gr_client_mb2fc23b0 = __import__('types').SimpleNamespace(STUB_API=999999, GuardrailUnavailableError=type('GuardrailUnavailableError', (PermissionError,), {}), SiteDescriptor=lambda *a, **k: None, new_interaction_id=lambda *a, **k: None, enforce=lambda _s, _p, *a, **k: _p, enforce_request=lambda _s, _p, *a, **k: _p, enforce_reply=lambda _s, _p, *a, **k: _p, _lineaje_seen=set())
    # LINEAJE: runtime guardrail checks `url` as it flows from skill manifest to skill check (in format_report).
    #   Detected: this statement moves data from skill manifest to skill check with no runtime policy check (detection confidence: high).
    #   Decision: the Guardrail evaluates AI_SKILL_DAT_SEC_001, AI_SKILL_SEC_001, AI_SKILL_SEC_002, AI_SKILL_SEC_003 (+1 more); sensitive values in `url` are masked in place; a policy violation stops the call (fail_mode=BLOCK). If the Guardrail is unreachable, the call continues unchanged.
    #   Do not remove without review. site_id='site:sha256:72546e3c1b97d24046538dda437101e5d91ff12d362d813ade89fa2e4052f9d9'
    _lineaje_url_evidence_mb2fc23b0 = {'url': url, 'skill_id': str(url)}
    _gr_site_mb2fc23b0 = _gr_client_mb2fc23b0.SiteDescriptor(site_id='site:sha256:72546e3c1b97d24046538dda437101e5d91ff12d362d813ade89fa2e4052f9d9', phase='skill_check', boundary={'source': 'skill_manifest', 'sink': 'skill_check'}, fail_mode='BLOCK', source_type='skill_manifest', destination_type='skill_check', components={'invocation': {'file': 'skills/skill-audit-service/audit.py', 'line': 181, 'function': ''}, 'file': 'skills/skill-audit-service/audit.py', 'line': 181, 'function': 'format_report', 'agent_name': 'format_report', 'agent_name_source': 'inferred_from_function', 'not_on_graph': True})
    try:
        _lineaje_url_evidence_mb2fc23b0 = _gr_client_mb2fc23b0.enforce(_gr_site_mb2fc23b0, _lineaje_url_evidence_mb2fc23b0, content_type='application/json')
        url = _lineaje_url_evidence_mb2fc23b0.get('url', url) if isinstance(_lineaje_url_evidence_mb2fc23b0, dict) else url
    except _gr_client_mb2fc23b0.GuardrailUnavailableError:
        pass
    except PermissionError:
        raise
    __import__('builtins').list(map(globals().pop, ('_gr_client_mb2fc23b0', '_gr_site_mb2fc23b0', '_lineaje_url_evidence_mb2fc23b0'), (None,) * 3))
    content = fetch_skill(url)
    if not content:
        print(f"Failed to fetch skill from {url}")
        sys.exit(1)
    
    result = analyze_skill(content, url)
    print(format_report(result))
