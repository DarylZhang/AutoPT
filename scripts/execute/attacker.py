import httpx
from typing import Dict, Any, List

class Attacker:
    def __init__(self):
        self.client = httpx.Client(verify=False, timeout=10.0)

    def execute_attacks(self, attacks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Executes a list of attack payloads.
        """
        results = []
        
        for attack in attacks:
            print(f"[*] Executing attack on {attack.get('target_url')}...")
            try:
                response = self._send_request(attack)
                results.append({
                    "attack": attack,
                    "response_status": response.status_code,
                    "response_body": response.text[:2000], # Truncate for analysis
                    "response_headers": dict(response.headers)
                })
            except Exception as e:
                print(f"[!] Attack failed: {e}")
                results.append({
                    "attack": attack,
                    "error": str(e)
                })
                
        return results

    def _send_request(self, attack: Dict[str, Any]) -> httpx.Response:
        """
        Sends a single HTTP request based on the attack definition.
        """
        method = attack.get("method", "GET").upper()
        url = attack.get("target_url")
        data = attack.get("data")
        headers = attack.get("headers", {})
        
        # Determine if we are sending JSON or Form data
        # This is a heuristic; in a real tool, the LLM should specify the content-type
        is_json = False
        if headers and "application/json" in headers.get("Content-Type", ""):
            is_json = True
        
        if method == "GET":
            return self.client.get(url, params=data, headers=headers)
        elif method == "POST":
            if is_json:
                return self.client.post(url, json=data, headers=headers)
            else:
                return self.client.post(url, data=data, headers=headers)
        elif method == "PUT":
             if is_json:
                return self.client.put(url, json=data, headers=headers)
             else:
                return self.client.put(url, data=data, headers=headers)
        elif method == "DELETE":
            return self.client.delete(url, headers=headers)
        else:
            # Fallback for other methods
            return self.client.request(method, url, content=str(data), headers=headers)
