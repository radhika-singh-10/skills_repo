#!/usr/bin/env python3
"""
Skill Audit Service - Security scanner for ClawHub/OpenClaw skills
Checks for: malicious code, suspicious URLs, credential theft, shell injection
"""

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
    return report

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2:
        print("Usage: audit.py <skill_url>")
        sys.exit(1)
    
    url = sys.argv[1]
    content = fetch_skill(url)
    if not content:
        print(f"Failed to fetch skill from {url}")
        sys.exit(1)
    
    result = analyze_skill(content, url)
    print(format_report(result))
