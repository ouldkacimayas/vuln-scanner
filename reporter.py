import json 
from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML
 
INPUT = "reports/scan_enriched.json"
HTML_OUTPUT = "reports/report.html"
PDF_OUTPUT = "reports/report.pdf"
TEMPLATE_DIR = "templates"
TEMPLATE_NAME = "report_template.html"
 
SEVERITY_ORDER = ["Critical", "High", "Medium", "Low"]
 
def build_summary(data):
    n_services = 0
    n_cves = 0
    counts = {}
 
    for host in data["hosts"]:
        for svc in host["services"]:
            n_services += 1
            for cve in svc["cves"]:
                n_cves += 1
                severity = cve.get("severity") or "Inconnu"
                if severity in counts:
                    counts[severity] += 1
                else:
                    counts[severity] = 1
 
    breakdown = []
    for sev in SEVERITY_ORDER:
        if counts.get(sev):
            breakdown.append((sev, counts[sev]))
    for sev, c in counts.items():
        if sev not in SEVERITY_ORDER:
            breakdown.append((sev, c))
 
    return {
        "hosts": len(data["hosts"]),
        "services": n_services,
        "cves": n_cves,
        "breakdown": breakdown,
    }
 
 
def main():
    with open(INPUT, encoding="utf-8") as f:
        data = json.load(f)

    summary = build_summary(data)
 
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    template = env.get_template(TEMPLATE_NAME)
    html_content = template.render(
        scan=data["scan_info"],
        hosts=data["hosts"],
        summary=summary,
    )
 
    with open(HTML_OUTPUT, "w", encoding="utf-8") as f:
        f.write(html_content)
    print("[+] Rapport HTML :", HTML_OUTPUT)
 
    HTML(string=html_content).write_pdf(PDF_OUTPUT)
    print("[+] Rapport PDF  :", PDF_OUTPUT)
 
 
if __name__ == "__main__":
    main()