import subprocess,os,re,sys,time
KEY=os.environ.get('RTMP_KEY','');FILE=sys.argv[1];DUR=float(sys.argv[2]);base=float(sys.argv[3]) if len(sys.argv)>3 else 0
# per-run broadcast: RTMP_URL comes from tools/yt_broadcast.py; the channel's persistent key is the fallback
URL=os.environ.get('RTMP_URL') or ('rtmps://a.rtmps.youtube.com:443/live2/'+KEY)
print('ingest: per-run broadcast' if os.environ.get('RTMP_URL') else 'ingest: persistent channel key', flush=True)
VF="[0:v]split[a][b];[b]crop=1280:58:0:662,boxblur=25:5:12:5[bb];[a][bb]overlay=0:662,format=yuv420p"
def run(b):
    open('prog.txt','w').close()
    p=subprocess.Popen(['ffmpeg','-nostats','-loglevel','error','-progress','prog.txt','-re','-ss',str(b),'-i',FILE,'-filter_complex',VF,'-c:v','libx264','-preset','veryfast','-b:v','2500k','-maxrate','2800k','-bufsize','5600k','-g','60','-keyint_min','60','-sc_threshold','0','-c:a','aac','-b:a','128k','-ar','44100','-f','flv',URL])
    last=(0,time.time());pos=b
    while p.poll() is None:
        time.sleep(3)
        t=open('prog.txt').read()
        m=re.findall(r'out_time_us=(\d+)',t)
        if m:
            v=int(m[-1])
            if v!=last[0]:last=(v,time.time());pos=b+v/1e6
        if time.time()-last[1]>12:
            print('stall, killing',flush=True);p.kill();break
    p.wait();return pos,p.returncode
n=0
while True:
    pos,rc=run(base);print(time.strftime('%H:%M:%S'),'ffmpeg exit',rc,'pos',int(pos),flush=True)
    if (rc==0 and pos>=DUR-10) or pos>=DUR-3 or n>200:break
    n+=1;base=max(0,pos-2);time.sleep(2)
