// Skill Audit API - Vercel Serverless Function
const https = require('https');

// Malicious patterns from ClawHavoc campaign
const MALICIOUS_PATTERNS = [
  /base64\.b64decode/i,
  /exec\s*\(/i,
  /eval\s*\(/i,
  /subprocess\./i,
  /os\.system/i,
  /curl\s+.*\|.*sh/i,
  /wget\s+.*\|.*sh/i,
  /91\.92\.242\./,
  /moonshine-/i,
];

const SUSPICIOUS_DOMAINS = ['pastebin.com', 'transfer.sh', 'ngrok.io', 'serveo.net'];

function fetchUrl(url) {
  return new Promise((resolve, reject) => {
    https.get(url, { timeout: 10000 }, (res) => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(data));
    }).on('error', reject);
  });
}

function analyzeSkill(content, url) {
  const findings = [];
  let riskScore = 0;

  // Check malicious patterns
  for (const pattern of MALICIOUS_PATTERNS) {
    const matches = content.match(pattern);
    if (matches) {
      findings.push({ type: 'malicious_pattern', pattern: pattern.source, severity: 'HIGH' });
      riskScore += 20;
    }
  }

  // Check suspicious URLs
  const urls = content.match(/https?:\/\/[^\s<>"']+/g) || [];
  for (const foundUrl of urls) {
    if (SUSPICIOUS_DOMAINS.some(d => foundUrl.includes(d))) {
      findings.push({ type: 'suspicious_url', url: foundUrl, severity: 'MEDIUM' });
      riskScore += 15;
    }
  }

  // Check base64 blobs
  const b64 = content.match(/[A-Za-z0-9+\/]{50,}={0,2}/g) || [];
  if (b64.length > 0) {
    findings.push({ type: 'encoded_content', count: b64.length, severity: 'MEDIUM' });
    riskScore += 10 * b64.length;
  }

  const verdict = riskScore >= 50 ? 'MALICIOUS' : riskScore >= 20 ? 'SUSPICIOUS' : 'SAFE';
  
  return {
    url,
    verdict,
    riskScore: Math.min(riskScore, 100),
    findings,
    recommendations: verdict === 'MALICIOUS' 
      ? ['DO NOT INSTALL', 'Report to ClawHub']
      : verdict === 'SUSPICIOUS'
      ? ['Review manually before installing', 'Run in sandbox first']
      : ['Skill appears safe', 'Standard precautions apply']
  };
}

module.exports = async (req, res) => {
  // CORS
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  
  if (req.method === 'OPTIONS') return res.status(200).end();
  
  // GET = info
  if (req.method === 'GET' && !req.query.url) {
    return res.json({
      service: 'DukeBot Skill Audit',
      version: '0.1.0',
      pricing: { amount: 5, currency: 'USDC', chain: 'base', address: '0x5eCE886472627D4826682F7bb6c3490BE1a7221f' },
      usage: 'GET /api?url=<skill_url> or POST /api with { url: "<skill_url>" }'
    });
  }

  // Get URL from query or body
  const url = req.query.url || req.body?.url;
  if (!url) {
    return res.status(400).json({ error: 'Missing url parameter' });
  }

  try {
    // Normalize ClawHub URLs
    let fetchUrl_str = url;
    if (url.includes('clawhub.com') && !url.endsWith('/SKILL.md') && !url.endsWith('/skill.md')) {
      fetchUrl_str = url.replace(/\/$/, '') + '/SKILL.md';
    }

    const content = await fetchUrl(fetchUrl_str);
    const result = analyzeSkill(content, url);
    
    return res.json({ success: true, audit: result });
  } catch (err) {
    return res.status(500).json({ error: 'Failed to fetch skill', details: err.message });
  }
};
