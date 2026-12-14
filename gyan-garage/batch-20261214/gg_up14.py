import json,sys,time,os,http.client,urllib.request,urllib.parse
from pathlib import Path
V=Path('/home/sandbox/.vault'); A=next(V.glob('gcp-jatinbots-uploader-*')); R=next(V.glob('youtube-gyan-garage-oauth-*'))
read=lambda p:p.read_text().strip()
ROOT=Path('/tmp/gg14')
def token():
    d=urllib.parse.urlencode({'grant_type':'refresh_token','client_id':read(A/'username'),'client_secret':read(A/'password'),'refresh_token':read(R/'password')}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token',data=d),timeout=15))['access_token']
def state(slug):
    p=ROOT/(slug+'.up.json')
    return json.loads(p.read_text()) if p.exists() else None
def save(slug,st): (ROOT/(slug+'.up.json')).write_text(json.dumps(st,indent=1))
def entry(slug):
    for q in json.loads((ROOT/'upload.json').read_text()):
        if q['slug']==slug: return q
    raise SystemExit('no entry '+slug)
def start(slug):
    q=entry(slug); size=os.path.getsize(q['file'])
    body=json.dumps({'snippet':{'title':q['title'],'description':q['desc'],'categoryId':'27','defaultLanguage':'hi','defaultAudioLanguage':'hi'},
                     'status':{'privacyStatus':'unlisted','selfDeclaredMadeForKids':False}}).encode()
    req=urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',data=body,
        headers={'Authorization':'Bearer '+token(),'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Length':str(size),'X-Upload-Content-Type':'video/mp4'})
    r=urllib.request.urlopen(req,timeout=30)
    uri=r.headers['Location']
    save(slug,{'uri':uri,'size':size,'offset':0,'id':None,'done':False})
    print(slug,'session',uri[:60],'size',size)
def pump(slug,budget=95,chunk=8*1024*1024):
    st=state(slug)
    if not st: raise SystemExit('no session; run start')
    if st.get('done'): print(slug,'already done',st['id']); return
    f=open(entry(slug)['file'],'rb'); size=st['size']; deadline=time.monotonic()+budget; tok=token()
    u=urllib.parse.urlparse(st['uri'])
    while st['offset']<size and time.monotonic()<deadline:
        start_off=st['offset']; n=min(chunk,size-start_off)
        f.seek(start_off); data=f.read(n)
        conn=http.client.HTTPSConnection(u.netloc,timeout=60)
        conn.putrequest('PUT',u.path+('?'+u.query if u.query else ''))
        conn.putheader('Authorization','Bearer '+tok)
        conn.putheader('Content-Length',str(len(data)))
        conn.putheader('Content-Range',f'bytes {start_off}-{start_off+len(data)-1}/{size}')
        conn.endheaders(data)
        r=conn.getresponse(); body=r.read(); conn.close()
        if r.status in (200,201):
            j=json.loads(body); st['id']=j['id']; st['done']=True; st['offset']=size; save(slug,st)
            print(slug,'DONE id',j['id'],'status',j.get('status',{}).get('uploadStatus')); return
        if r.status==308:
            rng=r.getheader('Range')
            st['offset']=int(rng.split('-')[1])+1 if rng else start_off+len(data)
            save(slug,st)
        elif r.status in (400,403,404,500,503):
            txt=body.decode('utf-8','replace')[:600]
            print(slug,'ERR',r.status,txt)
            save(slug,st)
            Path('/tmp/gg14/STOP').write_text(f'{slug} {r.status} {txt}')
            return
        else:
            print(slug,'unexpected',r.status,body[:300]); save(slug,st); return
    print(slug,'progress',st['offset'],'/',size,f"{100*st['offset']/size:.1f}%")
def status(slug):
    st=state(slug)
    if not st: raise SystemExit('no session')
    u=urllib.parse.urlparse(st['uri'])
    conn=http.client.HTTPSConnection(u.netloc,timeout=30)
    conn.putrequest('PUT',u.path+('?'+u.query if u.query else ''))
    conn.putheader('Authorization','Bearer '+token())
    conn.putheader('Content-Length','0'); conn.putheader('Content-Range',f'bytes */{st["size"]}')
    conn.endheaders(); r=conn.getresponse(); b=r.read(); conn.close()
    print(slug,'http',r.status,'range',r.getheader('Range'),b[:200])
cmd=sys.argv[1]; slug=sys.argv[2]
if cmd=='start': start(slug)
elif cmd=='pump': pump(slug,int(sys.argv[3]) if len(sys.argv)>3 else 95)
elif cmd=='status': status(slug)
else: raise SystemExit('start|pump|status')
