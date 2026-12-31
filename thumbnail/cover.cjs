// Sets the film's title on the prepared picture and writes the finished cover.
// usage: node cover.cjs BACKGROUND.png OUT.png [key=value ...]   (rows=2: gold line broken over two rows)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const F=path.join(__dirname,'..','recap','hyperframes','assets'),u=(p,t)=>`data:${t};base64,`+fs.readFileSync(p).toString('base64');
function html(bg,o){
  const {rows=1,big=352,y=286,shade=.62,g1=83,g2=127,gap=rows==2?34:40}=o;
  const gold=rows==2?`<b style="font-size:${g2}px">THE YEAR</b><b style="font-size:${g2}px">OF IMPACT</b>`:`<b style="font-size:${g1}px">THE YEAR OF IMPACT</b>`;
  return `<!doctype html><meta charset=utf-8><style>
@font-face{font-family:A;src:url(${u(F+'/Archivo.woff2','font/woff2')}) format("woff2");font-weight:100 900;font-stretch:62% 125%}
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;background:#050403;font-family:A;position:relative}
img,i{position:absolute;inset:0;width:1080px;height:1920px;display:block}
.s{background:linear-gradient(180deg,rgba(6,5,16,${shade}) 0,rgba(6,5,16,${shade*.92}) 28%,rgba(6,5,16,${shade*.86}) 37%,rgba(6,5,16,${shade*.42}) 44%,rgba(6,5,16,0) 51%)}
.v{background:radial-gradient(ellipse 78% 60% at 50% 56%,rgba(5,4,3,0) 62%,rgba(5,4,3,.5) 100%)}
#t{position:absolute;left:0;right:0;top:${y}px;text-align:center;font-weight:800;font-stretch:125%;line-height:1}
#t span,#t b{display:block;white-space:nowrap}
#n{font-size:${big}px;letter-spacing:-.045em;color:#F6EFE0;height:${Math.round(big*.73)}px;line-height:${Math.round(big*.73)}px;margin-left:-.045em;text-shadow:0 6px 34px rgba(3,2,14,.55)}
#g{margin-top:${gap}px;filter:drop-shadow(0 0 20px rgba(3,2,14,.7)) drop-shadow(0 3px 8px rgba(3,2,14,.5))}
#g b{font-weight:800;letter-spacing:-.012em;line-height:.93;background:linear-gradient(176deg,#FFF3CF 8%,#EBC877 42%,#C4933F 74%,#F0D28C 100%);-webkit-background-clip:text;color:transparent}
</style><img src="${u(bg,'image/png')}"><i class=s></i><i class=v></i><div id=t><span id=n>2026</span><div id=g>${gold}</div></div>`}
async function shoot(jobs){
  const b=await chromium.launch(),g=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  for(const [bg,out,o] of jobs){
    await g.setContent(html(bg,o||{}));await g.evaluate(()=>document.fonts.ready);await g.waitForTimeout(150);
    const r=await g.evaluate(()=>['#n','#g'].map(q=>{const R=document.createRange();R.selectNodeContents(document.querySelector(q));const c=R.getBoundingClientRect();return [q,...[c.left,c.top,c.right,c.bottom].map(Math.round)].join(' ')}));
    await g.screenshot({path:out});
    if((o||{}).bare){await g.addStyleTag({content:'img,i{display:none!important}body{background:#000!important}#n{text-shadow:none!important}#g{filter:none!important}'});await g.screenshot({path:out.replace('.png','_text.png')})}   // the letters alone, for the overlap check
    console.log(path.basename(out),r.join(' | '),await g.evaluate(()=>document.fonts.check('800 100px A')))}
  await b.close()}
module.exports={shoot};
if(require.main===module){const a=process.argv.slice(2),o=Object.fromEntries(a.slice(2).map(x=>x.split('=')).map(([k,v])=>[k,+v]));shoot([[a[0],a[1],o]])}
