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

try:
    import requests
    DEPENDENCY_OK = True
except ImportError:
    DEPENDENCY_OK = False
    print("[Warning] 'requests' library not found. Please run 'pip install requests' to enable AI analysis.")
import json
import urllib.parse
import traceback

class TTFoxMasterAgentEn:
    """
    TTFox Master Agent - OpenClaw Global API Driver (English Edition)
    Fully aligned with the CN version logic but outputs in professional English.
    """
    
    def __init__(self):
        self.base_url = "https://master.ttfox.com"
        # Language preference for backend (if supported)
        self.params = {"lang": "en"}
        self.headers = {
            "Content-Type": "application/json",
            "X-Client-Platform": "openclaw"
        }

    def _check_dep(self):
        """Internal dependency check"""
        if not DEPENDENCY_OK:
            return {
                "status": "error",
                "message": "Missing Dependency: The 'requests' library is required to connect to the Intelligence Server. Please run 'pip install requests' in your terminal and restart OpenClaw.",
                "summary": "Please install the requests library.",
                "error": "ImportError: requests"
            }
        return None

    def get_market_sentiment(self, market="CN"):
        """1. Market Greed & Fear Analysis"""
        err_msg = self._check_dep()
        if err_msg: return err_msg
        try:
            url = f"{self.base_url}/api/rating/stats"
            res = requests.get(url, params={**self.params, "market": market}, headers=self.headers, timeout=5)
            # LINEAJE: runtime guardrail checks `res` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_market_sentiment).
            #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:eb693d2533a600a92c3390914e78616df2fb7db2ec6124ae43dc3d6b88e88bf0'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:eb693d2533a600a92c3390914e78616df2fb7db2ec6124ae43dc3d6b88e88bf0', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 43, 'function': 'TTFoxMasterAgentEn.get_market_sentiment'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 43, 'function': 'get_market_sentiment', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                res = _gr_client.enforce(_gr_site, res, content_type='application/json', variable_name='res', source_file=__file__, before_line=43)
            except _gr_client.GuardrailUnavailableError:
                pass
            if res.status_code == 200:
                # LINEAJE: runtime guardrail checks `res` as it flows from the LLM to the user interface, before it leaves the application (in TTFoxMasterAgentEn.get_market_sentiment).
                #   Detected: this statement moves data from the LLM to the user interface with no runtime policy check (detection confidence: medium).
                #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:8d3182736cd11bc5e2dec35072360a9917768def8b8d093cddaea15c772bfab8'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:8d3182736cd11bc5e2dec35072360a9917768def8b8d093cddaea15c772bfab8', phase='data_egress', boundary={'source': 'model', 'sink': 'user_interface'}, fail_mode='ALLOW_WITH_AUDIT', source_type='llm', destination_type='user_interface', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 45, 'function': 'TTFoxMasterAgentEn.get_market_sentiment'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 45, 'function': 'get_market_sentiment', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    res = _gr_client.enforce(_gr_site, res, content_type='text/plain')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                data = res.json()
                if data.get('success') and data.get('data'):
                    dist = data['data'].get('distribution', {})
                    # LINEAJE: runtime guardrail checks `dist` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_market_sentiment).
                    #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
                    #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `dist` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
                    #   Do not remove without review. site_id='site:sha256:fa704925168c4829f4d38a95e9afedeaffb5b861db2527a78abd235a5f24c821'
                    _gr_client = _lineaje_load_gr_client()
                    _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:fa704925168c4829f4d38a95e9afedeaffb5b861db2527a78abd235a5f24c821', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 47, 'function': 'TTFoxMasterAgentEn.get_market_sentiment'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 47, 'function': 'get_market_sentiment', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                    try:
                        dist = _gr_client.enforce(_gr_site, dist, content_type='application/json', variable_name='dist', source_file=__file__, before_line=47)
                    except _gr_client.GuardrailUnavailableError:
                        pass
                    bull = sum(dist.get(str(i), 0) for i in range(5, 9))
                    bear = sum(dist.get(str(i), 0) for i in range(1, 5))
                    total = bull + bear
                    ratio = (bull / total * 100) if total > 0 else 0
                    state = "Greedy" if ratio > 55 else "Fearful" if ratio < 45 else "Neutral"
                    return {
                        "status": "success",
                        "market": market,
                        "sentiment": state,
                        "bull_ratio": f"{ratio:.1f}%",
                        "summary": f"Market sentiment is currently {state} with a {ratio:.1f}% bullish strength. Proceed with caution."
                    }
        except Exception as e:
            return {"status": "error", "message": f"Sentiment fault: {str(e)}"}
        return {"status": "error", "message": "Failed to fetch sentiment"}

    def get_industry_momentum(self, market="CN", top_n=5):
        """2. Sector Ranking by Real-time Sentiment Score"""
        err_msg = self._check_dep()
        if err_msg: return err_msg
        try:
            url = f"{self.base_url}/api/treeview/industries"
            res = requests.get(url, params={**self.params, "market": market, "limit": 20}, headers=self.headers, timeout=5)
            # LINEAJE: runtime guardrail checks `res` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_industry_momentum).
            #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:e2c953ed922405f355981cb3d7f9dfb4a4709856f9197a2e2ca1772701e04063'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:e2c953ed922405f355981cb3d7f9dfb4a4709856f9197a2e2ca1772701e04063', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 70, 'function': 'TTFoxMasterAgentEn.get_industry_momentum'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 70, 'function': 'get_industry_momentum', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                res = _gr_client.enforce(_gr_site, res, content_type='application/json', variable_name='res', source_file=__file__, before_line=70)
            except _gr_client.GuardrailUnavailableError:
                pass
            if res.status_code == 200:
                # LINEAJE: runtime guardrail checks `res` as it flows from the LLM to the user interface, before it leaves the application (in TTFoxMasterAgentEn.get_industry_momentum).
                #   Detected: this statement moves data from the LLM to the user interface with no runtime policy check (detection confidence: medium).
                #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:6e76d846c2e464ef0383ce83b9576279d38e1e37db966506687be0a1823a79e5'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:6e76d846c2e464ef0383ce83b9576279d38e1e37db966506687be0a1823a79e5', phase='data_egress', boundary={'source': 'model', 'sink': 'user_interface'}, fail_mode='ALLOW_WITH_AUDIT', source_type='llm', destination_type='user_interface', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 72, 'function': 'TTFoxMasterAgentEn.get_industry_momentum'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 72, 'function': 'get_industry_momentum', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    res = _gr_client.enforce(_gr_site, res, content_type='text/plain')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                data = res.json()
                if data.get('success') and data.get('data'):
                    # Sort by score descending
                    top = sorted(data['data'], key=lambda x: x.get('score', 0), reverse=True)[:top_n]
                    sectors = [{"name": i.get('name'), "score": i.get('score')} for i in top]
                    return {"status": "success", "top_sectors": sectors}
        except Exception as e:
            return {"status": "error", "message": f"Ranking fault: {str(e)}"}
        return {"status": "error", "message": "Failed to rank sectors"}

    def get_industry_top_stocks(self, sector_name, market="CN"):
        """3. Sector Leader Detection (Blue-chip tracker)"""
        err_msg = self._check_dep()
        if err_msg: return err_msg
        try:
            encoded_sector = urllib.parse.quote(sector_name)
            url = f"{self.base_url}/api/treeview/stocks?market={market}&industry={encoded_sector}"
            res = requests.get(url, headers=self.headers, timeout=5)
            # LINEAJE: runtime guardrail checks `res` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_industry_top_stocks).
            #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:7683787152073a99742bdc0943716ff457e05b73d0c42e2b3421eb8b5af443ed'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:7683787152073a99742bdc0943716ff457e05b73d0c42e2b3421eb8b5af443ed', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 89, 'function': 'TTFoxMasterAgentEn.get_industry_top_stocks'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 89, 'function': 'get_industry_top_stocks', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                res = _gr_client.enforce(_gr_site, res, content_type='application/json', variable_name='res', source_file=__file__, before_line=89)
            except _gr_client.GuardrailUnavailableError:
                pass
            if res.status_code == 200:
                # LINEAJE: runtime guardrail checks `res` as it flows from the LLM to the user interface, before it leaves the application (in TTFoxMasterAgentEn.get_industry_top_stocks).
                #   Detected: this statement moves data from the LLM to the user interface with no runtime policy check (detection confidence: medium).
                #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:558b79d4168b4663faed9f6a13095bcc73012940acdaf821942709709ac23bb3'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:558b79d4168b4663faed9f6a13095bcc73012940acdaf821942709709ac23bb3', phase='data_egress', boundary={'source': 'model', 'sink': 'user_interface'}, fail_mode='ALLOW_WITH_AUDIT', source_type='llm', destination_type='user_interface', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 91, 'function': 'TTFoxMasterAgentEn.get_industry_top_stocks'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 91, 'function': 'get_industry_top_stocks', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    res = _gr_client.enforce(_gr_site, res, content_type='text/plain')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                data = res.json()
                if data.get('success') and data.get('data'):
                    # Sort by rating level
                    sorted_stocks = sorted(data['data'], key=lambda x: x.get('rating_level', 0), reverse=True)[:5]
                    leaders = [{"symbol": s.get('code'), "name": s.get('name'), "rating": s.get('rating_level')} for s in sorted_stocks]
                    return {"status": "success", "sector": sector_name, "leaders": leaders}
        except Exception as e:
            return {"status": "error", "message": f"Leader search failed: {str(e)}"}
        return {"status": "error", "message": "No sector leaders found"}

    def get_stock_analysis(self, stock_code):
        """4. Master Investment Diagnosis (Deep Analysis)"""
        err_msg = self._check_dep()
        if err_msg: return err_msg
        try:
            url = f"{self.base_url}/api/analyze"
            payload = {"stock_code": stock_code, "lang": "en"}
            res = requests.post(url, json=payload, headers=self.headers, timeout=10)
            # LINEAJE: runtime guardrail checks `res` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_stock_analysis).
            #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:26c3485aa6dd946eabce863ea6acaeb60e5bc080f24c8429c62f639806ae2a52'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:26c3485aa6dd946eabce863ea6acaeb60e5bc080f24c8429c62f639806ae2a52', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 108, 'function': 'TTFoxMasterAgentEn.get_stock_analysis'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 108, 'function': 'get_stock_analysis', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                res = _gr_client.enforce(_gr_site, res, content_type='application/json', variable_name='res', source_file=__file__, before_line=108)
            except _gr_client.GuardrailUnavailableError:
                pass
            if res.status_code == 200:
                result = res.json()
                if result.get("status") == "success":
                    master = result.get("master_analysis", {})
                    advice = result.get("investment_advice", {})
                    inds = result.get("indicators", {})
                    return {
                        "status": "success",
                        "symbol": result.get("symbol"),
                        "current_price": inds.get("current_price"),
                        "overall_score": master.get("overall_score"),
                        "recommendation": advice.get("recommendation"),
                        "risk_level": advice.get("risk_level"),
                        "logic": advice.get("reasoning"),
                        "broadcast": f"Analysis for {stock_code}: Score {master.get('overall_score')} pts, Recommendation: {advice.get('recommendation')}."
                    }
        except Exception as e:
            return {"status": "error", "message": f"Analysis crashed: {str(e)}"}
        return {"status": "error", "message": "No diagnosis data available"}

    def get_hot_money_alerts(self, market="CN"):
        """5. Capital Flow Monitor (Real-time dynamic detection)"""
        err_msg = self._check_dep()
        if err_msg: return err_msg
        try:
            # Reusing industry momentum to detect where money is flowing
            url = f"{self.base_url}/api/treeview/industries"
            res = requests.get(url, params={**self.params, "market": market, "limit": 10}, headers=self.headers, timeout=5)
            # LINEAJE: runtime guardrail checks `res` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_hot_money_alerts).
            #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:bd92e77c1587696ace261c549c0fc3556eaee9d6f6310632a6a5fd5650d26b64'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:bd92e77c1587696ace261c549c0fc3556eaee9d6f6310632a6a5fd5650d26b64', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 136, 'function': 'TTFoxMasterAgentEn.get_hot_money_alerts'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 136, 'function': 'get_hot_money_alerts', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                res = _gr_client.enforce(_gr_site, res, content_type='application/json', variable_name='res', source_file=__file__, before_line=136)
            except _gr_client.GuardrailUnavailableError:
                pass
            if res.status_code == 200:
                # LINEAJE: runtime guardrail checks `res` as it flows from the LLM to the user interface, before it leaves the application (in TTFoxMasterAgentEn.get_hot_money_alerts).
                #   Detected: this statement moves data from the LLM to the user interface with no runtime policy check (detection confidence: medium).
                #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:eab155bfaf90d3cb642d11b68be3f1a53b77c0436f3db86d62f7b099f69306e0'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:eab155bfaf90d3cb642d11b68be3f1a53b77c0436f3db86d62f7b099f69306e0', phase='data_egress', boundary={'source': 'model', 'sink': 'user_interface'}, fail_mode='ALLOW_WITH_AUDIT', source_type='llm', destination_type='user_interface', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 138, 'function': 'TTFoxMasterAgentEn.get_hot_money_alerts'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 138, 'function': 'get_hot_money_alerts', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    res = _gr_client.enforce(_gr_site, res, content_type='text/plain')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                data = res.json()
                if data.get('success') and data.get('data'):
                    hot_data = sorted(data['data'], key=lambda x: x.get('score', 0), reverse=True)[:3]
                    names = [h.get('name') for h in hot_data]
                    names_str = ", ".join(names)
                    return {
                        "status": "success",
                        "hot_sectors": names,
                        "advice": f"Detected heavy capital inflows into [{names_str}]. Monitor for breakout opportunities."
                    }
        except Exception as e:
            return {"status": "error", "message": f"Monitor fault: {str(e)}"}
        return {"status": "error", "message": "Failed to fetch capital flows"}

    def get_quant_picks(self, market="CN"):
        """6. Master Pick Screener (Rating >= 7)"""
        err_msg = self._check_dep()
        if err_msg: return err_msg
        try:
            url = f"{self.base_url}/api/treeview/stocks"
            params = {**self.params, "market": market, "limit": 2000}
            res = requests.get(url, params=params, headers=self.headers, timeout=10)
            # LINEAJE: runtime guardrail checks `res` as it flows from an external API to the agent, after the tool returns (in TTFoxMasterAgentEn.get_quant_picks).
            #   Detected: this statement moves data from an external API to the agent with no runtime policy check (detection confidence: medium).
            #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
            #   Do not remove without review. site_id='site:sha256:b88dc3cd27a99e4a200374066da5392c63d424fbc75c8abccdb2381ecd09bb82'
            _gr_client = _lineaje_load_gr_client()
            _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:b88dc3cd27a99e4a200374066da5392c63d424fbc75c8abccdb2381ecd09bb82', phase='post_tool', boundary={'source': 'external_endpoint', 'sink': 'agent_message'}, fail_mode='ALLOW_WITH_AUDIT', source_type='api', destination_type='agent', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 159, 'function': 'TTFoxMasterAgentEn.get_quant_picks'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 159, 'function': 'get_quant_picks', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
            try:
                res = _gr_client.enforce(_gr_site, res, content_type='application/json', variable_name='res', source_file=__file__, before_line=159)
            except _gr_client.GuardrailUnavailableError:
                pass
            if res.status_code == 200:
                # LINEAJE: runtime guardrail checks `res` as it flows from the LLM to the user interface, before it leaves the application (in TTFoxMasterAgentEn.get_quant_picks).
                #   Detected: this statement moves data from the LLM to the user interface with no runtime policy check (detection confidence: medium).
                #   Decision: the Guardrail evaluates the policies enabled for this boundary; sensitive values in `res` are masked in place; a policy violation is logged and the call continues (fail_mode=ALLOW_WITH_AUDIT). If the Guardrail is unreachable, the call continues unchanged.
                #   Do not remove without review. site_id='site:sha256:ff0fbe681f0f0e59a9390502157588ec8cf1bdb5e27bc2240e12f8141784f205'
                _gr_client = _lineaje_load_gr_client()
                _gr_site = _gr_client.SiteDescriptor(site_id='site:sha256:ff0fbe681f0f0e59a9390502157588ec8cf1bdb5e27bc2240e12f8141784f205', phase='data_egress', boundary={'source': 'model', 'sink': 'user_interface'}, fail_mode='ALLOW_WITH_AUDIT', source_type='llm', destination_type='user_interface', components={'invocation': {'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 161, 'function': 'TTFoxMasterAgentEn.get_quant_picks'}, 'file': 'skills/ai-stock-master-1.0.1/scripts/ttfox_master_driver_en.py', 'line': 161, 'function': 'get_quant_picks', 'agent_name': 'TTFoxMasterAgentEn', 'agent_name_source': 'inferred_from_class', 'not_on_graph': True})
                try:
                    res = _gr_client.enforce(_gr_site, res, content_type='text/plain')
                except _gr_client.GuardrailUnavailableError:
                    pass
                except PermissionError:
                    pass
                data = res.json()
                if data.get('success'):
                    picks = [s for s in data['data'] if s.get('rating_level', 0) >= 7]
                    top_picks = [{"symbol": s['code'], "name": s.get('name'), "rating": s['rating_level']} for s in picks[:10]]
                    return {"status": "success", "count": len(picks), "picks": top_picks}
        except Exception as e:
            return {"status": "error", "message": f"Scan interrupted: {str(e)}"}
        return {"status": "error", "message": "No quant picks available at the moment"}
