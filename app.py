"""Local-only learning server. Python 3.10+; no third-party dependencies."""
import argparse, json, math, sqlite3, threading, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
BASE=Path(__file__).resolve().parent
COURSE=json.loads((BASE/'content/course.json').read_text(encoding='utf-8'))
LESSONS={x['id']:x for x in COURSE['lessons']}
DB=BASE/'data/progress.sqlite3'

def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(DB,timeout=10)
    con.row_factory=sqlite3.Row
    con.execute('CREATE TABLE IF NOT EXISTS progress (id TEXT PRIMARY KEY, step INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0, done INTEGER NOT NULL DEFAULT 0, notes TEXT NOT NULL DEFAULT \'\', checks TEXT NOT NULL DEFAULT \'[]\', updated TEXT DEFAULT CURRENT_TIMESTAMP)')
    con.execute('CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, lesson TEXT, question INTEGER, correct INTEGER, created TEXT DEFAULT CURRENT_TIMESTAMP)')
    return con

def state(con):
    return {r['id']:dict(step=r['step'],attempts=r['attempts'],done=bool(r['done']),notes=r['notes'],checks=json.loads(r['checks']),updated=r['updated']) for r in con.execute('SELECT * FROM progress')}

def public_course():
    return {'levels':COURSE['levels'],'lessons':[{**l,'questions':[{k:v for k,v in q.items() if k not in ('answer','explanation','tolerance')} for q in l['questions']]} for l in COURSE['lessons']]}

def ensure(con, lid):
    con.execute('INSERT OR IGNORE INTO progress(id) VALUES(?)',(lid,))
    return con.execute('SELECT * FROM progress WHERE id=?',(lid,)).fetchone()

def unlocked(con,lid):
    ids=list(LESSONS); index=ids.index(lid)
    if index==0: return True
    row=con.execute('SELECT done FROM progress WHERE id=?',(ids[index-1],)).fetchone()
    return bool(row and row['done'])

def process(con, route, data):
    lid=data.get('id')
    if lid not in LESSONS: raise ValueError('ไม่พบบทเรียน')
    if not unlocked(con,lid): raise ValueError('เรียนบทก่อนหน้าให้ครบก่อน')
    lesson=LESSONS[lid]; row=ensure(con,lid)
    if route=='/api/answer':
        i=data.get('index'); value=data.get('value')
        if type(i) is not int or i!=row['step'] or i>=len(lesson['questions']): raise ValueError('คำถามไม่ตรงกับขั้นปัจจุบัน กรุณาโหลดใหม่')
        q=lesson['questions'][i]
        if q['type']=='choice':
            if type(value) is not int or not 0<=value<len(q['options']): raise ValueError('กรุณาเลือกคำตอบ')
            correct=value==q['answer']
        else:
            try: n=float(value)
            except (ValueError,TypeError): raise ValueError('กรุณากรอกตัวเลข')
            if not math.isfinite(n): raise ValueError('กรุณากรอกตัวเลขที่มีค่าจำกัด')
            correct=abs(n-q['answer'])<=q['tolerance']
        con.execute('INSERT INTO attempts(lesson,question,correct) VALUES(?,?,?)',(lid,i,int(correct)))
        con.execute('UPDATE progress SET step=step+?, attempts=attempts+1,updated=CURRENT_TIMESTAMP WHERE id=?',(int(correct),lid))
        return {'correct':correct,'feedback':q['explanation'] if correct else 'ยังไม่ถูก ลองทบทวนสูตรและตัวอย่างด้านบน ตรวจหน่วย แล้วตอบใหม่','state':state(con)}
    if route in ('/api/save','/api/finish'):
        notes=data.get('notes',''); checks=data.get('checks',[])
        if not isinstance(notes,str) or len(notes)>20000 or not isinstance(checks,list) or any(type(c) is not bool for c in checks) or len(checks)!=len(lesson['lab']): raise ValueError('ข้อมูล Lab ไม่ถูกต้อง')
        if route=='/api/finish' and (row['step']!=len(lesson['questions']) or not all(checks) or len(notes.strip())<10): raise ValueError('ตอบคำถามครบ ทำ Lab ทุกขั้น และบันทึกหลักฐานอย่างน้อย 10 ตัวอักษร')
        if row['done'] and (not all(checks) or len(notes.strip())<10): raise ValueError('บทที่ผ่านแล้วต้องคงหลักฐานและรายการ Lab ไว้')
        con.execute('UPDATE progress SET notes=?,checks=?,done=?,updated=CURRENT_TIMESTAMP WHERE id=?',(notes,json.dumps(checks),int(row['done'] or route=='/api/finish'),lid))
        return {'state':state(con)}
    raise ValueError('ไม่พบ endpoint')

class Handler(BaseHTTPRequestHandler):
    def send(self, obj, status=200):
        raw=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=='/api/course': return self.send(public_course())
        if path in ('/api/state','/api/export'):
            with connect() as con:
                s=state(con)
                return self.send(s if path=='/api/state' else {'schema':1,'progress':s,'attempt_history':[dict(r) for r in con.execute('SELECT * FROM attempts ORDER BY id')]})
        files={'/':('index.html','text/html; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/app.js':('app.js','application/javascript; charset=utf-8')}
        if path not in files: return self.send({'error':'Not found'},404)
        name,mime=files[path]; raw=(BASE/'static'/name).read_bytes(); self.send_response(200); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_POST(self):
        route=urlsplit(self.path).path
        # Reject cross-origin form submissions; the local UI sends JSON.
        if self.headers.get('Content-Type','').split(';')[0]!='application/json': return self.send({'error':'JSON required'},415)
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=100000: raise ValueError('ขนาดข้อมูลไม่ถูกต้อง')
            data=json.loads(self.rfile.read(size));
            if not isinstance(data,dict): raise ValueError('ข้อมูลไม่ถูกต้อง')
            with connect() as con:
                con.execute('BEGIN IMMEDIATE'); result=process(con,route,data)
            return self.send(result)
        except (ValueError,TypeError,KeyError) as exc: return self.send({'error':str(exc)},400)
        except sqlite3.Error: return self.send({'error':'ฐานข้อมูลไม่พร้อม กรุณาลองใหม่'},500)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=8765); p.add_argument('--no-browser',action='store_true'); args=p.parse_args()
    with connect(): pass
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler); url=f'http://127.0.0.1:{args.port}'
    print(f'Electrical & Electronics Academy: {url}\nCtrl+C to stop')
    if not args.no_browser: threading.Timer(.6,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
if __name__=='__main__': main()
