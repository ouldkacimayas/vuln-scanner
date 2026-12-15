import argparse
import json
from datetime import datetime, timezone

PRIORITY_RANK = {"Urgent": 0, "Élevée": 1, "Moyenne": 2, "Faible": 3}


def load_report(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def index_cves(report):
    cves = {}
    services = {}
    for host in report.get("hosts", []):
        ip = host.get("ip", "")
        for svc in host.get("services", []):
            port = svc.get("port", "")
            key_svc = (ip, port)
            services[key_svc] = {
                "host": ip,
                "port": port,
                "protocol": svc.get("protocol", ""),
                "service": svc.get("service", ""),
                "product": svc.get("product", ""),
                "version": svc.get("version", ""),
            }
            for cve in svc.get("cves", []):
                key = (ip, port, cve.get("id", ""))
                cves[key] = {
                    "host": ip,
                    "port": port,
                    "service": svc.get("service", ""),
                    "id": cve.get("id", ""),
                    "cvss_score": cve.get("cvss_score"),
                    "severity": cve.get("severity", ""),
                    "priority": cve.get("priority", ""),
                    "kev": cve.get("kev", False),
                }
    return cves, services


def sort_cves(items):
    return sorted(
        items,
        key=lambda c: (
            PRIORITY_RANK.get(c.get("priority"), 9),
            -(c.get("cvss_score") or 0),
        ),
    )


def sort_services(items):
    return sorted(items, key=lambda s: (s["host"], s["port"]))


def compare(old, new):
    old_cves, old_services = index_cves(old)
    new_cves, new_services = index_cves(new)

    new_keys = set(new_cves) - set(old_cves)
    not_observed_keys = set(old_cves) - set(new_cves)
    common_keys = set(old_cves) & set(new_cves)

    opened_keys = set(new_services) - set(old_services)
    closed_keys = set(old_services) - set(new_services)

    new_list = sort_cves(new_cves[k] for k in new_keys)
    not_observed_list = sort_cves(old_cves[k] for k in not_observed_keys)
    opened_list = sort_services(new_services[k] for k in opened_keys)
    closed_list = sort_services(old_services[k] for k in closed_keys)

    diff = {
        "diff_info": {
            "date": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "old_scan_date": old.get("scan_info", {}).get("date", ""),
            "new_scan_date": new.get("scan_info", {}).get("date", ""),
        },
        "summary": {
            "new_cves": len(new_list),
            "not_observed_cves": len(not_observed_list),
            "unchanged_cves": len(common_keys),
            "opened_services": len(opened_list),
            "closed_services": len(closed_list),
        },
        "new_cves": new_list,
        "not_observed_cves": not_observed_list,
        "opened_services": opened_list,
        "closed_services": closed_list,
    }
    return diff


def save_json(diff, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(diff, f, indent=2, ensure_ascii=False)
    print(f"[+] Diff écrit dans : {path}")


def print_summary(diff):
    s = diff["summary"]
    print(f"[*] Ancien scan : {diff['diff_info']['old_scan_date']}")
    print(f"[*] Nouveau scan : {diff['diff_info']['new_scan_date']}")
    print(f"[+] Nouvelles CVE : {s['new_cves']}")
    print(f"[+] CVE non observées (correction à vérifier) : {s['not_observed_cves']}")
    print(f"[+] CVE inchangées : {s['unchanged_cves']}")
    print(f"[+] Services ouverts : {s['opened_services']}")
    print(f"[+] Services non observés : {s['closed_services']}")
    for c in diff["new_cves"][:10]:
        flag = " [KEV]" if c["kev"] else ""
        print(f"    + {c['host']}:{c['port']} {c['id']} ({c['priority']}){flag}")


def main():
    parser = argparse.ArgumentParser(
        description="Scanner de vulnérabilités — mode différentiel (comparaison de deux scans)"
    )
    parser.add_argument("old", help="rapport JSON de l'ancien scan")
    parser.add_argument("new", help="rapport JSON du nouveau scan")
    parser.add_argument("-o", "--output", default="reports/scan_diff.json")
    args = parser.parse_args()

    old = load_report(args.old)
    new = load_report(args.new)
    diff = compare(old, new)
    print_summary(diff)
    save_json(diff, args.output)


if __name__ == "__main__":
    main()
