from system_recon import system_info_part1, system_info_part2
from defense_enum import system_info_part3
from network_recon import system_info_part4
from credential_access import system_info_part5
from persistence_opportunities import system_info_part6
import json
import os
from datetime import datetime
import requests

print("=" * 60)
print("  PostEX - Post-Exploitation Recon Agent")
print("  For authorized security testing only.")
print("  Unauthorized use is illegal.")
print("=" * 60)
print()

RED_PROMPT = '''You are a Red Team operator. Analyze this Windows post-exploitation report.

Based on the data, provide:
1. **Privilege Escalation Vectors** — with specific tools (JuicyPotato, PrintSpoofer, Zerologon).
2. **Credential Access** — LSASS dump method, browser extraction, SAM hash extraction.
3. **Lateral Movement** — RDP targets, SMB shares, ARP neighbors.
4. **Defense Evasion** — which AV/EDR to bypass, Defender status, AppLocker gaps.
5. **Top 3 Attack Paths** — step-by-step, ranked by success probability.
6. **Recommended Tools** — specific EXE names and commands.

Report JSON:
'''

BLUE_PROMPT = '''You are a Blue Team / SOC analyst. Analyze this Windows system report.

Based on the data, provide:
1. **Critical Vulnerabilities** — missing patches (CVE IDs), exposed services, misconfigurations.
2. **Defense Gaps** — AV/EDR status, firewall rules, AppLocker, Defender exclusions.
3. **Credential Hygiene** — autologin enabled, saved passwords, browser databases, PowerShell history exposure.
4. **Network Exposure** — open ports, SMB shares, listening services, DNS cache anomalies.
5. **Persistence Risks** — startup programs, scheduled tasks, writable services.
6. **Recommended Fixes** — specific actions ranked by priority (CRITICAL -> HIGH -> MEDIUM).

Report JSON:
'''


def collect_all():
    report = {}
    report['system'] = system_info_part1()
    report['patches'] = system_info_part2()
    report['defense'] = system_info_part3()
    report['network'] = system_info_part4()
    report['credentials'] = system_info_part5()
    report['persistence'] = system_info_part6()
    report['metadata'] = {
        'hostname': report['system'].get('name', 'unknown'),
        'timestamp': datetime.now().isoformat(),
        'version': '1.0'
    }
    return report


def save_report(report, output_dir=None):
    hostname = report.get('metadata', {}).get('hostname', 'unknown')
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"recon_{hostname}_{date_str}.json"

    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        filepath = os.path.join(output_dir, filename)
    else:
        filepath = filename

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4, ensure_ascii=False)

    print(f"[+] Report saved: {filepath}")
    return filepath


def analyze_with_ai(report, api_key, mode, model):
    if mode == 'red':
        prompt = RED_PROMPT + json.dumps(report, indent=2, ensure_ascii=False)
    elif mode == 'blue':
        prompt = BLUE_PROMPT + json.dumps(report, indent=2, ensure_ascii=False)
    else:
        return None

    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json',
        'HTTP-Referer': 'https://github.com/nekipelov/postex',
        'X-Title': 'PostEX Recon Agent'
    }

    payload = {
        'model': model,
        'messages': [
            {'role': 'system', 'content': 'You are a cybersecurity expert.'},
            {'role': 'user', 'content': prompt}
        ],
        'temperature': 0.3,
        'max_tokens': 4000
    }

    try:
        response = requests.post(
            'https://openrouter.ai/api/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=90
        )
        if response.status_code == 200:
            data = response.json()
            return data['choices'][0]['message']['content']
        else:
            return f"[!] OpenRouter API error: {response.status_code} - {response.text}"
    except requests.exceptions.Timeout:
        return "[!] OpenRouter API request timed out."
    except Exception as e:
        return f"[!] Failed to connect: {e}"


def save_ai_analysis(analysis_text, mode, hostname):
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"analysis_{mode}_{hostname}_{date_str}.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(analysis_text)
    print(f"[+] {mode.upper()} analysis saved: {filename}")
    return filename


if __name__ == "__main__":
    print("[*] Collecting system data...")
    report = collect_all()
    json_path = save_report(report)
    print("[+] Done.\n")

    print("=" * 50)
    print("Select analysis mode:")
    print("  1 - Red Team (attack vectors)")
    print("  2 - Blue Team (defense gaps)")
    print("  3 - Both (Red + Blue)")
    print("  0 - Skip AI analysis, just save JSON")
    print("=" * 50)

    choice = input("Enter choice (0-3): ").strip()

    if choice in ('1', '2', '3'):
        print("\n[!] AI analysis sends system data to OpenRouter API.")
        print("[!] Use only on systems you own or have permission to test.")
        confirm = input("Continue? (y/n): ").strip().lower()
        if confirm != 'y':
            choice = '0'

    if choice in ('1', '2', '3'):
        api_key = input("Enter your OpenRouter API key: ").strip()

        if not api_key:
            print("[!] No API key provided. Skipping AI analysis.")
        else:
            print("\n[*] Default model: nvidia/nemotron-3-ultra-550b-a55b:free")
            custom_model = input("Enter model name or press Enter for default: ").strip()
            model = custom_model if custom_model else 'nvidia/nemotron-3-ultra-550b-a55b:free'

            hostname = report.get('metadata', {}).get('hostname', 'unknown')

            print(f"\n[*] Model: {model}")
            print("[*] Report is large, analysis may take 2-5 minutes. Please wait...")

            if choice in ('1', '3'):
                print(f"\n[*] Running Red Team analysis...")
                red_result = analyze_with_ai(report, api_key, 'red', model)
                print("\n" + "=" * 50)
                print(red_result)
                print("=" * 50)
                save_ai_analysis(red_result, 'red', hostname)

            if choice in ('2', '3'):
                print(f"\n[*] Running Blue Team analysis...")
                blue_result = analyze_with_ai(report, api_key, 'blue', model)
                print("\n" + "=" * 50)
                print(blue_result)
                print("=" * 50)
                save_ai_analysis(blue_result, 'blue', hostname)

    print("\n[+] All done.")