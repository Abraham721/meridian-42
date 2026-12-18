from sim import *
r=Path('R4');out=r/'Out'
m=json.loads((r/'model.json').read_text())
def path(rings):
 return ' '.join('M'+' '.join('%.6f,%.6f'%(x,y)for x,y in p)+'Z'for p in rings)
groups={'wheel':['F16'],'fork':['F21','F17','F19'],'staff':['G09'],'fixed':['F20','F18']}
colors={'F16':'#F0BB6D','F21':'#ADC0D9','F17':'#ff4e60','F19':'#ff4e60','G09':'#62e6db','F18':'#6C83A2','F20':'#6C83A2'}
svg=''
for group,ks in groups.items():
 svg+='<g id="'+group+'">'
 for k in ks:
  svg+='<path fill-rule="evenodd" fill="'+colors[k]+'" d="'+path(m['layers'][k][0])+'"/>'
 svg+='</g>'
def arr(t):return np.round(np.c_[t[:,0]*1000,t[:,1:4]/rad,t[:,7:9]*1000],7).tolist()
tr=np.load(r/'stroke.npy')
data=[arr(tr[14200:19201:10]),arr(tr[47530:52531:10]),arr(np.load(r/'kick1.npy')[:501]),arr(np.load(r/'kick-1.npy')[:501])]
html="""<!doctype html><html lang=ko><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>MERIDIAN 42 · R4</title>
<style>*{box-sizing:border-box}body{background:#0a121e;color:#eff4fb;margin:0 auto;max-width:1150px;padding:3.5vh 4vw;font:16px/1.55 'Malgun Gothic',sans-serif}h1{letter-spacing:.12em;color:#e7c18c;font:32px Georgia}nav,footer{display:flex;flex-wrap:wrap;gap:10px}button{background:#203246;padding:11px 16px;font:inherit;color:#fff;border:0;cursor:pointer;border-radius:6px}button.active,button:hover{background:#215957;color:white}button:focus-visible{outline:2px solid white}svg{background:#0e1a2a;display:block;width:100%;max-height:52vh;margin:18px 0}input{width:100%;accent-color:#71d4c9}section{display:flex;gap:16px;flex-wrap:wrap;justify-content:space-between}b{display:block;color:#80e2d6;font:22px monospace}p{color:#bacbdc}footer{margin:12px 0}</style>
<h1>MERIDIAN 42 &nbsp; / &nbsp; R4</h1><nav id="cases"><button>첫 전진</button><button>반대쪽 전진</button><button>입구 복귀</button><button>출구 복귀</button></nav>
<svg id="field" viewBox="-9.8 4.8 9.2 5.2"><g transform="scale(1,-1)">%%svg%%</g></svg>
<section><span>경과 시간<b id="ms"></b></span><span>탈진바퀴<b id="angle"></b></span><span>포크<b id="lever"></b></span><span>입구 간격<b id="entry"></b></span><span>출구 간격<b id="exitGap"></b></span></section>
<input aria-label="접촉 시점" type=range id="timebar" min=0 max=500 value=0 step=1>
<footer><button id="play">일시 정지</button><button id="back">이전 표본</button><button id="next">다음 표본</button><button id="zoom">접점 확대</button></footer>
<p id="message"></p><p>금색은 탈진바퀴, 빨강은 팔렛, 청록은 임펄스 핀입니다. CAD 단면과 계산 궤적을 느리게 재생합니다. 하부 지지대와 롤러는 생략했습니다. 전진과 외란 복귀는 별도 시험입니다.</p>
<script>const data=%%data%%,id=x=>document.getElementById(x),btns=[...document.querySelectorAll('nav button')];let c=0,i=0,active=true,zoom=false;
function draw(){let [t,w,f,b,g,h]=data[c][i];id('timebar').value=i;
for(let [k,a,x]of [['wheel',w,-7.25],['fork',f,-4.44],['staff',b,0]])id(k).setAttribute('transform','rotate('+a+' '+x+' -7.394216341527288)');
id('field').setAttribute('viewBox',zoom?'-5.99 '+(c%2?8.565:5.84)+' .89 .46':'-9.8 4.8 9.2 5.2');
for(let [k,v,u]of [['ms',t-data[c][0][0],'ms'],['angle',w,'°'],['lever',f,'°'],['entry',Math.max(0,g),'µm'],['exitGap',Math.max(0,h),'µm']])id(k).textContent=v.toFixed(3)+' '+u;
id('message').textContent=['입구 잠금에서 출구 잠금까지 12° 전진합니다.','출구에서 해제되어 다음 입구에서 멈춥니다.','입구 정지점에서 0.4° 벗어난 포크가 1.795 ms에 돌아옵니다.','출구 정지점에서 0.4° 벗어난 포크가 1.625 ms에 돌아옵니다.'][c];
id('play').textContent=active?'일시 정지':'재생';id('zoom').textContent=zoom?'전체 보기':'접점 확대';btns.forEach((b,j)=>b.classList.toggle('active',c===j))}
btns.forEach((b,j)=>b.onclick=()=>{c=j;i=0;active=true;zoom=j>=2;draw()});id('timebar').oninput=e=>{active=false;i=Number(e.target.value);draw()};
id('play').onclick=()=>{active=!active;if(i===500)i=0;draw()};
id('zoom').onclick=()=>{zoom=!zoom;draw()};for(let [k,d]of [['back',-1],['next',1]])id(k).onclick=()=>{active=false;i=Math.min(500,Math.max(0,i+d));draw()};
draw();setInterval(()=>{if(active){i=Math.min(i+3,500);if(i===500)active=false;draw()}},25)</script></html>"""
s=html.replace('%%svg%%',svg).replace('%%data%%',json.dumps(data,separators=(',',':')))
(out/'R4_Replay.html').write_text(s,encoding='utf8')
(r/'replay.js').write_text(s.split('<script>')[1].split('</script>')[0],encoding='utf8')
assert all(len(d)==501 for d in data)
for d in data:print(d[0],d[-1])

