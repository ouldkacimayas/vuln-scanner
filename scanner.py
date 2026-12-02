import argparse
import json
import os
from datetime import datetime, timezone
import yaml
import nmap

SCANNER_VERSION = "0.3.0"


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_scan(targets, options):
    nm = nmap.PortScanner()
    hosts = " ".join(targets)
    print(f"[*] Scan de : {hosts}")
    print(f"[*] Options : {options}")
    nm.scan(hosts=hosts, arguments=options)
    return nm


def build_report(nm, targets, options):
    version_tuple = nm.nmap_version()
    nmap_version = ".".join(str(n) for n in version_tuple)

    report = {
        "scan_info": {
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "scanner_version": SCANNER_VERSION,
            "nmap_version": nmap_version,
            "targets": targets,
            "scan_options": options,
        },
        "hosts": [],
    }

    for host in nm.all_hosts():
        host_entry = {
            "ip": host,
            "hostname": nm[host].hostname(),
            "state": nm[host].state(),
            "services": [],
        }

        for proto in nm[host].all_protocols():
            for port in sorted(nm[host][proto].keys()):
                svc = nm[host][proto][port]
                host_entry["services"].append({
                    "port": port,
                    "protocol": proto,
                    "state": svc.get("state", ""),
                    "service": svc.get("name", ""),
                    "product": svc.get("product", ""),
                    "version": svc.get("version", ""),
                    "cpe": svc.get("cpe", ""),
                    "cves": [],
                })

        report["hosts"].append(host_entry)

    return report


def save_json(data, path):
    output_dir = os.path.dirname(path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"[+] Rapport écrit dans : {path}")


def main():
    parser = argparse.ArgumentParser(description="Scanner de vulnérabilités — module de scan")
    parser.add_argument("-c", "--config", default="config.yaml",
                        help="Chemin du fichier de configuration (défaut: config.yaml)")
    args = parser.parse_args()

    config = load_config(args.config)
    targets = config["targets"]
    options = config.get("scan_options", "-sV")
    output = config.get("output", "reports/scan_result.json")

    nm = run_scan(targets, options)
    report = build_report(nm, targets, options)
    save_json(report, output)

    n_hosts = len(report["hosts"])
    n_services = sum(len(h["services"]) for h in report["hosts"])
    print(f"[+] Terminé : {n_hosts} hôte(s), {n_services} service(s) détecté(s).")


if __name__ == "__main__":
    main()