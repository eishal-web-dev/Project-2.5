"""Build the self-contained lab report from the supplied synthetic recording."""
import base64
from pathlib import Path
from scipy.io import wavfile
from echo import detect
import numpy as np
path=Path('demo/simulation.wav')
rate,a=wavfile.read(path)
r,env,lags,scores=detect(a,rate)
assert r['candidate_seconds']==2.456
bars=[]
for i,v in enumerate(env.reshape(-1,5).mean(axis=1)):
    h=max(1,86*v/env.max())
    col='#6cead1' if 40<=i<220 else '#ffc780' if 285<=i<467 else '#77889b'
    bars.append(f'<path stroke="{col}" stroke-width="1.14" d="M{1.6*i:.1f} {99-h:.1f}v{2*h:.1f}"/>')
points=' '.join(f'{i*1.8:.1f},{111-v*96:.2f}' for i,v in enumerate(scores))
doc="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Project 2.5 • Eishal / Experiment 01</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#080f19;color:#eaf3fb;font:16px/1.5 system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:32px 32px 54px}header,footer,.row{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap}
header,footer{color:#b3c4d8;font:12px monospace;letter-spacing:1.3px}header{border-bottom:1px solid #283849;padding-bottom:22px}
small,.label{font:12px/1.5 monospace;letter-spacing:1.2px;text-transform:uppercase;color:#aec1d5}
.tag{border:1px solid #68533d;padding:5px 12px;border-radius:5px;color:#ffc780;background:#251e18}
h1{font-size:clamp(42px,7vw,80px);letter-spacing:-.064em;line-height:1.04;margin:10px 0 18px}h2{font-size:21px;letter-spacing:-.5px;margin:0 0 6px}p{color:#b9c9d9;margin:8px 0;max-width:62ch}b,.mint,a{color:#6cead1}em{color:#ffc780;font-style:normal}
.hero{padding:36px 0 29px;display:grid;grid-template-columns:1fr 260px;align-items:center}
.moon{margin:auto;width:100%}.box{background:#101c2a;border:1px solid #27384c;border-radius:17px;padding:23px}
button{font:600 15px system-ui;color:#071623;background:#6cead1;cursor:pointer;border:none;border-radius:25px;padding:12px 22px;min-width:150px}button:hover{background:#9afbe7}
svg{display:block;width:100%}.stats{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid #314258;padding-top:18px;margin-top:14px;gap:10px}.stats strong{display:block;font:500 clamp(20px,3vw,32px) monospace}
.track{position:relative;margin-top:17px}.tick{display:flex;justify-content:space-between;font:11px monospace;color:#a6bacf}#marker{position:absolute;top:0;bottom:0;width:2px;background:white;box-shadow:0 0 8px #fff9}
.grid{display:grid;grid-template-columns:1.2fr 1fr;gap:16px;margin:16px 0 26px}.grid p,details p{font-size:14px}.keys{display:flex;gap:18px;font:13px monospace;flex-wrap:wrap;margin-top:14px}.keys i{font-style:normal;color:#92a7bc}
footer{margin-top:25px}details{border-top:1px solid #354253;padding-top:16px}summary{cursor:pointer}details p{max-width:85ch}
@media(max-width:680px){main{padding:20px 15px}.grid,.hero{grid-template-columns:1fr}.moon{display:none}.box{padding:16px}.stats{grid-template-columns:1fr 1fr}.stats div:last-child{grid-column:span 2}small,.label{font-size:10px}.track svg{height:108px}.keys{font-size:11px;gap:10px}header{font-size:10px}}
</style><main><header><span>EISHAL &nbsp; / &nbsp; RADIO EXPERIMENTS</span><span class="tag">SIMULATION &nbsp;·&nbsp; 01</span></header>
<section class="hero"><div><small class="mint">Peshawar &nbsp; / &nbsp; Earth–Moon–Earth</small><h1>Project 2.5</h1>
<p>Can we recover a faint copy of a Morse signal buried in noise? Listen for <b>EISHAL</b>, then its <em>quieter return</em>. Both were generated on a computer. No radio signal was transmitted.</p></div>
<svg class="moon" viewBox="0 0 260 200" aria-label="Schematic lunar round trip, not to scale"><defs><radialGradient id="m" cx=".27" cy=".3" r=".71"><stop stop-color="#e0f5f6"/><stop offset=".7" stop-color="#879cac"/><stop offset="1" stop-color="#26394e"/></radialGradient></defs>
<circle cx="158" cy="97" r="92" fill="none" stroke="#384c65" stroke-dasharray="2 6"/><circle cx="158" cy="97" r="73" fill="none" stroke="#324559"/><circle cx="158" cy="97" r="60" fill="url(#m)"/>
<g fill="#263a52" opacity=".17"><circle cx="132" cy="81" r="20"/><circle cx="151" cy="72" r="14"/><circle cx="182" cy="109" r="18"/><circle cx="137" cy="124" r="9"/><circle cx="179" cy="65" r="7"/></g>
<path d="M12 106L101 76l-9 -2m9 2-6 7" fill="none" stroke="#6cead1" stroke-width="2"/><path d="M101 117L12 106l7 5m-7-5 9-3" stroke="#ffc780" stroke-width="2" fill="none"/><circle cx="12" cy="106" r="5" fill="white"/></svg></section>
<section class="box"><div class="row"><div><small>01 &nbsp;/&nbsp; Audio envelope</small><h2>One name, two arrivals</h2></div><button id="play">▶ Play 6 seconds</button></div>
<audio controls preload="auto" src="data:audio/wav;base64,__DATA__"></audio>
<div class="keys"><span class="mint">● Reference 0.400 s</span><em>● Return 2.856 s</em><i id="timer">0.00 / 6.00 s</i></div>
<div class="track"><svg viewBox="0 0 960 198" preserveAspectRatio="none" role="img" aria-label="Amplitude of the original Morse burst and weaker delayed copy">__BARS__</svg><div id="marker"></div></div>
<div class="tick"><span>0 s</span><span>1</span><span>2</span><span>3</span><span>4</span><span>5</span><span>6 s</span></div>
<div class="stats"><div><small>Injected delay</small><strong>2.456 s</strong></div><div><small>Detected delay</small><strong class="mint">__DELAY__ s</strong></div><div><small>Peak correlation</small><strong>__SCORE__</strong></div></div></section>
<div class="grid"><section class="box"><h2>Finding the match</h2><p>The detector tried 351 possible delays. The highest peak shows where the pulse pattern lines up best.</p>
<svg viewBox="-4 0 638 175" role="img" aria-label="Correlation peak at 2.456 seconds"><path d="M0 111H630M0 44H630" stroke="#49637c" stroke-dasharray="4 6"/><polyline fill="none" stroke="#6cead1" stroke-width="2.5" points="__POINTS__"/><circle cx="230.4" cy="17.52" r="5" fill="#ffc780"/><text x="243" y="22" fill="#ffc780" font-size="18">2.456 s</text></svg><div class="tick"><span>2.20 s</span><span>2.55 s</span><span>2.90 s</span></div></section>
<section class="box"><h2>Why 2.456 seconds?</h2><p>For Peshawar on 29 December 2026 at 01:00 PKT, the estimated distance to the Moon’s centre is 369,887 km. Subtract the Moon’s mean radius and double the path for the return trip.</p><p class="label" style="color:#ffc780;margin:16px 0">736,299 km ÷ 299,792 km/s ≈ 2.456 s</p><p>That prediction set the simulated delay. The detector only received the audio and reference window. Correlation measures similarity, not the probability of a lunar origin.</p></section></div>
<details><summary>Experiment notes and next observation</summary><p>Morse letters &nbsp; E · &nbsp; I ·· &nbsp; S ··· &nbsp; H ···· &nbsp; A ·− &nbsp; L ·−·· &nbsp; / &nbsp; 40 ms per dot. The reference uses 700 Hz. The weaker copy uses 718 Hz with mild fading. The frequency difference is illustrative.</p><p>Next step: obtain an operator-approved recording with a known transmission time and received signal on one calibrated timeline. Compare the delay to the station’s predicted path and check for local reflections or recording offsets. The public <a href="https://www.camras.nl/en/visitor-info/listen-in/">CAMRAS receiver</a> may play archives. A receive-only stream alone cannot establish the round trip.</p></details>
<footer><span>PROJECT 2.5 &nbsp; / &nbsp; EISHAL</span><span>OFFLINE LAB &nbsp; · &nbsp; 16 kHz MONO</span></footer></main>
<script>
const a=document.querySelector('audio'),btn=document.querySelector('button'),t=document.querySelector('#timer'),m=document.querySelector('#marker');
a.hidden=true;
function draw(){m.style.left=(100*a.currentTime/6)+'%';t.textContent=a.currentTime.toFixed(2)+' / 6.00 s';if(!a.paused)requestAnimationFrame(draw)}
a.onplay=()=>{btn.textContent='Ⅱ Pause';draw()};a.onpause=()=>{btn.textContent=a.ended?'↻ Replay':'▶ Resume'};a.onended=()=>{btn.textContent='↻ Replay';draw()};
btn.onclick=()=>{if(!a.paused)a.pause();else a.play().catch(()=>{a.hidden=false;btn.hidden=true})};
</script></html>"""
for k,v in [('BARS',''.join(bars)),('DELAY',str(r['candidate_seconds'])),('SCORE',str(r['peak_score'])),('POINTS',points),('DATA',base64.b64encode(path.read_bytes()).decode())]:
    doc=doc.replace('__'+k+'__',v)
Path('Project_2_5.html').write_text(doc,encoding='utf8')
