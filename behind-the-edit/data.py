"""Reads the finished recap project and turns it into the data that drives the animation (work/bte/project.json and tracks.npz).
Nothing in the recap is changed: its files are only read. Every clip, cut, speed, transition, title and sound on screen comes from here."""
import os,sys,re,json,html
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));RC=os.path.join(HERE,'..','recap');WK=os.path.join(HERE,'..','work');OUT=os.path.join(WK,'bte');sys.path.insert(0,RC)
os.makedirs(OUT,exist_ok=True)
import edl
from edl import b,DUR
SR=48000

# short, plain event names for the clips (no dates, no names of other people)
GROUP=[('h_','Royal forum'),('a1_','Royal forum'),('a2_ask','Dr Azren'),('a2_top','Top 10 list'),('a2_','PBAKL'),('a3_','Astro Gempak'),('a4_speak','RESET'),('a4_sp','Studio'),('a4_','TV Al-Hijrah'),
       ('p_back','TV Al-Hijrah'),('p_meet','Young reader'),('a6_step','Astro Awani'),('a6_reach','TKC'),('a6_ask','Fail Mahkamah'),('a6_sign','SMIT Putrajaya'),('a6_talk','School talk'),('a6_go','NGO Empati'),('a6_kurta','Photo'),('a6_wide','MBPJ Warga Emas'),('end','End card')]
SHORT={'KEMENTERIAN PENDIDIKAN TINGGI':'KPT','GERMAN-MALAYSIAN INSTITUTE':'GMI','UNIVERSITI ISLAM SELANGOR':'UIS','KOLEJ VOKASIONAL KAJANG':'KV Kajang','KOLEJ TUNKU KURSHIAH':'TKC','PEJABAT KADI DAERAH MUAR':'Pejabat Kadi Muar','LEPAK DAN LUAH NGO EMPATI':'NGO Empati',
       'SMK ALAM MEGAH':'SMK Alam Megah','SK SEMENYIH':'SK Semenyih','POSCO MALAYSIA':'POSCO','MALAYSIA AIRPORTS':'Malaysia Airports','UTHM PAGOH':'UTHM Pagoh','UiTM SHAH ALAM':'UiTM Shah Alam','MBPJ WARGA EMAS':'MBPJ Warga Emas','KOLEJ KOMUNITI LEDANG':'Kolej Komuniti Ledang',
       'USIM BOOK FAIR':'USIM Book Fair','SMIT PUTRAJAYA':'SMIT Putrajaya','KARNIVAL CITRA PENULIS':'Karnival Citra Penulis','ERA SARAWAK':'ERA Sarawak','ML STUDIOS':'ML Studios'}
def name(s):
    L=(s.get('label') or '').split('|')[0]
    if L:return SHORT.get(L,L)
    if s['id']=='a5_cheer':return 'Audience'
    return next(n for p,n in GROUP if s['id'].startswith(p))

def shots():
    o=[]
    for s in edl.S:
        still=bool(s.get('still') or s.get('card') or s.get('poster'))
        o.append(dict(id=s['id'],name=name(s),t0=s['t0'],t1=s['t1'],inp=s['inp'],sp=s['sp'],z=list(s['z']),tr=list(s['tr']),still=still,src=str(s['src']) if s['src'] is not None else s['id'],kind='wall' if s.get('wall') else 'split' if 'split' in s else 'black' if s['src']=='black' else 'shot'))
    return o
def layers():
    o=[];W=edl.WALL
    for k,(src,inp,*_) in enumerate(W['tiles']):o.append(dict(id=f'w{k:02d}',name='TV Al-Hijrah',t0=round(W['t0']+k*W['step'],4),t1=W['t1'],lane=k,src=str(src)))
    N=[['RESET','Selamat Pagi Malaysia','Awani Pagi'],['Podcast Sirap Limau','Ruang Jiwa','Fail Mahkamah']]
    for q,sp in enumerate(edl.SPLIT):
        for k,(src,*_) in enumerate(sp['bands']):o.append(dict(id=f's{q}{k}',name=N[q][k],t0=round(sp['t0']+.07*k,4),t1=sp['t1'],lane=k,src=str(src)))
    return o
def titles():
    """every text element of the film's title composition, with its own in and out time"""
    h=open(os.path.join(RC,'hyperframes','index.html'),encoding='utf8').read();o=[]
    for m in re.finditer(r'<div id="e\d+" class="clip ([^"]*)"[^>]*?data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>(.*?)</div>\n',h+'\n',re.S):
        c=m[1].split()[0];t=re.sub(r'<br>|</div>',' ',m[4]);t=re.sub(r'<[^>]+>','',t);t=re.sub(r'\s+',' ',html.unescape(t)).strip();a=float(m[2]);z=a+float(m[3])
        if c=='counter':t='15'
        if c=='end':t='2026  Spread positivity'
        if c in('shade','halo','topshade','tagshade','vf'):o.append(dict(kind='gfx',text='Viewfinder' if c=='vf' else 'Shade',t0=a,t1=z));continue
        o.append(dict(kind={'title':'title','year':'title','counter':'title','end':'title','serif':'line','pres':'line'}.get(c,'label'),text=t,t0=a,t1=z))
    return o
def sound():
    """runs a copy of the recap's own mix script in memory and keeps every bus and every placed sound"""
    src=open(os.path.join(RC,'mix.py'),encoding='utf8').read();src=src.replace("os.path.dirname(os.path.abspath(__file__))",repr(os.path.abspath(RC)))
    src=src.replace('def put(bus,x,t,g=0):','def put(bus,x,t,g=0):\n    LOG.append((id(bus),float(t),len(x)/48000,float(g)))',1)
    cut=src.index('import tempfile');os.environ['MIX']=os.path.join(OUT,'unused.wav');G={'LOG':[],'__name__':'mix'};exec(compile(src[:cut],'mix','exec'),G)
    k=.7;db=G['db'];B=dict(score=G['score']*G['ampS']*G['duck']*db(-2.5+k),hook=G['hk']*G['duck']*db(-2.5+k),voice=G['voice']*db(k),amb=G['amb']*db(k),fx=G['fx']*db(k-1))
    ids={id(G[n]):n for n in('score','voice','amb','fx')};ids[id(G['hk'])]='hook'
    ev=[dict(bus=ids[i],t=round(t,3),d=round(d,3),g=g) for i,t,d,g in G['LOG'] if i in ids]
    auto=[[round(x/50,2),round(float(G['auto'][int(x/50*SR)]),2)] for x in range(0,int(DUR*50),5)]
    dk=[[round(x/50,2),round(float(20*np.log10(G['duck'][int(x/50*SR),0])),2)] for x in range(0,int(DUR*50),5)]
    return B,ev,auto,dk
def env(x,hz=120):
    n=SR//hz;m=np.abs(x).max(1) if x.ndim>1 else np.abs(x);k=len(m)//n;return m[:k*n].reshape(k,n).max(1).astype(np.float32)
if __name__=='__main__':
    import scipy.signal as sg
    B,ev,auto,dk=sound();T={n:env(x) for n,x in B.items()};mus=B['score']+B['hook']
    for n,f,ty in(('low',150,'lp'),('mid',(150,2200),'bp'),('high',2200,'hp')):T[n]=env(sg.sosfilt(sg.butter(4,f,ty,fs=SR,output='sos'),mus,axis=0))
    np.savez(os.path.join(OUT,'tracks.npz'),**T)
    L=np.array([float(x) for l in open(os.path.join(RC,'grade','look.cube')) if (p:=l.split()) and len(p)==3 and re.match(r'^-?[\d.]',p[0]) for x in p]).reshape(-1,3);n=round(len(L)**(1/3));C=L.reshape(n,n,n,3);curve=[[round(float(v),4) for v in C[i,i,i]] for i in range(n)]
    P=dict(dur=DUR,bpm=90,shots=shots(),layers=layers(),titles=titles(),sound=ev,auto=auto,duck=dk,curve=curve,beats=[b(q,r) for q in range(43) for r in range(4) if b(q,r)<DUR],dust=[[75*0,0,0]])
    json.dump(P,open(os.path.join(OUT,'project.json'),'w'),ensure_ascii=False,indent=0)
    print('shots',len(P['shots']),'layers',len(P['layers']),'titles',len([t for t in P['titles'] if t['kind']!='gfx']),'gfx',len([t for t in P['titles'] if t['kind']=='gfx']),'sounds',len(ev),{k:sum(e['bus']==k for e in ev) for k in('score','hook','voice','amb','fx')},'transitions',sum(s['tr'][0]!='cut' for s in P['shots']),'grid',n)
    print('cuts on the half-beat grid:',all(abs(((s['t0']-.04)/(1/3))-round((s['t0']-.04)/(1/3)))<.01 for s in P['shots'][1:]))
    for t in P['titles']:
        if t['kind']!='gfx':print(f"{t['t0']:6.2f} {t['t1']:6.2f} {t['kind']:5s} {t['text']}")
