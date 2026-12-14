import argparse
import subprocess
import sys

SCAN_RESULT = "reports/scan_result.json"
SCAN_ENRICHED = "reports/scan_enriched.json"
SCAN_PRIORITIZED = "reports/scan_prioritized.json"
SCAN_EXPLOITS = "reports/scan_exploits.json"
SCAN_DIFF = "reports/scan_diff.json"


def run_step(title, command):
    print(f"\n{'=' * 60}")
    print(f"[>] {title}")
    print(f"{'=' * 60}")
    result = subprocess.run([sys.executable] + command)
    if result.returncode != 0:
        print(f"[!] Échec de l'étape : {title}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Scanner de vulnérabilités — orchestrateur de la chaîne complète"
    )
    parser.add_argument("-c", "--config", default="config.yaml",
                        help="Fichier de configuration du scan (défaut: config.yaml)")
    parser.add_argument("-k", "--api-key", default=None,
                        help="Clé API NVD (optionnelle, accélère l'enrichissement)")
    parser.add_argument("--diff", default=None, metavar="ANCIEN.json",
                        help="Compare le scan courant à un ancien rapport")
    args = parser.parse_args()

    run_step("Scan réseau (scanner.py)",
             ["scanner.py", "-c", args.config])

    enrich_cmd = ["enrichment.py", "-i", SCAN_RESULT, "-o", SCAN_ENRICHED]
    if args.api_key:
        enrich_cmd += ["-k", args.api_key]
    run_step("Enrichissement CVE (enrichment.py)", enrich_cmd)

    run_step("Priorisation EPSS/KEV (prioritize.py)",
             ["prioritize.py", "-i", SCAN_ENRICHED, "-o", SCAN_PRIORITIZED])

    run_step("Recherche d'exploits (exploits.py)",
             ["exploits.py", "-i", SCAN_PRIORITIZED, "-o", SCAN_EXPLOITS])

    run_step("Génération du rapport (reporter.py)",
             ["reporter.py"])

    if args.diff:
        run_step("Comparaison différentielle (diff.py)",
                 ["diff.py", args.diff, SCAN_EXPLOITS, "-o", SCAN_DIFF])

    print(f"\n{'=' * 60}")
    print("[+] Chaîne terminée.")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
