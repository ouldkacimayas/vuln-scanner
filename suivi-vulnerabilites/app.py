import json, sqlite3, webbrowser, threading, secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from validation import identity, review

ROOT = Path(__file__).parent
TOKEN = secrets.token_hex(20)

def normalize(data):
    rows = {}
    for host in data['hosts']:
        for service in host['services']:
            for c in service['cves']:
                key = [host['ip'], str(service['port']), service.get('protocol','tcp'), c['id']]
                if not all(isinstance(x,str) and x for x in key):
                    raise ValueError()
                rows[json.dumps(key)] = key + [str(c.get('priority') or 'Inconnue'), c.get('cvss_score'), c.get('epss'), c.get('recommendation') or c.get('remediation'), str(service.get('product') or '')]
    return dict(date=str(data['scan_info']['date']), hosts=len(data['hosts']), rows=rows)

def save(db, route, data):
    if route == '/import':
        audit = normalize(data)
        for old, in db.execute('select body from audits'):
            prior=json.loads(old)
            if prior['date']==audit['date'] and {k:v[:5] for k,v in prior['rows'].items()}=={k:v[:5] for k,v in audit['rows'].items()}:
                for k,v in audit['rows'].items():
                    for i,value in enumerate(prior['rows'][k][5:8],5):
                        if v[i] is None:
                            v[i]=value
                db.execute('delete from audits where body=?',(old,))
                break
        db.execute('insert or ignore into audits values (?)',(json.dumps(audit,sort_keys=True),))
    elif route == '/edit':
        fields = data['fields']
        if not isinstance(fields, list) or len(fields) not in (4, 7, 9):
            raise ValueError()
        if fields[0] not in range(7) or not all(isinstance(v, str) for v in fields[1:]):
            raise ValueError()
        if fields[0] == 6 and (len(fields) != 9 or not all(v.strip() for v in fields[7:9])):
            raise ValueError("Source et justification requises")
        if fields[0] == 4 and not fields[6 if len(fields) >= 7 else 3].strip():
            raise ValueError("Justificatif manquant")
        db.execute('insert into changes values (?,?,datetime("now"))',(data['key'],json.dumps(data['fields'])))
    else:
        raise ValueError()

class Handler(BaseHTTPRequestHandler):
    def send(self,content,mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(content.encode())

    def do_GET(self):
        if self.path=='/':
            self.send((ROOT/'index.html').read_text().replace('/*STYLE*/',(ROOT/'style.css').read_text()).replace('/*HISTORY*/',(ROOT/'history.js').read_text()).replace('/*QUALITY*/',(ROOT/'validation_dashboard.js').read_text()).replace('/*ADVICE*/',(ROOT/'remediation.js').read_text()).replace('/*METRICS*/',(ROOT/'performance.js').read_text()).replace('TOKEN_HERE',TOKEN),'text/html')
        elif self.path=='/example':
            self.send(json.dumps(normalize(json.loads((ROOT.parent/'samples'/'scan_exploits_exemple.json').read_text()))))
        elif self.path=='/data':
            audits=[json.loads(a) for a, in db.execute('select body from audits')]
            for audit in audits:
                audit["uid"]=identity(audit)
            changes={}
            for key,fields,date in db.execute('select * from changes order by rowid'):
                changes.setdefault(key,[]).append([date,json.loads(fields)])
            self.send(json.dumps([sorted(audits,key=lambda a:a['date'],reverse=True),changes]))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.headers.get('X-Token')!=TOKEN:
            return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<=25000000:
                raise ValueError()
            data=json.loads(self.rfile.read(n))
            result={}
            with db:
                if self.path=='/quality':
                    result=review(db,data)
                else:
                    save(db,self.path,data)
            self.send(json.dumps(result))
        except (ValueError,TypeError,KeyError,AttributeError,RecursionError):
            self.send_error(400)

def init(path):
    conn=sqlite3.connect(path)
    conn.executescript('''create table if not exists audits(body text unique);
    create table if not exists annotations(uid text,k text,verdict text,source text,reason text,stamp text);
    create table if not exists changes(k text,fields text,stamp text);''')
    return conn

if __name__=='__main__':
    path=ROOT/'suivi.sqlite'
    if path.exists() and not (ROOT/'sauvegarde.sqlite').exists():
        with sqlite3.connect(path) as src, sqlite3.connect(ROOT/'sauvegarde.sqlite') as dst:
            src.backup(dst)
    db=init(path)
    report=ROOT.parent/'reports'/'scan_exploits.json'
    if report.is_file():
        try:
            with db:
                save(db,'/import',json.loads(report.read_text(encoding='utf-8')))
        except (OSError,ValueError,TypeError,KeyError,AttributeError) as err:
            print('Rapport ignoré :',err)
    if not db.execute('select count(*) from audits').fetchone()[0]:
        with db:
            save(db,'/import',json.loads((ROOT.parent/'samples'/'scan_exploits_exemple.json').read_text()))
    import errno
    try:
        server=HTTPServer(('127.0.0.1',8765),Handler)
    except OSError as exc:
        if exc.errno != errno.EADDRINUSE:
            raise
        server=HTTPServer(('127.0.0.1',0),Handler)
    url=f'http://127.0.0.1:{server.server_port}'
    print(url,flush=True)
    threading.Timer(.6,webbrowser.open,args=[url]).start()
    server.serve_forever()
