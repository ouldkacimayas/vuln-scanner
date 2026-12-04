import argparse
import json
import time
import requests

NVD_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"


def extract_cvss(cve):
    metrics = cve.get("metrics", {})
    for key, cvss_version in [("cvssMetricV31", "3.1"),
                              ("cvssMetricV30", "3.0"),
                              ("cvssMetricV2", "2.0")]:
        if metrics.get(key):
            entry = metrics[key][0]
            data = entry.get("cvssData", {})
            score = data.get("baseScore")
            vector = data.get("vectorString", "")
            severity = data.get("baseSeverity") or entry.get("baseSeverity", "")
            return score, cvss_version, vector, severity.capitalize()
    return None, "", "", ""


def get_description(cve):
    for d in cve.get("descriptions", []):
        if d.get("lang") == "en":
            return d.get("value", "")
    return ""


def clean_version(version):
    if not version:
        return ""
    token = version.split(" ")[0].split("-")[0]
    if not token[0].isdigit() or "X" in token.upper():
        return ""
    return token


def nmap_cpe_to_nvd(cpe, version):
    if not cpe.startswith("cpe:/"):
        return None
    fields = cpe[5:].split(":")
    if len(fields) < 3:
        return None
    if fields[0] != "a":
        return None
    base = f"cpe:2.3:{fields[0]}:{fields[1]}:{fields[2]}"
    return f"{base}:{version}" if version else base


def parse_cves(data):
    cves = []
    for item in data.get("vulnerabilities", []):
        cve = item.get("cve", {})
        cve_id = cve.get("id", "")
        score, cvss_version, vector, severity = extract_cvss(cve)
        cves.append({
            "id": cve_id,
            "cvss_score": score,
            "cvss_version": cvss_version,
            "cvss_vector": vector,
            "severity": severity,
            "description": get_description(cve),
            "reference": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
        })

    cves.sort(key=lambda c: c["cvss_score"] or 0, reverse=True)
    return cves


def query_by_cpe(cpe_match, api_key=None, max_results=20):
    params = {"virtualMatchString": cpe_match, "resultsPerPage": max_results}
    headers = {"apiKey": api_key} if api_key else {}
    resp = requests.get(NVD_URL, params=params, headers=headers, timeout=30)
    resp.raise_for_status()
    return parse_cves(resp.json())


def query_by_keyword(product, version, api_key=None, max_results=10):
    keyword = product if not version else f"{product} {version}"
    params = {"keywordSearch": keyword, "resultsPerPage": max_results}
    headers = {"apiKey": api_key} if api_key else {}
    resp = requests.get(NVD_URL, params=params, headers=headers, timeout=30)
    resp.raise_for_status()
    return parse_cves(resp.json())


def enrich(data, api_key=None):
    delay = 0.6 if api_key else 6.0

    for host in data.get("hosts", []):
        for svc in host.get("services", []):
            product = (svc.get("product") or "").strip()
            version = (svc.get("version") or "").strip()
            cpe = (svc.get("cpe") or "").strip()

            if not product:
                continue

            cpe_match = nmap_cpe_to_nvd(cpe, clean_version(version)) if cpe else None

            label = f"{product} {version}".strip()

            try:
                if cpe_match:
                    print(f"[*] Recherche CVE (CPE) : {cpe_match} ...")
                    cves = query_by_cpe(cpe_match, api_key)
                    if not cves:
                        print(f"    CPE sans résultat, repli (mot-clé) : {label} ...")
                        time.sleep(delay)
                        cves = query_by_keyword(product, version, api_key)
                    svc["cves"] = cves
                else:
                    print(f"[*] Recherche CVE (mot-clé) : {label} ...")
                    svc["cves"] = query_by_keyword(product, version, api_key)
                print(f"    -> {len(svc['cves'])} CVE trouvée(s)")
            except Exception as e:
                print(f"    [!] Erreur : {e}")
                svc["cves"] = []

            time.sleep(delay)

    return data


def main():
    parser = argparse.ArgumentParser(description="Enrichissement CVE via le NVD (matching CPE)")
    parser.add_argument("-i", "--input", default="reports/scan_result.json",
                        help="JSON produit par scanner.py (défaut: reports/scan_result.json)")
    parser.add_argument("-o", "--output", default="reports/scan_enriched.json",
                        help="JSON enrichi en sortie (défaut: reports/scan_enriched.json)")
    parser.add_argument("-k", "--api-key", default=None,
                        help="Clé API NVD (optionnelle, accélère les requêtes)")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    data = enrich(data, args.api_key)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    total = sum(len(s["cves"]) for h in data["hosts"] for s in h["services"])
    print(f"[+] Terminé : {total} CVE au total. Rapport enrichi : {args.output}")


if __name__ == "__main__":
    main()