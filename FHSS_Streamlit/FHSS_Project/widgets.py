"""widgets.py (Member 4) - HTML pieces + the live visual deck fed with REAL simulation signals."""
import json
import numpy as np
from theme import FONTS, COMPONENTS, P

ICON = {k: f'<svg viewBox="0 0 24 24">{v}</svg>' for k, v in {
    "wave": '<path d="M2 12c2-8 4-8 6 0s4 8 6 0 4-8 6 0"/>',
    "bolt": '<path d="M13 2L5 14h6l-1 8 8-12h-6z"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12.5l2.5 2.5 4.5-5"/>',
    "spectrum": '<path d="M4 20V12M8 20V6M12 20V10M16 20V4M20 20V14"/>',
    "grid": '<path d="M5 6h3M10 6h3M15 6h3M5 12h3M10 12h3M15 12h3M5 18h3M10 18h3M15 18h3"/>',
    "hop": '<path d="M3 17l4-10 4 10 4-10 4 10"/>',
    "fixed": '<path d="M3 12h18"/><circle cx="12" cy="12" r="2.4"/>'}.items()}

SCENARIO_TEXT = {
    "FHSS + No Jammer": "Hopping with a clean channel. Only thermal noise (AWGN) affects the bits.",
    "FHSS + Jammer": "The jammer sits on one channel. Hopping means it only hits a small share of the hops.",
    "Fixed + No Jammer": "One fixed carrier and a clean channel. Works fine, but has no protection.",
    "Fixed + Jammer": "The jammer sits on the only carrier, so most bits are corrupted."}
TIPS = {"ber": "BER = wrong bits / total bits. Link quality = (1 - BER) x 100.",
        "snr": "Waveform SNR = average transmitted sample power / AWGN sample-noise power, in dB. It is not Eb/N0."}


def info(key):
    return f'<span class="info" data-tip="{TIPS[key]}">i</span>'


def _chip(icon, text, cls=""):
    return f'<div class="chip {cls}"><i>{ICON[icon]}</i>{text}</div>'


def topbar(cfg):
    jam = cfg.get("interference_enabled")
    return ('<div class="fh"><div class="topbar">' + _chip("wave", f"SNR {cfg['snr_db']} dB")
            + _chip("grid", f"{cfg['num_bits']:,} bits", "ok") + _chip("spectrum", f"{cfg['num_frequencies']} frequencies", "vio")
            + _chip("bolt" if jam else "shield", "Jammer ON" if jam else "Jammer OFF", "bad" if jam else "ok") + "</div></div>")


def link_quality(ber):
    q = max(0.0, min(100.0, (1 - ber) * 100))
    return (f'<div class="fh"><div class="glass"><div class="lqh"><span>Link quality {info("ber")}</span><b>{q:.1f}%</b></div>'
            f'<div class="lq"><i style="width:{q:.1f}%"></i></div></div></div>')


def scenario_list(scen, selected):
    rows = ""
    for name, ber in scen.items():
        jm = " jm" if "No" not in name and "Jammer" in name else ""
        rows += (f'<div class="rw{" sel" if name == selected else ""}"><span class="ic{jm}">{ICON["hop" if name.startswith("FHSS") else "fixed"]}</span>'
                 f'<span class="nm">{name}</span><span class="ber">{ber:.2e}</span></div>')
    return (f'<div class="fh">{rows}<div class="glass detail"><span class="tg">{scen[selected]:.1e}</span>'
            f'<h4>{selected}</h4><p>{SCENARIO_TEXT[selected]}</p></div></div>')


# ------------------------------------------------------------------ real data -> visual deck
def build_visual(res, cfg, max_hops=24):
    """Takes the output of run_simulation(config) and packs a SMALL json for the animated visuals.
    Nothing is simulated here: we only slice/average the signals the other modules produced."""
    tx, ch = res["tx"], res["channel"]
    hops = np.asarray(tx["hop_indices"]).astype(int)
    rx = np.asarray(ch["received_signal"], dtype=float)
    freqs = np.asarray(tx["carrier_frequencies"], dtype=float)
    jammer_frequency = float(cfg["jammer_frequency"])
    jammer_on = bool(cfg["interference_enabled"])
    sph = len(rx) / len(tx["tx_bits"]) * cfg["bits_per_hop"]      # samples per hop (real, exact)
    nh = int(min(max_hops, len(hops)))
    L = int(round(nh * sph))
    step = max(1, L // 3000)
    jam = [
        bool(jammer_on and np.isclose(freqs[hops[h]], jammer_frequency))
        for h in range(nh)
    ]
    N = int(len(tx["carrier_frequencies"]))
    hop_of = np.minimum((np.arange(len(rx)) / sph).astype(int), len(hops) - 1)
    ch_of = hops[hop_of]
    cnt = np.maximum(np.bincount(ch_of, minlength=N), 1)
    pw = np.bincount(ch_of, weights=rx ** 2, minlength=N) / cnt
    return {"rx": [round(float(v), 3) for v in rx[:L:step]], "spp": sph / step, "hops": [int(h) for h in hops[:nh]],
            "jam": jam, "N": N, "pw": [round(float(v / max(pw.max(), 1e-12)), 3) for v in pw],
            "cj": [bool(jammer_on and np.isclose(f, jammer_frequency)) for f in freqs]}


_DECK = """<!DOCTYPE html><html><head><meta charset="utf-8"><link href="__FONTS__" rel="stylesheet"><style>
body{margin:0;font-family:'Fredoka',sans-serif;color:#3d4f4b;background:transparent}
.g{border:2px solid #e4d8bd;background:#fffaf0;border-radius:22px;padding:14px 18px;margin-bottom:12px;box-shadow:0 4px 0 #e4d8bd}
.ph{display:flex;align-items:center;gap:8px;font-size:14px;font-weight:500;color:#3d4f4b;margin-bottom:8px}
.ph svg{width:16px;height:16px;stroke:#5aa392;fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.lg{margin-left:auto}.lg b{display:inline-block;width:14px;height:2px;margin:0 6px 3px 12px}
canvas{width:100%;display:block}.duo{display:grid;grid-template-columns:1.25fr 1fr;gap:12px}.duo .g{margin:0}
svg.h{width:100%;height:auto;max-height:210px;display:block}.f{display:flex;align-items:center;gap:14px;font-size:14px;color:#3d4f4b;margin-top:6px}
button{background:#5aa392;color:#fff;border:0;border-bottom:4px solid #3f8272;border-radius:14px;padding:6px 18px;font:600 15px 'Fredoka',sans-serif;cursor:pointer}
@media(max-width:800px){.duo{grid-template-columns:1fr}}
</style></head><body>
<div class="g"><div class="ph">__WAVE__ Received signal &middot; real simulation data<span class="lg"><b style="background:#5aa392"></b>clear<b style="background:#e8736b"></b>jammed</span></div><canvas id="sc" style="height:170px"></canvas></div>
<div class="duo"><div class="g"><div class="ph">__HOP__ Hop schedule</div><svg class="h" id="hp" viewBox="0 0 700 190"></svg><div class="f"><button id="pl">Pause</button><span id="tx"></span></div></div>
<div class="g"><div class="ph">__SPEC__ Received power per channel</div><canvas id="sp" style="height:210px"></canvas></div></div>
<script>
var D=__DATA__,cur=0,bad=false,on=true,NS='http://www.w3.org/2000/svg';
function sz(c){var d=window.devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}var g=c.getContext('2d');g.setTransform(d,0,0,d,0,0);return[g,w,h]}
var ab=D.rx.map(Math.abs).sort(function(a,b){return a-b}),mx=Math.max(ab[Math.floor(ab.length*.93)],1e-9);
function scope(ts){var a=sz(document.getElementById('sc')),g=a[0],w=a[1],h=a[2],n=D.rx.length,spp=D.spp,nh=D.hops.length,ww=6*spp,sh=(ts/1000*.4*spp)%n,i0=Math.floor(sh),mid=h/2,A=h*.42/mx;
g.clearRect(0,0,w,h);g.strokeStyle='#e4d8bd';g.beginPath();g.moveTo(0,mid);g.lineTo(w,mid);g.stroke();g.lineWidth=2;g.lineJoin='round';
var px,py,off=(sh-i0)/ww*w;for(var k=0;k<=ww+1;k++){var idx=(i0+k)%n,x=k/ww*w-off,y=Math.max(3,Math.min(h-3,mid-D.rx[idx]*A)),j=D.jam[Math.floor(idx/spp)%nh];
if(k){g.strokeStyle=j?'#e8736b':'#5aa392';g.beginPath();g.moveTo(px,py);g.lineTo(x,y);g.stroke()}px=x;py=y}
g.setLineDash([3,5]);g.font='600 11px Fredoka,sans-serif';for(var q=Math.floor(sh/spp);q<=Math.floor(sh/spp)+7;q++){var bx=(q*spp-sh)/ww*w,c=D.hops[q%nh],jj=D.jam[q%nh];g.strokeStyle='#e4d8bd';g.beginPath();g.moveTo(bx,0);g.lineTo(bx,h);g.stroke();g.fillStyle=jj?'#e8736b':'#3d4f4b';g.fillText('ch '+(c+1),bx+6,14)}g.setLineDash([])}
function spec(){var a=sz(document.getElementById('sp')),g=a[0],w=a[1],h=a[2],N=D.N,bw=w/N,base=h-24,mxh=base-14;g.clearRect(0,0,w,h);g.strokeStyle='#e4d8bd';g.beginPath();g.moveTo(0,base);g.lineTo(w,base);g.stroke();g.textAlign='center';g.font='600 11px Fredoka,sans-serif';
for(var k=0;k<N;k++){var x=k*bw+bw*.2,wd=bw*.6,hh=Math.max(3,D.pw[k]*mxh*.8),j=D.cj[k],act=k==cur;g.fillStyle=j?'#e8736b':'#bfd9cf';g.fillRect(x,base-hh,wd,hh);
if(act){var s=mxh*(.8+.05*Math.random());g.shadowColor='#5aa392';g.shadowBlur=10;g.fillStyle=bad?'#e8736b':'#5aa392';g.fillRect(x+wd*.2,base-s,wd*.6,s);g.shadowBlur=0}g.fillStyle=act?'#2c4642':'#3d4f4b';g.fillText(k+1,k*bw+bw/2,h-8)}}
(function loop(t){requestAnimationFrame(loop);scope(t);spec()})(0);
var s=document.getElementById('hp'),N=D.N,X=[],Y=[];function el(t,a){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);s.appendChild(e);return e}
for(var k=0;k<N;k++){X.push(50+k*(600/Math.max(N-1,1)));Y.push(95+38*Math.sin(k*1.1))}
el('path',{d:'M'+X.map(function(x,i){return x+' '+Y[i]}).join(' L'),fill:'none',stroke:'#e4d8bd','stroke-width':3,'stroke-linecap':'round'});
var tr=el('polyline',{fill:'none',stroke:'#4aa3d8','stroke-width':3,'stroke-dasharray':'6 5'});
for(var k=0;k<N;k++){var j=D.cj[k];el('circle',{cx:X[k],cy:Y[k],r:17,fill:j?'#e8736b':'#5aa392',stroke:'#fff','stroke-width':3});var t=el('text',{x:X[k],y:Y[k]+5,'text-anchor':'middle',fill:'#fff','font-size':13,'font-weight':600,'font-family':'Fredoka,sans-serif'});t.textContent=k+1}
var dot=el('circle',{r:9,fill:'#e6c84e',stroke:'#2c4642','stroke-width':3}),i=0,pts=[];
function step(){if(!on)return;var q=i%D.hops.length,h=D.hops[q];if(q==0)pts=[];pts.push(X[h]+','+Y[h]);tr.setAttribute('points',pts.join(' '));dot.setAttribute('cx',X[h]);dot.setAttribute('cy',Y[h]);
cur=h;bad=D.jam[q];dot.setAttribute('fill',bad?'#e8736b':'#e6c84e');document.getElementById('tx').textContent='Hop '+(q+1)+' / '+D.hops.length+' \\u2192 channel '+(h+1)+(bad?' (jammed!)':'');i++}
step();setInterval(step,650);document.getElementById('pl').onclick=function(){on=!on;this.textContent=on?'Pause':'Play'};
</script></body></html>"""


def visuals_html(data):
    return (_DECK.replace("__FONTS__", FONTS).replace("__DATA__", json.dumps(data))
            .replace("__WAVE__", ICON["wave"]).replace("__HOP__", ICON["hop"]).replace("__SPEC__", ICON["spectrum"]))
