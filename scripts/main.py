import argparse
import json
import os
from scripts.llm.factory import LLMFactory
from scripts.scan.crawler import SmartScanner
from scripts.analyze.reasoning import VulnerabilityAnalyzer
from scripts.execute.attacker import Attacker
from scripts.evaluate.validator import ResultValidator

def main():
    parser = argparse.ArgumentParser(description="AutoPTPipeline: LLM-Augmented Web Penetration Testing")
    parser.add_argument("url", help="Target URL to scan")
    parser.add_argument("--api-key", help="OpenAI API Key (optional, can use env var)", default=None)
    parser.add_argument("--provider", help="LLM Provider (openai, lmstudio)", default="lmstudio")
    parser.add_argument("--model", help="LLM Model Name", default=None)
    parser.add_argument("--base-url", help="LLM Base URL (for lmstudio)", default=None)
    args = parser.parse_args()

    print(f"[*] Starting AutoPTPipeline on {args.url}")
    print(f"[*] Using LLM Provider: {args.provider}")

    # 1. Initialize Modules
    # Prepare kwargs for factory
    factory_kwargs = {}
    if args.api_key: factory_kwargs["api_key"] = args.api_key
    if args.model: factory_kwargs["model"] = args.model
    if args.base_url: factory_kwargs["base_url"] = args.base_url

    llm_client = LLMFactory.create_client(provider=args.provider, **factory_kwargs)
    scanner = SmartScanner()
    analyzer = VulnerabilityAnalyzer(llm_client)
    attacker = Attacker()
    validator = ResultValidator(llm_client)

    # 2. Smart Scanning
    print("\n=== PHASE 1: SMART SCANNING ===")
    scan_data = scanner.scan(args.url)
    print(f"[+] Found {len(scan_data['dom'])} DOM elements and {len(scan_data['apis'])} API endpoints.")

    # 3. Vulnerability Discovery
    print("\n=== PHASE 2: VULNERABILITY DISCOVERY ===")
    hypotheses = analyzer.analyze(scan_data)
    print(f"[+] Generated {len(hypotheses)} vulnerability hypotheses.")
    for h in hypotheses:
        print(f"    - [{h.get('confidence')}] {h.get('type')} on {h.get('target')} ({h.get('reasoning')})")

    if not hypotheses:
        print("[!] No vulnerabilities found. Exiting.")
        return

    # 4. Payload Generation
    print("\n=== PHASE 3: PAYLOAD GENERATION ===")
    attacks = analyzer.generate_payloads(hypotheses, args.url)
    print(f"[+] Generated {len(attacks)} attack payloads.")

    # 5. Execution
    print("\n=== PHASE 4: EXECUTION ===")
    results = attacker.execute_attacks(attacks)
    print(f"[+] Executed {len(results)} attacks.")

    # 6. Semantic Evaluation
    print("\n=== PHASE 5: EVALUATION ===")
    validated_results = validator.validate_results(results)
    
    print("\n=== FINAL REPORT ===")
    success_count = 0
    for res in validated_results:
        if res['success']:
            success_count += 1
            print(f"[VULNERABLE] {res['attack'].get('target_url')} - {res['reasoning']}")
            print(f"    Payload: {res['attack'].get('payload')}")
        else:
            print(f"[SAFE] {res['attack'].get('target_url')} - {res['reasoning']}")

    print(f"\n[+] Audit Complete. Found {success_count} confirmed vulnerabilities.")

if __name__ == "__main__":
    main()
