import argparse
import json
import time
import requests

EPSS_URL = "https://api.first.org/data/v1/epss"
KEV_URL = "https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json"

PRIORITY_RANK = {"Urgent": 0, "Élevée": 1, "Moyenne": 2, "Faible": 3}


def load_kev():
    resp = requests.get(KEV_URL, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return {v["cveID"] for v in data.get("vulnerabilities", [])}


def collect_cve_ids(data):
    ids = set()
    for host in data.get("hosts", []):
        for svc in host.get("services", []):
            for cve in svc.get("cves", []):
                if cve.get("id"):
                    ids.add(cve["id"])
    return sorted(ids)


def fetch_epss(cve_ids, batch_size=100):
    scores = {}
    for i in range(0, len(cve_ids), batch_size):
        batch = cve_ids[i:i + batch_size]
        params = {"cve": ",".join(batch)}
        resp = requests.get(EPSS_URL, params=params, timeout=60)
        resp.raise_for_status()
        for row in resp.json().get("data", []):
            scores[row["cve"]] = {
                "epss": float(row.get("epss", 0)),
                "percentile": float(row.get("percentile", 0)),
            }
        time.sleep(1)
    return scores


def priority_level(cvss, epss, kev):
    if kev:
        return "Urgent"
    if (cvss is not None and cvss >= 9) or epss >= 0.5:
        return "Élevée"
    if (cvss is not None and cvss >= 7) or epss >= 0.1:
        return "Moyenne"
    return "Faible"


def prioritize(data, kev_set, epss_scores):
    for host in data.get("hosts", []):
        for svc in host.get("services", []):
            for cve in svc.get("cves", []):
                cve_id = cve.get("id", "")
                info = epss_scores.get(cve_id, {})
                epss = info.get("epss", 0.0)
                cve["epss"] = epss
                cve["epss_percentile"] = info.get("percentile", 0.0)
                cve["kev"] = cve_id in kev_set
                cve["priority"] = priority_level(cve.get("cvss_score"), epss, cve["kev"])
            svc["cves"].sort(key=lambda c: (
                PRIORITY_RANK[c["priority"]],
                -(c.get("epss") or 0),
                -(c.get("cvss_score") or 0),
            ))
    return data


def main():
    parser = argparse.ArgumentParser(description="Priorisation des CVE (CISA KEV + EPSS)")
    parser.add_argument("-i", "--input", default="reports/scan_enriched.json",
                        help="JSON enrichi produit par enrichment.py")
    parser.add_argument("-o", "--output", default="reports/scan_prioritized.json",
                        help="JSON priorisé en sortie")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("[*] Téléchargement du catalogue CISA KEV ...")
    kev_set = load_kev()
    print(f"    -> {len(kev_set)} CVE connues comme exploitées")

    cve_ids = collect_cve_ids(data)
    print(f"[*] Récupération des scores EPSS pour {len(cve_ids)} CVE ...")
    epss_scores = fetch_epss(cve_ids)

    data = prioritize(data, kev_set, epss_scores)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    urgent = sum(1 for h in data["hosts"] for s in h["services"]
                 for c in s["cves"] if c["priority"] == "Urgent")
    print(f"[+] Terminé : {urgent} CVE en priorité Urgent. Fichier : {args.output}")


if __name__ == "__main__":
    main()
