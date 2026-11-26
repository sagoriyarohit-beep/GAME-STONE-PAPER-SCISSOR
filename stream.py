import json
import random

import streamlit as st
import streamlit.components.v1 as components

# ---------------------------------------------------------------- config
st.set_page_config(page_title="Stone Paper Scissors", page_icon="🎮", layout="centered")

CHOICES = ["stone", "paper", "scissors"]
EMOJI = {"stone": "🪨", "paper": "📄", "scissors": "✂️"}
BEATS = {"stone": "scissors", "paper": "stone", "scissors": "paper"}  # key beats value
TOTAL_ATTEMPTS = 3

# ---------------------------------------------------------------- styling
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Outfit:wght@400;600;800&display=swap');

:root { --cyan:#29e0ff; --pink:#ff3d81; --gold:#ffcf4a; --text:#eef0ff; }

.stApp {
  background:
    radial-gradient(1100px 560px at 12% -10%, #2d1c70 0%, transparent 60%),
    radial-gradient(900px 480px at 100% 8%, #5c1347 0%, transparent 55%),
    #0d0e29;
  color: var(--text);
  font-family: 'Outfit', sans-serif;
}
header[data-testid="stHeader"], footer, #MainMenu { visibility: hidden; }
.block-container { max-width: 880px; padding-top: 1.6rem; }

.game-title {
  font-family: 'Bungee', sans-serif;
  font-size: clamp(2rem, 6.5vw, 3.6rem);
  line-height: 1.05;
  margin: 0;
  background: linear-gradient(90deg, var(--cyan), var(--gold) 50%, var(--pink));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.game-sub { color: #b9bde6; margin: .4rem 0 1.2rem; font-size: 1.05rem; }

.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: .7rem; margin: .4rem 0 1rem; }
.stat {
  background: rgba(255,255,255,.06);
  border: 1px solid rgba(255,255,255,.14);
  border-radius: 16px; padding: .7rem .5rem; text-align: center;
  backdrop-filter: blur(6px);
}
.stat .v { font-family: 'Bungee', sans-serif; font-size: 1.5rem; }
.stat .l { font-size: .85rem; color: #aeb3e0; }
.stat.win .v { color: var(--cyan); }
.stat.lose .v { color: var(--pink); }
.stat.tie .v { color: var(--gold); }
.dots { letter-spacing: .25rem; color: var(--gold); }

.verdict {
  font-family: 'Bungee', sans-serif;
  text-align: center; font-size: clamp(1.4rem, 4.5vw, 2.1rem);
  padding: .8rem 1rem; border-radius: 18px; margin: .6rem 0 1rem;
  border: 1px solid rgba(255,255,255,.18);
}
.verdict.win  { background: rgba(41,224,255,.12);  color: var(--cyan); box-shadow: 0 0 40px rgba(41,224,255,.25); }
.verdict.lose { background: rgba(255,61,129,.12);  color: var(--pink); box-shadow: 0 0 40px rgba(255,61,129,.25); }
.verdict.tie  { background: rgba(255,207,74,.12);  color: var(--gold); box-shadow: 0 0 40px rgba(255,207,74,.22); }
.final { text-align: center; color: #cfd3ff; margin-bottom: .8rem; font-size: 1.1rem; }

div.stButton > button {
  height: 4.2rem; border-radius: 18px;
  border: 1px solid rgba(255,255,255,.2);
  background: rgba(255,255,255,.07);
  transition: transform .15s ease, box-shadow .15s ease, border-color .15s ease;
}
div.stButton > button p { color: #fff; font-family: 'Outfit', sans-serif; font-weight: 800; font-size: 1.15rem; }
div.stButton > button:hover:not(:disabled) {
  transform: translateY(-3px); border-color: var(--cyan);
  box-shadow: 0 10px 30px rgba(41,224,255,.25);
}
div.stButton > button:active:not(:disabled) { transform: translateY(0) scale(.98); }
div.stButton > button:focus-visible { outline: 3px solid var(--gold); outline-offset: 2px; }
div.stButton > button:disabled { opacity: .35; }

@media (max-width: 560px) { .stats { grid-template-columns: repeat(2, 1fr); } }
@media (prefers-reduced-motion: reduce) { div.stButton > button { transition: none; } }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- 3D scene (three.js)
SCENE_HTML = """
<!DOCTYPE html>
<html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Bungee&family=Outfit:wght@600;800&display=swap" rel="stylesheet">
<style>
  html, body { margin:0; height:100%; background:transparent; overflow:hidden; font-family:'Outfit',sans-serif; }
  #c { position:relative; width:100%; height:380px; }
  .tag { position:absolute; bottom:10px; text-align:center; color:#fff; font-weight:800; font-size:1.05rem;
         padding:.35rem .9rem; border-radius:999px; background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.2); }
  .tag small { display:block; font-weight:600; opacity:.75; font-size:.8rem; }
  #l { left:6%; border-color:#29e0ff; }
  #r { right:6%; border-color:#ff3d81; }
  #err { color:#cfd3ff; text-align:center; padding-top:140px; }
</style></head>
<body>
<div id="c"></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
(function () {
  const D = __DATA__;
  const el = document.getElementById('c');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch (e) {
    el.innerHTML = '<div id="err">3D view is not supported in this browser.</div>';
    return;
  }
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  el.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);

  scene.add(new THREE.AmbientLight(0xffffff, 0.55));
  const key = new THREE.DirectionalLight(0xffffff, 0.9); key.position.set(3, 5, 6); scene.add(key);
  const cy = new THREE.PointLight(0x29e0ff, 1.5, 16); cy.position.set(-5, 2, 3); scene.add(cy);
  const pk = new THREE.PointLight(0xff3d81, 1.5, 16); pk.position.set(5, 2, 3); scene.add(pk);

  function mat(color, o) {
    return new THREE.MeshStandardMaterial(Object.assign({ color: color, roughness: 0.5, metalness: 0.1, transparent: true }, o || {}));
  }

  function build(kind) {
    const g = new THREE.Group();
    if (kind === 'stone') {
      g.add(new THREE.Mesh(new THREE.IcosahedronGeometry(1.15, 1), mat(0x8e98ad, { flatShading: true, roughness: 0.85 })));
    } else if (kind === 'paper') {
      g.add(new THREE.Mesh(new THREE.BoxGeometry(1.5, 2, 0.06), mat(0xf6f1e4, { roughness: 0.9 })));
      for (let i = 0; i < 5; i++) {
        const line = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.04, 0.02), mat(0x8fa3c7));
        line.position.set(0, 0.6 - i * 0.3, 0.04);
        g.add(line);
      }
    } else {
      const blade = mat(0xdfe7f2, { metalness: 0.9, roughness: 0.2 });
      const handle = mat(0xff3d81, { roughness: 0.4 });
      [1, -1].forEach(function (s) {
        const arm = new THREE.Group();
        const b = new THREE.Mesh(new THREE.BoxGeometry(0.22, 1.7, 0.07), blade); b.position.y = 0.85; arm.add(b);
        const h = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.075, 12, 28), handle); h.position.y = -0.45; arm.add(h);
        arm.rotation.z = s * 0.28;
        g.add(arm);
      });
      const pin = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.2, 16), mat(0xffcf4a, { metalness: 0.8 }));
      pin.rotation.x = Math.PI / 2; g.add(pin);
      g.position.y = -0.45;
    }
    const wrap = new THREE.Group();
    wrap.add(g);
    return wrap;
  }

  function ring(color) {
    const r = new THREE.Mesh(
      new THREE.TorusGeometry(1.5, 0.035, 8, 72),
      new THREE.MeshBasicMaterial({ color: color, transparent: true, opacity: 0.85 })
    );
    r.rotation.x = Math.PI / 2;
    r.position.y = -1.55;
    scene.add(r);
    return r;
  }

  function setOpacity(obj, v) {
    obj.traverse(function (o) { if (o.material) o.material.opacity = v; });
  }

  const items = [];
  if (D.mode === 'idle') {
    ['stone', 'paper', 'scissors'].forEach(function (k, i) {
      const obj = build(k); const x = (i - 1) * 3.3;
      obj.position.x = x; scene.add(obj);
      items.push({ obj: obj, ring: null, x: x, fromX: x, s: 1, s0: 1, phase: i * 2.1, winner: false });
    });
  } else {
    const o = D.outcome;
    const defs = [
      { kind: D.user, x: -2.7, color: 0x29e0ff, who: 'user' },
      { kind: D.comp, x: 2.7, color: 0xff3d81, who: 'comp' }
    ];
    defs.forEach(function (d, i) {
      const obj = build(d.kind); scene.add(obj);
      const won = (o === 'win' && d.who === 'user') || (o === 'lose' && d.who === 'comp');
      const lost = (o === 'win' && d.who === 'comp') || (o === 'lose' && d.who === 'user');
      const rc = o === 'tie' ? 0xffcf4a : (won ? 0xffcf4a : d.color);
      if (lost) setOpacity(obj, 0.45);
      items.push({
        obj: obj, ring: ring(rc), x: d.x, fromX: 0, s: won ? 1.25 : (lost ? 0.8 : 1), s0: 0.01,
        phase: i * 1.7, winner: won
      });
    });
    const l = document.createElement('div'); l.id = 'l'; l.className = 'tag';
    l.innerHTML = 'You<small>' + D.user + '</small>';
    const r = document.createElement('div'); r.id = 'r'; r.className = 'tag';
    r.innerHTML = 'Computer<small>' + D.comp + '</small>';
    el.appendChild(l); el.appendChild(r);
  }

  // particles
  const N = 160, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    pos[i * 3] = (Math.random() - 0.5) * 18;
    pos[i * 3 + 1] = (Math.random() - 0.5) * 10;
    pos[i * 3 + 2] = (Math.random() - 0.5) * 8 - 1;
  }
  const pg = new THREE.BufferGeometry();
  pg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const particles = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xffffff, size: 0.05, transparent: true, opacity: 0.6 }));
  scene.add(particles);

  function resize() {
    const w = el.clientWidth, h = el.clientHeight;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.position.set(0, 0.6, w < 520 ? 12 : 8.2);
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
  }
  window.addEventListener('resize', resize);
  resize();

  const t0 = performance.now();
  function frame(now) {
    const t = (now - t0) / 1000;
    const p = reduce ? 1 : Math.min(t / 1.1, 1);
    const e = 1 - Math.pow(1 - p, 3);
    items.forEach(function (it) {
      const x = it.fromX + (it.x - it.fromX) * e;
      let s = it.s0 + (it.s - it.s0) * e;
      if (it.winner && !reduce) s *= 1 + 0.04 * Math.sin(t * 3);
      it.obj.position.x = x;
      it.obj.position.y = reduce ? 0 : Math.sin(t * 1.6 + it.phase) * 0.14;
      it.obj.rotation.y = reduce ? it.phase : t * 0.9 + it.phase;
      it.obj.rotation.x = reduce ? 0 : Math.sin(t * 0.7 + it.phase) * 0.25;
      it.obj.scale.setScalar(s);
      if (it.ring) { it.ring.position.x = x; it.ring.scale.setScalar(Math.max(s, 0.01)); }
    });
    if (!reduce) particles.rotation.y = t * 0.03;
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
})();
</script>
</body></html>
"""


def render_scene(mode, user="", comp="", outcome=""):
    data = json.dumps({"mode": mode, "user": user, "comp": comp, "outcome": outcome})
    components.html(SCENE_HTML.replace("__DATA__", data), height=390)


# ---------------------------------------------------------------- state
def fresh_state():
    return {
        "count": TOTAL_ATTEMPTS,
        "user_choice": "",
        "computer_choice": "",
        "outcome": "",
        "score": {"win": 0, "lose": 0, "tie": 0},
    }


for k, v in fresh_state().items():
    st.session_state.setdefault(k, v)


def play(choice):
    if st.session_state.count <= 0:
        return
    com = random.choice(CHOICES)
    if com == choice:
        outcome = "tie"
    elif BEATS[choice] == com:
        outcome = "win"
    else:
        outcome = "lose"
    st.session_state.user_choice = choice
    st.session_state.computer_choice = com
    st.session_state.outcome = outcome
    st.session_state.score[outcome] += 1
    st.session_state.count -= 1


def reset():
    st.session_state.update(fresh_state())


# ---------------------------------------------------------------- UI
st.markdown('<h1 class="game-title">Stone Paper Scissors</h1>', unsafe_allow_html=True)
st.markdown('<p class="game-sub">Beat the computer in three rounds.</p>', unsafe_allow_html=True)

score = st.session_state.score
dots = "●" * st.session_state.count + "○" * (TOTAL_ATTEMPTS - st.session_state.count)
st.markdown(
    f"""
<div class="stats">
  <div class="stat"><div class="v dots">{dots}</div><div class="l">Attempts left</div></div>
  <div class="stat win"><div class="v">{score['win']}</div><div class="l">Wins</div></div>
  <div class="stat lose"><div class="v">{score['lose']}</div><div class="l">Losses</div></div>
  <div class="stat tie"><div class="v">{score['tie']}</div><div class="l">Ties</div></div>
</div>
""",
    unsafe_allow_html=True,
)

# 3D arena
if st.session_state.computer_choice:
    render_scene(
        "result",
        st.session_state.user_choice,
        st.session_state.computer_choice,
        st.session_state.outcome,
    )
    text = {"win": "You win!", "lose": "Computer wins!", "tie": "It's a tie!"}[st.session_state.outcome]
    st.markdown(f'<div class="verdict {st.session_state.outcome}">{text}</div>', unsafe_allow_html=True)
else:
    render_scene("idle")

over = st.session_state.count <= 0

if over:
    if score["win"] > score["lose"]:
        final = "🏆 Final result: you won the match."
    elif score["win"] < score["lose"]:
        final = "💻 Final result: the computer won the match."
    else:
        final = "🤝 Final result: the match ended in a draw."
    st.markdown(f'<div class="final">{final}</div>', unsafe_allow_html=True)
    st.button("🔄 Play again", on_click=reset, use_container_width=True)
else:
    cols = st.columns(3)
    for col, c in zip(cols, CHOICES):
        with col:
            st.button(f"{EMOJI[c]} {c.capitalize()}", key=f"play_{c}", on_click=play, args=(c,), use_container_width=True)



            # GAME-STONE-PAPER-SCISSOR