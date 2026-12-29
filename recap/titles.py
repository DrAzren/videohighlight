"""Generates the HyperFrames composition (hyperframes/index.html): every title, label and graphic, on a transparent stage."""
import os,sys,html
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
import edl
from edl import b
E=[];J=[]
n=[0]
import json
FIT=json.load(open(os.path.join(HERE,'hyperframes','fit.json'))) if os.path.exists(os.path.join(HERE,'hyperframes','fit.json')) else {}   # px sizes measured by fit.js so lines stay inside x 90-965
def el(t0,t1,cls,inner,style='',tag='div'):
    n[0]+=1;i=f'e{n[0]}'
    E.append(f'<{tag} id="{i}" class="clip {cls}" data-start="{t0:.3f}" data-duration="{t1-t0:.3f}" style="{style}">{inner}</{tag}>');return '#'+i
def words(line,cls=''):return ' '.join(f'<span class="m"><span class="w {cls}">{html.escape(w)}</span></span>' for w in line.split(' '))
def shade(t0,t1,y0=1000,op=.78,fi=.5,fo=.5,gap=None):          # gap: (from, to) with no shade at all
    q=el(t0,t1,'shade','',f'top:{y0}px;height:{1920-y0}px;opacity:0');J.append(f"tl.to('{q}',{{opacity:{op},duration:{fi},ease:'power2.out'}},{t0});tl.to('{q}',{{opacity:0,duration:{fo},ease:'power2.in'}},{t1-fo:.3f});"+(f"tl.set('{q}',{{opacity:0}},{gap[0]});tl.set('{q}',{{opacity:{op}}},{gap[1]});" if gap else ''))
def halo(t0,t1,yc,h=620,op=.92,fi=.4,fo=.15):
    q=el(t0,t1,'halo','',f'top:{yc-h//2}px;height:{h}px;opacity:0');J.append(f"tl.to('{q}',{{opacity:{op},duration:{fi},ease:'power2.out'}},{t0});tl.to('{q}',{{opacity:0,duration:{fo},ease:'power2.in'}},{t1-fo:.3f});")
def topshade(t0,t1,h=760,op=.8,fi=.25,fo=.2,cls='topshade'):
    q=el(t0,t1,cls,'',f'height:{h}px;opacity:0');J.append(f"tl.to('{q}',{{opacity:{op},duration:{fi},ease:'power2.out'}},{t0});tl.to('{q}',{{opacity:0,duration:{fo},ease:'power2.in'}},{t1-fo:.3f});")
def title(t0,t1,lines,size,y,cls='',st=.07,out=.35,align='left',lh=1.0,ls='-0.01em',track=True):
    size=min(size,FIT.get('|'.join(lines),size))
    inner=''.join(f'<div class="ln">{words(l)}</div>' for l in lines)
    q=el(t0,t1,f'title {cls} {align}" data-fit="{html.escape("|".join(lines))}',inner,f'top:{y}px;font-size:{size}px;line-height:{lh};letter-spacing:{ls}')
    J.append(f"rise('{q}',{t0},{t1},{st},{out});")
    if track:J.append(f"tl.fromTo('{q}',{{scale:1}},{{scale:1.028,duration:{t1-t0:.3f},ease:'none'}},{t0});")
    return q
def label(t0,t1,text,y,cls='',out=.3,align='left'):
    q=el(t0,t1,f'label {cls} {align}',f'<span class="t">{html.escape(text).replace("/","<br>")}</span>',f'top:{y}px');J.append(f"soft('{q}',{t0},{t1},{out});");return q
def serif(t0,t1,text,size,y,sub=None,align='left',cls='',st=.05,out=.35):
    inner=''.join(f'<div class="ln">{words(l)}</div>' for l in text)+(f'<div class="sub"><span>{html.escape(sub)}</span></div>' if sub else '')
    q=el(t0,t1,f'serif {align} {cls}',inner,f'top:{y}px;font-size:{size}px');J.append(f"fadew('{q}',{t0},{t1},{st},{out});");return q
def rule(t0,t1,y,w=150,x=90):
    q=el(t0,t1,'rule','',f'top:{y}px;left:{x}px;width:{w}px');J.append(f"tl.fromTo('{q}',{{scaleX:0}},{{scaleX:1,duration:.7,ease:'expo.out'}},{t0});tl.to('{q}',{{opacity:0,duration:.3}},{t1-.3:.3f});")

def presence(t0,t1,y):          # official styles as Bernama reported the forum
    L=[('s','In the presence of'),('h','Her Majesty Raja Permaisuri Agong,'),('n','Raja Zarith Sofiah'),('h','& Her Highness Che’ Puan Mahkota'),('n','Khaleeda Johor')]
    q=el(t0,t1,'pres','<i></i>'+''.join(f'<div class="{c}">{html.escape(l,quote=False)}</div>' for c,l in L),f'top:{y}px');J.append(f"pres('{q}',{t0},{t1});")

# ---- ACT 1
q=el(b(2)-.02,b(3)-.02,'year','<span class="m"><span class="w">2026.</span></span>','');J.append(f"year('{q}',{b(2)-.02},{b(3)-.02});")
title(b(2,1),b(3)-.05,['THE YEAR','OF IMPACT.'],112,1200,'gold',out=.25)
halo(b(3),b(4),876)          # line sits between the stage and the heads: nothing over his face or the audience
serif(b(3)+.05,b(4)-.02,['From royal forums','to thousands of conversations','about mental health…'],78,750,st=.075,out=.2)
shade(b(4),b(5)+.2,900,.92,.3,.4)
label(b(4)+.25,b(5)-.03,'UNIVERSITI TEKNOLOGI MALAYSIA',1038)
title(b(4)+.04,b(5)-.03,['FORUM','INTELEKTUAL','DIRAJA'],84,1084,'gold',st=.1)
shade(b(5),b(5,3)+.025,900,.90,.4,.025);shade(b(5,3),b(6,2.4),980,.86,.02,.4)
presence(b(4)+.22,b(5,3)-.02,1356)          # stays through his opening words, so both royal guests' names can be read
serif(b(5)+.03,b(5,3)-.02,['“Ampun Tuanku, patik mohon','perkenan memulakan bicara.”'],62,1096,'Your Majesty, I humbly seek your consent to begin.',out=.2)
serif(b(5,3.55),b(6,2)-.02,['“Soalan saya kepada','Dr. Fakrul juga.”'],70,1240,out=.2)
# ---- ACT 2
shade(b(7)+.1,b(8)+.3,860,.92)
serif(18.86,b(8)-.02,['“Doktor, saya','boleh sembuh ke?”'],92,1150,st=.16,out=.3)
shade(b(8),b(9),900,.94)
title(b(8)+.2,b(9)-.05,['FROM A DREAM','TO A BOOK.'],98,1190)
label(b(8,2)+.08,b(9)-.05,'MY FIRST BOOK.',1405,'goldl big lift',out=.2)
topshade(b(9),b(10),640,1,.25,.25,'tagshade')          # the tag sits on the wall and shelves above the readers, never on a person
label(b(9)+.12,b(10)-.05,'MEET AND GREET',184,'goldl big xl lift',out=.2)
title(b(9)+.2,b(10)-.05,['WHITECOAT','PBAKL 2026'],88,262,out=.2)
label(b(11,2)+.1,b(12)-.06,'NO. 1, TOP 10 BESTSELLER PBAKL',1498,'',out=.15)
# ---- ACT 3
topshade(b(12,2),b(13),700,.84)          # at the top, clear of the students' faces
title(b(12,2)+.04,b(13)-.03,['REACHING','THE NEXT','GENERATION.'],104,236,st=.06,out=.15)
shade(b(13),b(14,1),920,.92,.25,.2)
label(b(13)+.08,b(13,2)-.02,'PROGRAM SANTUN PELAJAR',1222,'goldl big',out=.15)
title(b(13)+.16,b(13,2)-.02,['ASTRO GEMPAK','× MEKDI'],88,1290,st=.05,out=.15)
serif(b(13,2)+.08,b(14,1)-.02,['“Jaga diri, bukan','pentingkan diri.”'],80,1210,'Self-care is not selfish.',st=.07,out=.2)
# ---- ACT 4
t0,st=edl.WALL['t0'],edl.WALL['step']
# no shade here: all fifteen tiles stay clear, the title carries its own close shadow
nums=''.join(f'<span class="d" id="c{k+1}">{k+1}</span>' for k in range(15))
q=el(b(16),b(17)-.02,'counter',nums)
for k in range(15):
    J.append(f"tl.set('#c{k+1}',{{opacity:1}},{t0+k*st:.3f});"+(f"tl.set('#c{k+1}',{{opacity:0}},{t0+(k+1)*st:.3f});" if k<14 else f"tl.fromTo('#c15',{{scale:1.16}},{{scale:1,duration:.3,ease:'power3.out'}},{t0+14*st:.3f});"))
label(b(16)+.1,b(17)-.02,'TV AL-HIJRAH INVITATIONS',1392,'big hug',out=.1)
q=el(b(17),b(19),'vf','<i class="a"></i><i class="b"></i><i class="c"></i><i class="d2"></i><b></b><em>REC</em>');J.append(f"vf('{q}',{b(17)},{b(19)});")
shade(b(17),b(18)+.1,900,.9,.2,.2)
title(b(17)+.1,b(18)-.03,['15 INVITATIONS.','ONE SHARED','MISSION.'],92,1130,out=.2)
for q0,T0,L in((0,b(19),['RESET · RTM','SELAMAT PAGI MALAYSIA · RTM','AWANI PAGI · ASTRO AWANI']),(1,b(20),['PODCAST SIRAP LIMAU','RUANG JIWA · UKM','FAIL MAHKAMAH · TV3'])):
    for k,t in enumerate(L):
        q=el(T0+.12+k*.16,T0+8/3-.03,'chip',f'<i></i><span>{t}</span>',f'top:{k*642+540}px');J.append(f"chip('{q}',{T0+.12+k*.16:.3f});")
shade(b(21),b(22),1300,.90,.25,.12)          # low, below the camera and the two men
title(b(21)+.1,b(22)-.03,['BREAKING THE SILENCE.'],70,1442,st=.06,out=.15)
title(b(21)+1.1,b(22)-.03,['CHANGING THE CONVERSATION.'],58,1520,'gold',st=.06,out=.15)
# ---- ACT 5
team=next(s for s in edl.S if s['id']=='a5_bacc')          # the team photo: no shade, and its label on the wall above the booth, so all five stay clear
shade(b(22),b(30),960,.88,.2,.05,gap=(team['t0'],team['t1']))
prev=None;run=[]
for s in edl.S:
    if s['id'].startswith('a5_') and s.get('label'):
        if run and run[-1][0]==s['label']:run[-1][2]=s['t1']
        else:run.append([s['label'],s['t0'],s['t1']])
for L,a,z in run:
    t,sub=L.split('|')
    two={'KEMENTERIAN PENDIDIKAN TINGGI':'KEMENTERIAN<br>PENDIDIKAN TINGGI','PEJABAT KADI DAERAH MUAR':'PEJABAT KADI<br>DAERAH MUAR','GERMAN-MALAYSIAN INSTITUTE':'GERMAN-MALAYSIAN<br>INSTITUTE','UNIVERSITI ISLAM SELANGOR':'UNIVERSITI<br>ISLAM SELANGOR','LEPAK DAN LUAH NGO EMPATI':'LEPAK DAN LUAH<br>NGO EMPATI'}
    size=min(56,990//len(t)) if t not in two else 52;t=two.get(t,t)
    q=el(a+.02,z,'org',f'<i></i><div class="o" style="font-size:{size}px">{t}</div>'+(f'<div class="os">{sub}</div>' if sub else ''),'top:226px' if a==team['t0'] else '');J.append(f"org('{q}',{a+.02:.3f},{z:.3f});")
title(b(22)+.1,b(23)-.05,['ONE MESSAGE.'],92,1205,st=.1,out=.2)
title(b(29,.5)+.05,b(30)-.03,['COUNTLESS','CONNECTIONS.'],104,1180,'gold',st=.12,out=.08)
# ---- pivot
shade(b(30),b(32),820,.86,.8,.5)
title(b(30)+.5,b(31)-.02,['IT WAS NEVER','JUST ABOUT','THE STAGE.'],76,1190,st=.08,out=.35)          # three short lines: over his coat, clear of the scarf and the other guest
title(b(31)+.3,b(32)+.1,['IT WAS ALWAYS','ABOUT THE PEOPLE.'],80,1190,'gold',st=.12,out=.4)
# ---- ACT 6
shade(b(32)+.2,b(34)+.2,880,.88,.6,.5)
serif(b(32)+.5,b(33)-.05,['Behind every talk…'],98,1400,st=.14)          # below his hands
serif(b(33)+.15,b(34),['…there is a life','worth reaching.'],98,1190,st=.12)
shade(b(35)+.05,b(36),900,.88,.55,.5)          # none over the Fail Mahkamah shot: its floor is dark enough, and the camera monitors stay bright
serif(b(34)+.7,b(36)-.25,['Anda tidak','keseorangan.'],104,1180,'You are not alone.',st=.2)
shade(b(36),b(38)+.2,900,.88,.6,.5)
title(b(36)+.2,b(37)-.05,['MENTAL HEALTH IS','NOT JUST A','CONVERSATION.'],82,1130,st=.07)
title(b(37)+.2,b(38)+.05,['IT IS','A MISSION.'],128,1250,'gold',st=.16,out=.4)
T=b(40)
q=el(T-.02,edl.DUR,'end',f'<div class="nm"><span class="m"><span class="w">2026</span></span></div><div class="er"></div><div class="ad">SPREAD POSITIVITY</div><div class="th"><p class="p1">Thank you for being part of this journey.</p><p class="p2">Here’s to making an even greater impact.</p></div>');J.append(f"end('{q}',{T},{edl.DUR});")
DUST=[(b(0,2),b(1,1),40),(b(4),b(7),70),(b(9),b(10),60),(b(30),b(33),60),(b(39),edl.DUR,80)]

CSS='''
@font-face{font-family:Arch;src:url(assets/Archivo.woff2) format("woff2");font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:CorI;src:url(assets/CormorantItalic.woff2) format("woff2");font-weight:300 700}
*{margin:0;padding:0;box-sizing:border-box}html,body{background:transparent}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;color:#F6EFE0;font-family:Arch;font-stretch:125%}
.clip{position:absolute}
.shade{left:0;width:1080px;background:linear-gradient(to bottom,rgba(5,4,3,0) 0%,rgba(5,4,3,.34) 16%,rgba(5,4,3,.72) 38%,rgba(5,4,3,.90) 68%,rgba(5,4,3,.95) 100%)}
.halo{left:-330px;width:1600px;background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(5,4,3,.86) 0%,rgba(5,4,3,.74) 34%,rgba(5,4,3,.36) 66%,rgba(5,4,3,0) 100%)}
.topshade{left:0;top:0;width:1080px;height:760px;background:linear-gradient(to top,rgba(5,4,3,0),rgba(5,4,3,.9))}
.tagshade{left:0;top:0;width:1080px;background:linear-gradient(to bottom,rgba(5,4,3,.76) 0%,rgba(5,4,3,.70) 42%,rgba(5,4,3,.44) 68%,rgba(5,4,3,.15) 86%,rgba(5,4,3,0) 100%)}
.title{left:90px;width:900px;font-weight:800;text-transform:none;transform-origin:0 60%}
.title.center{text-align:center;transform-origin:50% 60%}
.ln{display:block;white-space:nowrap}
.m{display:inline-block;overflow:hidden;padding:.08em .04em .1em 0;margin:-.08em -.04em -.1em 0;vertical-align:top}.w{display:inline-block;will-change:transform}
.gold .w,.year .w,.nm .w,.counter .d{background:linear-gradient(176deg,#FFF3CF 8%,#EBC877 42%,#B98936 72%,#F0D28C 100%);-webkit-background-clip:text;background-clip:text;color:transparent}
.title .w{filter:none}
.title,.serif,.label{text-shadow:0 1px 4px rgba(0,0,0,.35),0 2px 30px rgba(0,0,0,.6)}.gold,.year,.nm,.counter{text-shadow:none}
.serif{left:90px;width:900px;font-family:CorI;font-style:italic;font-weight:600;font-stretch:100%;line-height:1.06;letter-spacing:-.005em}
.serif .w{padding-right:.05em}
.serif .sub{font-family:Arch;font-style:normal;font-stretch:110%;font-weight:500;font-size:30px;letter-spacing:.005em;color:#D9BE86;margin-top:26px;line-height:1.3}
.label{left:92px;width:900px;font-weight:600;font-stretch:118%;font-size:30px;letter-spacing:.12em}
.label.center{text-align:center;left:90px}.label.big{font-size:42px;letter-spacing:.08em;font-weight:700}.label.med{font-size:38px;letter-spacing:.05em;font-weight:700;line-height:1.3}.label{line-height:1.45}.label.small{font-size:25px;letter-spacing:.06em}.label.xl{font-size:58px;letter-spacing:.06em}.goldl{color:#E9C77C}.lift{color:#F7D88F;text-shadow:0 0 10px rgba(5,4,3,.95),0 0 26px rgba(5,4,3,.9),0 0 52px rgba(5,4,3,.75)}
.pres{left:90px;width:900px;padding-left:28px;text-transform:uppercase;text-shadow:0 1px 4px rgba(0,0,0,.45),0 2px 26px rgba(0,0,0,.7)}.pres i{position:absolute;left:0;top:6px;bottom:4px;width:6px;background:#D9AE5C;transform-origin:50% 0}.pres div{white-space:nowrap}.pres .s{font-family:CorI;font-style:italic;font-weight:600;font-size:42px;line-height:42px;text-transform:none}.pres .h{font-weight:600;font-stretch:108%;font-size:30px;letter-spacing:.03em;line-height:38px}.pres .n{font-weight:800;font-stretch:112%;font-size:41px;letter-spacing:.02em;line-height:46px;color:#F0CF86}
.rule{height:3px;background:#D9AE5C;transform-origin:0 50%}
.year{left:0;width:1080px;top:162px;clip-path:inset(-30px 0 31px 0);text-align:center;font-weight:800;font-size:292px;letter-spacing:-.045em;line-height:1}
.counter{left:78px;top:1010px;width:900px;height:380px;font-weight:800;font-size:400px;letter-spacing:-.05em;line-height:.95}.counter{filter:drop-shadow(0 0 3px rgba(5,4,3,.95)) drop-shadow(0 0 13px rgba(5,4,3,.85)) drop-shadow(0 5px 24px rgba(5,4,3,.55))}.label.hug{text-shadow:0 0 3px rgba(5,4,3,.95),0 0 9px rgba(5,4,3,.95),0 0 20px rgba(5,4,3,.9),0 0 38px rgba(5,4,3,.7)}.counter .d{position:absolute;left:0;top:0;opacity:0;transform-origin:0 80%;padding-right:.06em}
.vf{left:0;top:0;width:1080px;height:1920px}.vf i{position:absolute;width:74px;height:74px;border:solid rgba(246,239,224,.85);border-width:0}
.vf .a{left:64px;top:210px;border-width:4px 0 0 4px}.vf .b{right:64px;top:210px;border-width:4px 4px 0 0}.vf .c{left:64px;bottom:330px;border-width:0 0 4px 4px}.vf .d2{right:64px;bottom:330px;border-width:0 4px 4px 0}
.vf b{position:absolute;left:92px;top:246px;width:22px;height:22px;border-radius:50%;background:#E0402F}.vf em{position:absolute;left:128px;top:238px;font-style:normal;font-weight:700;font-size:30px;letter-spacing:.08em}
.chip{left:56px;height:62px;display:flex;align-items:center;background:rgba(8,7,5,.80);padding:0 26px 0 0;overflow:hidden;font-weight:700;font-size:32px;letter-spacing:.03em}.chip i{width:8px;height:62px;background:#D9AE5C;margin-right:20px}
.org{left:90px;top:1330px;width:930px;padding-left:30px}.org i{position:absolute;left:0;top:6px;bottom:6px;width:7px;background:#D9AE5C;transform-origin:50% 100%}.org .o{font-weight:800;line-height:1.14;padding:6px 0;white-space:nowrap;letter-spacing:-.005em;text-shadow:0 2px 20px rgba(0,0,0,.6)}.org .os{font-family:CorI;font-style:italic;font-size:46px;color:#EBC877;line-height:1}
.bookwrap{left:0;top:250px;width:1080px;height:940px;perspective:2200px}
.book{position:absolute;left:228px;top:40px;width:624px;height:874px;transform-style:preserve-3d}.book img{position:absolute;inset:0;width:624px;height:874px;transform:translateZ(26px);border-radius:2px 6px 6px 2px;filter:saturate(.86) brightness(.96)}
.spine{position:absolute;left:0;top:0;width:52px;height:874px;background:linear-gradient(90deg,#a98a06,#E5C410);transform:rotateY(-90deg) translateZ(26px)}
.pages{position:absolute;right:0;top:6px;width:52px;height:862px;background:repeating-linear-gradient(90deg,#efe6d2 0 2px,#cfc3a8 2px 4px);transform:rotateY(90deg) translateZ(20px)}
.sheen{position:absolute;inset:0;transform:translateZ(27px);background:linear-gradient(105deg,rgba(255,255,255,0) 40%,rgba(255,250,230,.42) 50%,rgba(255,255,255,0) 60%);background-size:300% 100%}
.end{left:0;top:0;width:1080px;height:1920px;text-align:center}.nm{position:absolute;left:0;top:651px;width:1080px;font-weight:800;font-size:250px;letter-spacing:-.045em;line-height:1}
.er{position:absolute;left:465px;top:926px;width:150px;height:3px;background:#D9AE5C}.ad{position:absolute;left:0;top:960px;width:1080px;font-weight:600;font-size:46px;letter-spacing:.14em;text-indent:.14em}
.th{position:absolute;left:0;top:1110px;width:1080px;font-family:CorI;font-style:italic;font-weight:500;font-stretch:100%;font-size:58px;line-height:1.35}.th .p2{color:#EBC877}
#dust{position:absolute;left:0;top:0;width:1080px;height:1920px;mix-blend-mode:normal}
'''
JS='''
const tl=gsap.timeline({paused:true});const A=(q,s)=>document.querySelectorAll(q+' '+s);
function rise(q,a,z,st,out){tl.fromTo(A(q,'.w'),{yPercent:112},{yPercent:0,duration:.95,ease:'expo.out',stagger:st},a);tl.to(q,{opacity:0,duration:out,ease:'power2.in'},z-out)}
function fadew(q,a,z,st,out){tl.fromTo(A(q,'.w'),{opacity:0,y:26,filter:'blur(10px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.85,ease:'power3.out',stagger:st},a);
 if(A(q,'.sub').length)tl.fromTo(A(q,'.sub'),{opacity:0},{opacity:1,duration:.6},a+.7);tl.to(q,{opacity:0,duration:out,ease:'power2.in'},z-out)}
function soft(q,a,z,out){tl.fromTo(q+' .t',{opacity:0,letterSpacing:'.34em'},{opacity:1,letterSpacing:'inherit',duration:.9,ease:'expo.out'},a);tl.to(q,{opacity:0,duration:out},z-out)}
function year(q,a,z){tl.fromTo(q+' .w',{yPercent:100},{yPercent:0,duration:.9,ease:'expo.out'},a);tl.fromTo(q,{scale:1.06},{scale:1,duration:z-a,ease:'power1.out'},a);tl.to(q,{opacity:0,duration:.35},z-.35)}
function book(q,a,z){tl.fromTo(q+' .book',{rotationY:-78,rotationX:10,z:-500,opacity:0},{rotationY:-21,rotationX:4,z:0,opacity:1,duration:1.15,ease:'expo.out'},a);tl.to(q+' .book',{rotationY:-10,rotationX:1,duration:z-a-1.0,ease:'sine.out'},a+1.0);
 tl.fromTo(q+' .sheen',{backgroundPosition:'130% 0'},{backgroundPosition:'-40% 0',duration:1.6,ease:'power1.inOut'},a+.6);tl.to(q,{opacity:0,duration:.25},z-.25)}
function vf(q,a,z){tl.fromTo(A(q,'i'),{scale:1.5,opacity:0},{scale:1,opacity:1,duration:.4,ease:'expo.out'},a);for(let t=a;t<z;t+=1.3333){tl.set(q+' b',{opacity:1},t);tl.set(q+' b',{opacity:.15},t+.6667)}}
function pres(q,a,z){tl.fromTo(q+' i',{scaleY:0},{scaleY:1,duration:.6,ease:'expo.out'},a);tl.fromTo(A(q,'div'),{opacity:0,x:-22},{opacity:1,x:0,duration:.55,ease:'expo.out',stagger:.07},a+.05);tl.to(q,{opacity:0,duration:.2,ease:'power2.in'},z-.2)}
function chip(q,a){tl.fromTo(q,{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)',duration:.5,ease:'expo.out'},a)}
function org(q,a,z){tl.fromTo(q+' i',{scaleY:0},{scaleY:1,duration:.22,ease:'expo.out'},a);tl.fromTo(q+' .o',{x:-26,opacity:0},{x:0,opacity:1,duration:.26,ease:'expo.out'},a);if(A(q,'.os').length)tl.fromTo(q+' .os',{opacity:0},{opacity:1,duration:.25},a+.1);tl.to(q,{x:10,duration:z-a,ease:'none'},a)}
// the year rises once the audience has faded out, so it never covers their faces
function end(q,a,z){tl.fromTo(q+' .w',{yPercent:110},{yPercent:0,duration:1.5,ease:'expo.out'},a+.6);tl.fromTo(q+' .nm',{scale:1.05},{scale:1,duration:z-a,ease:'power1.out'},a);tl.fromTo(q+' .er',{scaleX:0},{scaleX:1,duration:1.1,ease:'expo.out'},a+.9);
 tl.fromTo(q+' .ad',{opacity:0,letterSpacing:'.32em'},{opacity:1,letterSpacing:'.14em',duration:1.2,ease:'expo.out'},a+1.05);tl.fromTo(q+' .p1',{opacity:0,y:18,filter:'blur(8px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.9,ease:'power3.out'},a+1.7);
 tl.fromTo(q+' .p2',{opacity:0,y:18,filter:'blur(8px)'},{opacity:1,y:0,filter:'blur(0px)',duration:.9,ease:'power3.out'},a+2.7);tl.to(q,{opacity:0,duration:.75,ease:'power1.in'},z-.95)}
'''
DJS='''
const D=%s,cv=document.getElementById('dust'),g=cv.getContext('2d');const rnd=(i,k)=>{const x=Math.sin(i*127.1+k*311.7)*43758.5453;return x-Math.floor(x)};
function dust(t){g.clearRect(0,0,1080,1920);for(const [a,z,n] of D){if(t<a||t>z)continue;const f=Math.min(1,(t-a)/.8,(z-t)/.6);for(let i=0;i<n;i++){const d=.3+rnd(i,1)*.7,x=((rnd(i,2)*1180+(t-a)*(14+26*d)*(rnd(i,3)>.5?1:-1)+Math.sin(t*.7+i)*18)%%1180+1180)%%1180-50,y=((rnd(i,4)*2000-(t-a)*(18+46*d))%%2000+2000)%%2000-40,r=1+d*d*5.5,o=f*(.10+.5*rnd(i,5))*(.6+.4*Math.sin(t*(1+rnd(i,6)*2)+i));
 const G=g.createRadialGradient(x,y,0,x,y,r*2.2);G.addColorStop(0,`rgba(255,226,160,${o})`);G.addColorStop(1,'rgba(230,180,90,0)');g.fillStyle=G;g.fillRect(x-r*2.2,y-r*2.2,r*4.4,r*4.4)}}}
const o={t:0};tl.to(o,{t:%s,duration:%s,ease:'none',onUpdate:()=>dust(tl.time())},0);dust(0);
'''%([[round(x,3) for x in d] for d in DUST],edl.DUR,edl.DUR)
H=f'''<!doctype html><html><head><meta charset="utf-8"><title>2026 recap titles</title><script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="root" data-width="1080" data-height="1920" data-fps="30" data-start="0" data-duration="{edl.DUR}">
<canvas id="dust" width="1080" height="1920"></canvas>
{chr(10).join(E)}
</div><script>{JS}
{chr(10).join(J)}
{DJS}
window.__timelines=window.__timelines||{{}};window.__timelines["root"]=tl;</script></body></html>'''
open(os.path.join(HERE,'hyperframes','index.html'),'w').write(H);print(len(E),'elements')
