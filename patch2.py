import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'index.html'
DST = SRC
if not SRC.is_file():
    print('PATCH FAIL: source file not found:', SRC)
    sys.exit(1)
s = SRC.read_text(encoding='utf-8')

if 'MOTION PATCH v2' in s:
    print('PATCH SKIP (MOTION PATCH v2 is already applied)')
    sys.exit(0)


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        print('PATCH FAIL (found %d, expected %d):' % (n, count), old[:100].replace('\n', '\\n'))
        sys.exit(1)
    s = s.replace(old, new)


def rep_in(func_start, func_end, pairs):
    """함수 본문 범위 안에서만 치환"""
    global s
    i = s.index(func_start)
    j = s.index(func_end, i)
    body = s[i:j]
    for old, new in pairs:
        if body.count(old) != 1:
            print('PATCH FAIL in', func_start, 'count', body.count(old), old[:80])
            sys.exit(1)
        body = body.replace(old, new)
    s = s[:i] + body + s[j:]


# ====================================================================== 1. 신규 모듈
BLOCK2 = r"""
/* ===================== MOTION PATCH v2 =====================
   발 위치 자동 보정 / 보정 도구(G) / 광장 연출 / 미니맵 / 포즈 연결 */
FX.cal=(()=>{try{return JSON.parse(localStorage.getItem('cc_cal')||'{}')}catch(e){return{}}})();
FX.debug=false;FX.pose=null;
function fxCal(key){key=key||(spaceOpen?currentSpace:'plaza');return FX.cal[key]||(FX.cal[key]={ox:0,oy:0,k:1,dy:0})}
function roomGrid(){const c=fxCal(currentSpace),tws=Math.min(48,w/16)*c.k;return{tws,ths:tws*.5,cx:w/2+c.ox*w,cy:h*.5+c.oy*h,k:c.k}}
const _trim=new WeakMap();
function trimBox(img){
 if(!img||!img.complete||!img.naturalWidth)return null;
 let t=_trim.get(img);if(t!==undefined)return t;
 try{
  const W=img.naturalWidth,H=img.naturalHeight,c=document.createElement('canvas');c.width=W;c.height=H;
  const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(img,0,0);
  const d=x.getImageData(0,0,W,H).data;let x0=W,y0=H,x1=-1,y1=-1;
  for(let y=0;y<H;y++)for(let xx=0;xx<W;xx++){if(d[(y*W+xx)*4+3]>40){if(xx<x0)x0=xx;if(xx>x1)x1=xx;if(y<y0)y0=y;if(y>y1)y1=y}}
  t=x1<0?null:{x:x0,y:y0,w:x1-x0+1,h:y1-y0+1,W,H};
 }catch(e){t=null}
 _trim.set(img,t);return t;
}
function fxSprite(im,p,aw,ah,a,flip,srx,sry,fx){
 const m=a.amt,ph=a.phase,now=performance.now();
 const bob=Math.abs(Math.sin(ph))*ah*.045*m,c2=Math.cos(2*ph)*m;
 const al=fx?fx.a:1,sc=fx?fx.s:1,dy=fx?(fx.dy+(fx.hop||0))*ah:0,sh=Math.max(.5,1-bob/ah*2.2)*sc;
 const tb=trimBox(im),padB=tb?(tb.H-(tb.y+tb.h))/tb.H*ah:0,offX=tb?((tb.x+tb.w/2)-tb.W/2)/tb.W*aw:0,vis=tb?tb.h/tb.H*ah:ah;
 ctx.save();ctx.globalAlpha=Math.max(0,Math.min(1,al));
 ctx.fillStyle='#33443526';ctx.beginPath();ctx.ellipse(p.x,p.y,srx*sh,sry*sh,0,0,Math.PI*2);ctx.fill();
 if(im.complete&&im.naturalWidth){
  ctx.translate(p.x,p.y-bob+dy);
  ctx.rotate((Math.sin(ph)*.05+(flip?-.045:.045))*m);
  ctx.scale((flip?-1:1)*(1+.05*c2)*sc,(1-.05*c2)*sc);
  ctx.drawImage(im,-aw/2-offX,-ah+padB,aw,ah);
 }
 ctx.restore();
 if(m>.55&&now>a.nd&&al>.5){
  a.nd=now+120;
  FX.dust.push({x:p.x+(Math.random()-.5)*aw*.18,y:p.y-1,vx:(flip?1:-1)*(8+Math.random()*10),vy:-(8+Math.random()*10),t0:now,max:480+Math.random()*200,r:Math.max(2.2,ah*.028)});
 }
 return vis;
}
function fxMeImg(){const q=FX.pose;return avatars[q&&q.until>Date.now()?q.i:avatarIndex]||avatars[0]}
function emote(value){
 const m={'👋':1,'🎉':2,'💖':3}[value];
 if(m!==undefined)FX.pose={i:m,until:Date.now()+2500,t0:performance.now()};
 _emote(value);
}
/* ---- 보정 도구 (G 키) ---- */
addEventListener('keydown',e=>{
 if(e.target.closest?.('input,textarea,[contenteditable="true"]')||!started)return;
 if(e.code==='KeyG'){FX.debug=!FX.debug;toast('보정 도구 '+(FX.debug?'ON · I/K 위아래 · J/L 좌우(실내) · O/P 크기':'OFF'));return}
 if(e.code==='KeyV'){FX.pose=null;return}
 if(!FX.debug)return;
 const m={KeyI:['oy',-1],KeyK:['oy',1],KeyJ:['ox',-1],KeyL:['ox',1],KeyO:['k',-1],KeyP:['k',1]}[e.code];
 if(!m)return;
 e.preventDefault();const c=fxCal();
 if(spaceOpen){
  if(m[0]==='k')c.k=Math.max(.3,Math.min(4,+(c.k+m[1]*.05).toFixed(3)));
  else c[m[0]]=+(c[m[0]]+m[1]*.01).toFixed(3);
 }else{
  if(m[0]==='oy')c.dy=+(c.dy+m[1]*.002).toFixed(4);
  else if(m[0]==='k')c.k=Math.max(.3,Math.min(3,+(c.k+m[1]*.05).toFixed(3)));
 }
 try{localStorage.setItem('cc_cal',JSON.stringify(FX.cal))}catch(er){}
 console.log('cc_cal',JSON.stringify(FX.cal));
});
document.querySelectorAll('[data-avatar]').forEach(button=>button.addEventListener('click',()=>{FX.pose=null}));
function fxDebugText(){
 if(!FX.debug)return;
 const key=spaceOpen?currentSpace:'plaza',c=fxCal(key);
 const lines=['보정 도구 (G 끄기)','구역: '+key,spaceOpen?`격자 ox ${c.ox} · oy ${c.oy} · 크기 ${c.k}`:`캐릭터 dy ${c.dy} · 크기 ${c.k}`,spaceOpen?'I/K 상하 · J/L 좌우 · O/P 크기':'I/K 캐릭터 상하 · O/P 캐릭터 크기','값은 콘솔(F12)에도 출력돼요'];
 ctx.save();ctx.font='700 11px Segoe UI';ctx.textAlign='left';ctx.textBaseline='top';
 const bw=Math.max(...lines.map(l=>ctx.measureText(l).width))+20,bh=lines.length*17+12;
 rounded(14,104,bw,bh,10,'#20232bdd');ctx.fillStyle='#fff';
 lines.forEach((l,i)=>ctx.fillText(l,24,110+i*17));ctx.restore();
}
function fxDebugPlaza(){
 ctx.save();ctx.lineWidth=2;ctx.strokeStyle='rgba(255,40,120,.9)';ctx.fillStyle='rgba(255,40,120,.10)';
 for(const poly of plazaWalkways){ctx.beginPath();poly.forEach((pt,i)=>{const q=worldScreen(pt[0],pt[1]);i?ctx.lineTo(q.x,q.y):ctx.moveTo(q.x,q.y)});ctx.closePath();ctx.fill();ctx.stroke()}
 ctx.fillStyle='#ffd400';ctx.strokeStyle='#000';
 for(const o of places){const q=worldScreen(o.doorX,o.doorY);ctx.beginPath();ctx.arc(q.x,q.y,5,0,7);ctx.fill();ctx.stroke()}
 const f=worldScreen(player.px,player.py);ctx.strokeStyle='#00c2ff';ctx.beginPath();ctx.moveTo(f.x-16,f.y);ctx.lineTo(f.x+16,f.y);ctx.moveTo(f.x,f.y-16);ctx.lineTo(f.x,f.y+16);ctx.stroke();
 ctx.restore();
}
function fxDebugRoom(){
 const G=roomGrid(),sp=spaces[currentSpace],bl=new Set([...(sp.blocked||[]),'5,7','9,7']);
 ctx.save();ctx.lineWidth=1;
 for(let gx=0;gx<cols;gx++)for(let gy=0;gy<rows;gy++){
  const cx=G.cx+(gx-gy)*G.tws/2,cy=G.cy+(gx+gy)*G.ths/2,k=gx+','+gy;
  ctx.beginPath();ctx.moveTo(cx,cy-G.ths/2);ctx.lineTo(cx+G.tws/2,cy);ctx.lineTo(cx,cy+G.ths/2);ctx.lineTo(cx-G.tws/2,cy);ctx.closePath();
  const isSp=sp.spawn&&sp.spawn[0]===gx&&sp.spawn[1]===gy,isEx=sp.exit&&sp.exit[0]===gx&&sp.exit[1]===gy;
  ctx.fillStyle=bl.has(k)?'rgba(255,40,80,.40)':isSp?'rgba(60,200,120,.5)':isEx?'rgba(60,120,255,.5)':'rgba(255,255,255,.07)';
  ctx.fill();ctx.strokeStyle='rgba(255,255,255,.45)';ctx.stroke();
 }
 ctx.restore();
}
/* ---- 광장 연출: 포털 링 / 구역 태그 / 꽃잎·반짝임 ---- */
function fxPlazaAh(){return Math.max(54,Math.min(h*.17,130))*fxCal('plaza').k}
function fxDrawGround(){
 const t=performance.now()/1000,ah=fxPlazaAh();
 for(const o of places){
  const near=Math.hypot(o.px-player.px,o.py-player.py)<.12,q=worldScreen(o.doorX,o.doorY);
  const pulse=.5+.5*Math.sin(t*2.4+o.px*9),R=ah*(.26+.03*pulse+(near?.05:0));
  ctx.save();ctx.translate(q.x,q.y);ctx.scale(1,.36);
  const g=ctx.createRadialGradient(0,0,R*.2,0,0,R*1.25);
  g.addColorStop(0,'rgba(150,148,245,'+(near?.55:.32)+')');g.addColorStop(.7,'rgba(180,170,255,'+(near?.35:.16)+')');g.addColorStop(1,'rgba(200,190,255,0)');
  ctx.fillStyle=g;ctx.beginPath();ctx.arc(0,0,R*1.25,0,Math.PI*2);ctx.fill();
  ctx.lineWidth=2.4;ctx.strokeStyle='rgba(255,255,255,'+(.55+.3*pulse)+')';ctx.beginPath();ctx.arc(0,0,R*(.9+.08*pulse),0,Math.PI*2);ctx.stroke();
  ctx.restore();
  ctx.save();ctx.fillStyle='#fff';
  for(let i=0;i<4;i++){const u=(t*.55+i/4+o.px)%1;ctx.globalAlpha=(1-u)*.8;ctx.beginPath();ctx.arc(q.x+Math.sin(u*6+i*1.7)*R*.5,q.y-u*ah*.55,1.6+(1-u)*1.4,0,Math.PI*2);ctx.fill()}
  ctx.restore();
 }
}
const FX_AMB=Array.from({length:34},(_,i)=>({x0:Math.random(),o:Math.random(),vy:.018+Math.random()*.03,f:.6+Math.random()*1.2,ph:Math.random()*6,sz:2+Math.random()*3.2,spark:i%3===0}));
function fxDrawAmbient(){
 const t=performance.now()/1000;ctx.save();
 for(const a of FX_AMB){
  const u=(t*a.vy+a.o)%1,px=(a.x0+Math.sin(t*a.f+a.ph)*.02+u*.06)%1,py=-.04+u*1.08,q=worldScreen(px,py);
  if(a.spark){
   const tw=.5+.5*Math.sin(t*3+a.ph),r=a.sz*(.8+tw*.8);
   ctx.globalAlpha=.35+.5*tw;ctx.fillStyle='#fffbe8';ctx.beginPath();
   ctx.moveTo(q.x,q.y-r*1.6);ctx.lineTo(q.x+r*.35,q.y-r*.35);ctx.lineTo(q.x+r*1.6,q.y);ctx.lineTo(q.x+r*.35,q.y+r*.35);
   ctx.lineTo(q.x,q.y+r*1.6);ctx.lineTo(q.x-r*.35,q.y+r*.35);ctx.lineTo(q.x-r*1.6,q.y);ctx.lineTo(q.x-r*.35,q.y-r*.35);ctx.closePath();ctx.fill();
  }else{
   ctx.globalAlpha=.7;ctx.fillStyle='#ffc7d9';ctx.beginPath();ctx.ellipse(q.x,q.y,a.sz*1.2,a.sz*.7,t*a.f+a.ph,0,Math.PI*2);ctx.fill();
  }
 }
 const f=places.find(o=>o.type==='fountain');
 if(f){
  const b=worldScreen(f.px,f.py);ctx.fillStyle='#ffffff';
  for(let i=0;i<7;i++){const u=(t*.9+i/7)%1;ctx.globalAlpha=(1-u)*.85;ctx.beginPath();ctx.arc(b.x+(i-3)*fxPlazaAh()*.05*(.4+u),b.y-fxPlazaAh()*(.15+u*.5),1.6+(1-u)*1.8,0,Math.PI*2);ctx.fill()}
 }
 ctx.restore();
}
function fxDrawTags(){
 const t=performance.now()/1000,ah=fxPlazaAh(),used=[];
 ctx.save();ctx.textAlign='left';ctx.textBaseline='middle';
 for(const o of places){
  const near=Math.hypot(o.px-player.px,o.py-player.py)<.12,p=worldScreen(o.px,o.py),bob=Math.sin(t*1.6+o.px*7)*3;
  const f1=(near?12:11),f2=(near?10:9);
  ctx.font='800 '+f1+'px Segoe UI';const w1=ctx.measureText(o.title).width;
  ctx.font='600 '+f2+'px Segoe UI';const w2=ctx.measureText(o.sub||'').width;
  const bw=Math.max(w1,w2)+34,bh=36;let x=p.x-bw/2,y=p.y-ah*.95-bh+bob;
  for(let k=0;k<6&&used.some(r=>x<r.x+r.w&&x+bw>r.x&&y<r.y+r.h&&y+bh>r.y);k++)y-=bh+6;
  const c=FX.cam,z=c.z||1;
  x=Math.max(c.x+(8-w/2)/z,Math.min(c.x+(w-8-w/2)/z-bw,x));
  y=Math.max(c.y+(78-h/2)/z,Math.min(c.y+(h-68-h/2)/z-bh,y));
  used.push({x,y,w:bw,h:bh});
  ctx.globalAlpha=near?1:.88;
  rounded(x,y,bw,bh,12,near?'#ffffff':'#fffdf0ee');
  const arrowX=Math.max(x+12,Math.min(x+bw-12,p.x));
  ctx.fillStyle=near?'#6f6af0':'#8985ed';ctx.beginPath();ctx.moveTo(arrowX-6,y+bh-1);ctx.lineTo(arrowX+6,y+bh-1);ctx.lineTo(arrowX,y+bh+7);ctx.closePath();ctx.fill();
  ctx.beginPath();ctx.arc(x+15,y+bh/2,5,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#30343b';ctx.font='800 '+f1+'px Segoe UI';ctx.fillText(o.title,x+27,y+13);
  ctx.fillStyle='#85838b';ctx.font='600 '+f2+'px Segoe UI';ctx.fillText(o.sub||'',x+27,y+26);
 }
 ctx.restore();
}
/* ---- 미니맵 ---- */
(function(){
 const st=document.createElement('style');
 st.textContent='#miniMap{position:absolute;right:16px;bottom:16px;width:132px;height:132px;border-radius:50%;border:3px solid #fffdf0;box-shadow:0 8px 24px #30343b30;pointer-events:auto;cursor:pointer;background:#e9efe6;display:none}@media(max-width:650px){#miniMap{width:88px;height:88px;right:10px;bottom:66px}}';
 document.head.appendChild(st);
 const c=document.createElement('canvas');c.id='miniMap';c.title='클릭하면 그 위치로 이동해요';document.querySelector('#hud').appendChild(c);
 c.addEventListener('pointerdown',e=>{
  const m=FX.mm;if(!m||spaceOpen||FX.trans)return;
  const r=c.getBoundingClientRect(),S=r.width,sx=(e.clientX-r.left)/r.width*S,sy=(e.clientY-r.top)/r.height*S;
  const tg=nearestWalkable(Math.max(.04,Math.min(.96,sx/m.kx+m.vx0)),Math.max(.38,Math.min(.92,sy/m.ky+m.vy0)));
  player.targetPx=tg.x;player.targetPy=tg.y;pending=null;e.stopPropagation();
 });
})();
function fxMiniMap(){
 const c=document.querySelector('#miniMap');if(!c)return;
 if(spaceOpen||!started){c.style.display='none';return}
 c.style.display='block';
 const S=c.clientWidth||132,d=Math.min(devicePixelRatio||1,2);
 if(c.width!==Math.round(S*d)){c.width=Math.round(S*d);c.height=Math.round(S*d)}
 const x=c.getContext('2d'),im=mainWorldBackground;x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,S,S);
 x.save();x.beginPath();x.arc(S/2,S/2,S/2,0,Math.PI*2);x.clip();
 let vx0=0,vy0=0,kx=S,ky=S;
 if(im.complete&&im.naturalWidth){
  const iw=im.naturalWidth,ih=im.naturalHeight,sw=Math.min(iw,ih)*.62;
  const sx=Math.max(0,Math.min(iw-sw,player.px*iw-sw/2)),sy=Math.max(0,Math.min(ih-sw,player.py*ih-sw/2));
  x.drawImage(im,sx,sy,sw,sw,0,0,S,S);vx0=sx/iw;vy0=sy/ih;kx=S*iw/sw;ky=S*ih/sw;
 }
 FX.mm={vx0,vy0,kx,ky};
 x.fillStyle='rgba(255,253,240,.16)';x.fillRect(0,0,S,S);
 const mp=(px,py)=>({x:(px-vx0)*kx,y:(py-vy0)*ky}),dot=(q,r,fill,stroke)=>{x.beginPath();x.arc(q.x,q.y,r,0,Math.PI*2);x.fillStyle=fill;x.fill();if(stroke){x.lineWidth=1.6;x.strokeStyle=stroke;x.stroke()}};
 for(const o of places)dot(mp(o.px,o.py),3.6,'#ffffff','#8985ed');
 for(const n of npcActors)dot(mp(n.px,n.py),2.6,'#ffb86b');
 remote.forEach(r=>{if(!r.space||r.space==='plaza')dot(mp(r.px??.5,r.py??.7),3,'#5cc9a1','#fff')});
 const me=mp(player.px,player.py),pu=(performance.now()/900)%1;
 x.beginPath();x.arc(me.x,me.y,5+pu*8,0,Math.PI*2);x.strokeStyle='rgba(137,133,237,'+(1-pu)*.7+')';x.lineWidth=2;x.stroke();
 dot(me,5,'#8985ed','#fff');
 x.restore();
}
/* ---- NPC 대화 ---- */
const FX_LINES=['여기서 사진 찍어도 돼요? 📸','분수 앞이 포토 스팟이에요!','오늘 빛이 정말 예뻐요 ✨','카메라 구경하러 가요!','같이 사진 찍을래요?','카페에서 잠깐 쉬었다 갈까요? ☕','새 카메라 샀어요! 📷','광장에 사람이 많아졌네요'];
function fxNpcChat(dt){
 FX.chat=(FX.chat===undefined?4:FX.chat)-dt;
 if(FX.chat>0||spaceOpen||!started)return;
 FX.chat=9+Math.random()*8;
 const a=npcActors[Math.floor(Math.random()*npcActors.length)],line=FX_LINES[Math.floor(Math.random()*FX_LINES.length)];
 a.say=line;a.sayUntil=Date.now()+3600;
 try{appendChat(a.name.replace(' · NPC',''),line)}catch(e){}
}
/* =================== /MOTION PATCH v2 =================== */
"""

rep("/* =================== /MOTION PATCH v1 =================== */\n",
    "/* =================== /MOTION PATCH v1 =================== */\n" + BLOCK2, 1)

# Use the newly added character and interior assets in the current project.
for old, new in [
    ("'npc_girl_walk.png','npc_boy_walk.png'",
     "'npc_girl_walk.png','camera_club_boy_fullbody_poses_strip.png','camera_club_fox_fullbody_poses_strip.png'"),
    ("bg:'img/space_camera_store.png'", "bg:'img/camera_club_interior_camera_shop.png'"),
    ("bg:'img/space_coffee_shop.png'", "bg:'img/camera_club_interior_cafe.png'"),
    ("bg:'img/space_my_home.png'", "bg:'img/camera_club_interior_my_room.png'"),
    ("bg:'img/space_photo_studio.png'", "bg:'img/camera_club_interior_photo_studio.png'"),
    ("name:'Foxy · NPC',px:.68,py:.84,image:extraCharacters[1],route:",
     "name:'Foxy · NPC',px:.68,py:.84,sheet:npcWalkSheets[2],route:"),
]:
    rep(old, new, 1)

# v1 의 fxSprite 제거 (v2 버전으로 대체)
i = s.index('function fxSprite(im,p,aw,ah,a,flip,srx,sry,fx){')
i = s.index('function fxSprite(im,p,aw,ah,a,flip,srx,sry,fx){')  # 첫 번째(v1)
j = s.index('function fxDrawDust(){')
s = s[:i] + s[j:]

# ====================================================================== 2. 이모트 래퍼
rep("function emote(value){player.emote=value;", "function _emote(value){player.emote=value;", 1)

# ====================================================================== 3. 기존 함수 연결
# 3-1 광장 캐릭터: 보정(dy,k) + 발 위치 보정 + 포즈
rep_in('function drawWorldActor(', 'function drawWalkingNPC(', [
    ("const p=worldScreen(px,py);\n", "const pc=fxCal('plaza'),p=worldScreen(px,py);p.y+=pc.dy*h;\n"),
    ("const ah=Math.max(54,Math.min(h*.17,130));\n", "const ah=Math.max(54,Math.min(h*.17,130))*pc.k;\n"),
    ("fxSprite(im,p,aw,ah,a,facing==='left',aw*.27,ah*.055,fx);", "const lh=fxSprite(im,p,aw,ah,a,facing==='left',aw*.27,ah*.055,fx)||ah;"),
    ("rounded(p.x-mw/2,p.y-ah-14,mw,18,9,'#fffdf0ee');", "rounded(p.x-mw/2,p.y-lh-14,mw,18,9,'#fffdf0ee');"),
    ("ctx.fillText(name,p.x,p.y-ah-5);", "ctx.fillText(name,p.x,p.y-lh-5);"),
    ("ctx.fillText(emote,p.x,p.y-ah-28)", "ctx.fillText(emote,p.x,p.y-lh-28)"),
    ("rounded(p.x-bw/2,p.y-ah-56,bw,24,8,'#fffdf2');", "rounded(p.x-bw/2,p.y-lh-56,bw,24,8,'#fffdf2');"),
    ("ctx.fillText(bubbleText,p.x,p.y-ah-44)", "ctx.fillText(bubbleText,p.x,p.y-lh-44)"),
])

# 3-2 NPC (스프라이트 시트 / 단일 이미지)
rep("drawWorldActor(actor.px,actor.py,actor.image,actor.name,'','',actor.facing,'n:'+actor.name)",
    "drawWorldActor(actor.px,actor.py,actor.image,actor.name,'',actor.sayUntil>Date.now()?actor.say:'',actor.facing,'n:'+actor.name)", 1)
rep_in('function drawWalkingNPC(', 'function draw(){', [
    ("const sheet=actor.sheet,p=worldScreen(actor.px,actor.py);", "const sheet=actor.sheet,pc=fxCal('plaza'),p=worldScreen(actor.px,actor.py);p.y+=pc.dy*h;"),
    ("const height=Math.max(54,Math.min(h*.17,130)),width=height*frameWidth/frameHeight;",
     "const height=Math.max(54,Math.min(h*.17,130))*pc.k,width=height*frameWidth/frameHeight;\n const tb=trimBox(sheet),padB=tb?(tb.H-(tb.y+tb.h))/tb.H*height:0,vis=tb?tb.h/tb.H*height:height;"),
    ("const frame=Math.floor(performance.now()/150+actor.phase)%4;",
     "const frame=actor.sheet===npcWalkSheets[0]?Math.floor(performance.now()/150+actor.phase)%4:0;"),
    ("ctx.drawImage(sheet,frame*frameWidth,0,frameWidth,frameHeight,p.x-width/2,p.y-height,width,height);\n  ctx.restore();",
     "ctx.drawImage(sheet,frame*frameWidth,0,frameWidth,frameHeight,p.x-width/2,p.y-height+padB,width,height);\n  ctx.restore();"),
    ("}else ctx.drawImage(sheet,frame*frameWidth,0,frameWidth,frameHeight,p.x-width/2,p.y-height,width,height);",
     "}else ctx.drawImage(sheet,frame*frameWidth,0,frameWidth,frameHeight,p.x-width/2,p.y-height+padB,width,height);"),
    ("rounded(p.x-labelWidth/2,p.y-height-14,labelWidth,18,9,'#fffdf0ee');", "rounded(p.x-labelWidth/2,p.y-vis-14,labelWidth,18,9,'#fffdf0ee');"),
    ("ctx.fillText(actor.name,p.x,p.y-height-5);",
     "ctx.fillText(actor.name,p.x,p.y-vis-5);\n if(actor.sayUntil>Date.now()){ctx.font='700 10px Segoe UI';const bw=ctx.measureText(actor.say).width+18;rounded(p.x-bw/2,p.y-vis-56,bw,24,8,'#fffdf2');ctx.fillStyle='#41464e';ctx.fillText(actor.say,p.x,p.y-vis-44)}"),
])

# 3-3 draw(): 꾸밈 요소 / 디버그 / 포즈 이미지
rep("\n fxDrawDust();\n const actors=npcActors.map(", "\n fxDrawDust();\n fxDrawGround();\n const actors=npcActors.map(", 1)
rep("actors.sort((a,b)=>a.py-b.py).forEach(a=>a.fn());\n fxCameraEnd();",
    "actors.sort((a,b)=>a.py-b.py).forEach(a=>a.fn());\n fxDrawAmbient();\n fxDrawTags();\n if(FX.debug)fxDebugPlaza();\n fxCameraEnd();", 1)
rep("drawWorldActor(player.px,player.py,avatars[avatarIndex]||avatars[0],player.name,", "drawWorldActor(player.px,player.py,fxMeImg(),player.name,", 1)

# 3-4 실내: 격자 보정 / 발 위치 / 포즈 / 디버그
rep("img:avatars[avatarIndex]||avatars[0],name:player.name,", "img:fxMeImg(),name:player.name,", 1)
rep_in('function drawSceneAvatar(', 'function drawRoomScene(', [
    ("const tws=Math.min(48,w/16),ths=tws*.5,p={x:w/2+(gx-gy)*tws/2,y:h*.5+(gx+gy)*ths/2},",
     "const G=roomGrid(),tws=G.tws,ths=G.ths,p={x:G.cx+(gx-gy)*tws/2,y:G.cy+(gx+gy)*ths/2},"),
    ("ah=Math.min(145,h*.2),aw=", "ah=Math.min(145,h*.2)*G.k,aw="),
    ("fxSprite(im,p,aw,ah,a,!!a.flip,aw*.3,ths*.2,fx);", "const lh=fxSprite(im,p,aw,ah,a,!!a.flip,aw*.3,ths*.2,fx)||ah;"),
    ("p.y-ah-ths*.65", "p.y-lh-ths*.65"),
    ("p.y-ah-ths*.38", "p.y-lh-ths*.38"),
    ("p.y-ah-ths*.95", "p.y-lh-ths*.95"),
    ("p.y-ah-ths*1.32", "p.y-lh-ths*1.32"),
    ("p.y-ah-ths*1.02", "p.y-lh-ths*1.02"),
])
rep("actors.sort((a,b)=>a.x+a.y-b.x-b.y).forEach(a=>drawSceneAvatar(a.x,a.y,a.img,a.name,a.emote||'',a.bubble||'',a.key));\n}",
    "actors.sort((a,b)=>a.x+a.y-b.x-b.y).forEach(a=>drawSceneAvatar(a.x,a.y,a.img,a.name,a.emote||'',a.bubble||'',a.key));\n if(FX.debug)fxDebugRoom();\n}", 1)
rep("const tws=Math.min(48,w/16),ths=tws*.5,ahs=Math.min(145,h*.2);\n  return{x:w/2+(player.drawX-player.drawY)*tws/2,y:h*.5+(player.drawX+player.drawY)*ths/2-ahs*.5};",
    "const G=roomGrid(),ahs=Math.min(145,h*.2)*G.k;\n  return{x:G.cx+(player.drawX-player.drawY)*G.tws/2,y:G.cy+(player.drawX+player.drawY)*G.ths/2-ahs*.5};", 1)
rep("const sw=Math.min(48,w/16),sh=sw*.5,u=2*(p.x-w/2)/sw,v=2*(p.y-h*.5)/sh;\n findPath(Math.floor((u+v)/2),Math.floor((v-u)/2));",
    "const G=roomGrid(),sw=G.tws,sh=G.ths,u=2*(p.x-G.cx)/sw,v=2*(p.y-G.cy)/sh;\n findPath(Math.round((u+v)/2),Math.round((v-u)/2));", 1)

# 3-5 점프 포즈 호핑 / 미니맵 / NPC 대화 갱신
rep("\n fxCamUpdate(dt);\n}",
    "\n const q=FX.pose,progress=q?(performance.now()-q.t0)/650:1;\n f.hop=(q&&q.i===2&&q.until>Date.now()&&progress<1)?-Math.sin(Math.max(0,progress)*Math.PI)*.14:0;\n fxCamUpdate(dt);\n fxNpcChat(dt);\n fxMiniMap();\n}", 1)
rep("function fxOverlay(){\n const tr=FX.trans;if(!tr)return;", "function fxOverlay(){\n fxDebugText();\n const tr=FX.trans;if(!tr)return;", 1)

DST.write_text(s, encoding='utf-8')
print('OK', len(s))
