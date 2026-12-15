"""Revue documentaire indépendante des décisions de remédiation."""
import hashlib
import json
from collections import Counter

QUOTAS = {"Urgent": 4, "Élevée": 10, "Moyenne": 10, "Faible": 6}
LABELS = ("Confirmé", "Faux positif", "Indéterminé")


def identity(audit):
    payload = json.dumps([audit["date"], sorted(audit["rows"])])
    return hashlib.sha256(payload.encode()).hexdigest()


def sample(audit):
    def rank(key):
        return hashlib.sha256(("revue-1:" + key).encode()).digest()

    keys = sorted(audit["rows"], key=rank)
    selected = []
    for priority, limit in QUOTAS.items():
        group = [k for k in keys if audit["rows"][k][4] == priority]
        selected.extend(group[:limit])
    rest = [k for k in keys if k not in selected]
    return selected + rest[:30 - len(selected)]


def metrics(rows, total):
    counts = Counter(r["verdict"] for r in rows)
    vp, fp, unknown = (counts[k] for k in LABELS)
    reviewed = vp + fp + unknown

    def ratio(a, b):
        return round(100 * a / b, 2) if b else None

    return dict(vp=vp, fp=fp, unknown=unknown, reviewed=reviewed, total=total,
                coverage=ratio(reviewed, total), precision=ratio(vp, vp + fp),
                fdr=ratio(fp, vp + fp), uncertain=ratio(unknown, reviewed))


def review(db, request):
    if request.get("demo"):
        rows = [dict(key=f"SIM-{i+1:02}", label=f"Cas fictif {i+1}",
                     priority="Simulation", verdict=LABELS[0 if i < 21 else 1 if i < 27 else 2],
                     source="Démonstration", reason="Verdict fictif", stamp="")
                for i in range(30)]
        return dict(rows=rows, stats=metrics(rows, 292), demo=True)

    uid = request["uid"]
    audits = (json.loads(row[0]) for row in db.execute("SELECT body FROM audits"))
    audit = next((a for a in audits if identity(a) == uid), None)
    if audit is None:
        raise ValueError("Audit inconnu")
    keys = sample(audit)
    if "key" in request:
        key, verdict = request["key"], request["verdict"]
        reason, source = request["reason"].strip(), request["source"].strip()
        if (key not in keys or verdict not in LABELS or not reason or not source
                or max(len(reason), len(source)) > 1500):
            raise ValueError("Annotation non valide")
        db.execute("""INSERT INTO annotations VALUES (?,?,?,?,?,datetime('now'))""",
                   (uid, key, verdict, source, reason))
    saved = {k: (v, s, r, t) for k, v, s, r, t in db.execute(
        "SELECT k, verdict, source, reason, stamp FROM annotations WHERE uid=? ORDER BY rowid",
        (uid,))}
    rows = []
    for k in keys:
        ip, port, proto, cve, priority = audit["rows"][k][:5]
        verdict, source, reason, stamp = saved.get(k, ("", "", "", ""))
        rows.append(dict(key=k, label=f"{cve} · {ip}:{port}/{proto}", priority=priority,
                         verdict=verdict, source=source, reason=reason, stamp=stamp))
    return dict(rows=rows, stats=metrics(rows, len(audit["rows"])), demo=False,
                date=audit["date"], uid=uid)
