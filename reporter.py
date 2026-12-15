import json
from collections import Counter

from jinja2 import Environment, FileSystemLoader


INPUT = "reports/scan_exploits.json"
HTML_OUTPUT = "reports/report.html"
PDF_OUTPUT = "reports/report.pdf"
TEMPLATE_DIR = "templates"
TEMPLATE_NAME = "report_template.html"

SEVERITY_ORDER = ["Critical", "High", "Medium", "Low"]
PRIORITY_ORDER = ["Urgent", "Élevée", "Moyenne", "Faible"]


def to_chart(breakdown):
    if not breakdown:
        return []
    maximum = max(count for _, count in breakdown) or 1
    return [(label, count, round(count / maximum * 100)) for label, count in breakdown]


def build_summary(data):
    distinct = set()
    referenced = set()
    n_services = 0
    n_cves = 0
    sev_counts = Counter()
    prio_counts = Counter()
    kev_count = 0
    exploit_count = 0

    for host in data["hosts"]:
        for svc in host["services"]:
            n_services += 1
            for cve in svc["cves"]:
                n_cves += 1
                if cve.get("id"):
                    distinct.add(cve["id"])
                    if cve.get("exploits"):
                        referenced.add(cve["id"])
                sev_counts[cve.get("severity") or "Inconnu"] += 1
                prio_counts[cve.get("priority") if cve.get("priority") in PRIORITY_ORDER else "À qualifier"] += 1
                if cve.get("kev"):
                    kev_count += 1
                if cve.get("exploits"):
                    exploit_count += 1

    sev_breakdown = []
    for sev in SEVERITY_ORDER:
        if sev_counts.get(sev):
            sev_breakdown.append((sev, sev_counts[sev]))
    for sev, c in sev_counts.items():
        if sev not in SEVERITY_ORDER:
            sev_breakdown.append((sev, c))

    prio_breakdown = [(p, prio_counts[p]) for p in PRIORITY_ORDER + ["À qualifier"] if prio_counts.get(p)]

    return {
        "hosts": len(data["hosts"]),
        "services": n_services,
        "cves": n_cves,
        "distinct": len(distinct),
        "referenced": len(referenced),
        "urgent": prio_counts["Urgent"],
        "unknown": prio_counts["À qualifier"],
        "prio_chart": to_chart(prio_breakdown),
        "sev_chart": to_chart(sev_breakdown),
        "kev_count": kev_count,
        "exploit_count": exploit_count,
    }


def main():
    from weasyprint import HTML

    with open(INPUT, encoding="utf-8") as f:
        data = json.load(f)

    summary = build_summary(data)

    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR), autoescape=True)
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
