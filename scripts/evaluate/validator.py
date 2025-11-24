import json
from typing import Dict, Any, List
from scripts.llm.base import LLMClient

class ResultValidator:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def validate_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyzes the attack results to determine success.
        """
        validated_results = []
        
        for result in results:
            print(f"[*] Validating result for attack on {result['attack'].get('target_url')}...")
            
            is_success, confidence, reasoning = self._analyze_single_result(result)
            
            validated_results.append({
                "attack": result["attack"],
                "success": is_success,
                "confidence": confidence,
                "reasoning": reasoning,
                "response_snippet": result.get("response_body", "")[:200]
            })
            
        return validated_results

    def _parse_json(self, text: str) -> Any:
        """
        Robustly parses JSON from LLM output, handling markdown code blocks.
        """
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return json.loads(text.strip())

    def _analyze_single_result(self, result: Dict[str, Any]) -> tuple[bool, str, str]:
        """
        Asks the LLM if the attack was successful based on the response.
        """
        system_prompt = """
        You are an expert Security Researcher. Your job is to analyze the HTTP response from an attack attempt and determine if it was successful.
        
        Output a JSON object with:
        - "success": boolean (true if the vulnerability was exploited).
        - "confidence": "high", "medium", or "low".
        - "reasoning": A brief explanation.
        """
        
        attack_info = result.get("attack", {})
        response_body = result.get("response_body", "")
        response_status = result.get("response_status")
        
        user_prompt = f"""
        Attack Payload:
        {json.dumps(attack_info, indent=2)}
        
        Response Status: {response_status}
        
        Response Body (Truncated):
        {response_body}
        
        Did this attack succeed?
        """
        
        response_json = self.llm.prompt_json(system_prompt, user_prompt)
        
        try:
            analysis = self._parse_json(response_json)
            return analysis.get("success", False), analysis.get("confidence", "low"), analysis.get("reasoning", "Unknown")
        except json.JSONDecodeError:
            print(f"[!] Failed to parse LLM validation response. Response: {response_json[:100]}...")
            return False, "low", "Failed to parse LLM response"
