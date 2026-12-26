// The globe in the "Visitors" section of the home page, without a library: a satellite picture of the Earth on a
// sphere (WebGL), with the borders and a gold dot per place on top (canvas). README.md gives the sources.
import borders from './visitors-borders.json';

const RAD = Math.PI / 180;
const unit = (lon, lat) => {
  const c = Math.cos(lat * RAD);
  return [c * Math.cos(lon * RAD), c * Math.sin(lon * RAD), Math.sin(lat * RAD)];
};
const lines = (list) => list.map((flat) => {
  const pts = [unit(flat[0], flat[1])];
  for (let i = 2; i < flat.length; i += 2) {
    const [x, y, dx, dy] = [flat[i - 2], flat[i - 1], flat[i] - flat[i - 2], flat[i + 1] - flat[i - 1]];
    const steps = Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) / 2); // long lines follow the parallels
    for (let k = 1; k <= steps; k++) pts.push(unit(x + (dx * k) / steps, y + (dy * k) / steps));
  }
  return pts;
});
const solid = lines(borders.solid);
const dashed = lines(borders.dashed);

// Screen axes for a view centered on (lon, lat): right, down, towards the viewer
function view(lon, lat) {
  const [sl, cl, sp, cp] = [Math.sin(lon * RAD), Math.cos(lon * RAD), Math.sin(lat * RAD), Math.cos(lat * RAD)];
  return ([x, y, z]) => [-sl * x + cl * y, sp * cl * x + sp * sl * y - cp * z, cp * cl * x + cp * sl * y + sp * z];
}

const VERTEX = `#version 300 es
void main() {
  vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
  gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}`;
const FRAGMENT = `#version 300 es
precision highp float;
uniform sampler2D earth;
uniform vec2 middle;
uniform float radius;
uniform vec4 turn; // sine and cosine of the longitude, then of the latitude, in the middle of the view
out vec4 color;
const vec3 SUN = vec3(-0.50, 0.46, 0.73); // from the upper left, like the light on the terrain
const vec3 AIR = vec3(0.42, 0.68, 1.0);
void main() {
  vec2 p = (gl_FragCoord.xy - middle) / radius;
  float d = length(p);
  if (d > 1.12) { color = vec4(0.0); return; }
  vec2 q = p * min(1.0, 0.9995 / max(d, 0.0001));
  vec3 n = vec3(q, sqrt(1.0 - dot(q, q)));
  float sun = dot(n, SUN);
  float day = smoothstep(-0.35, 0.9, sun);
  // where this point is on the Earth
  vec3 v = vec3(-turn.x * n.x - turn.z * turn.y * n.y + turn.w * turn.y * n.z,
                 turn.y * n.x - turn.z * turn.x * n.y + turn.w * turn.x * n.z,
                 turn.w * n.y + turn.z * n.z);
  float u = atan(v.y, v.x) / 6.28318530718 + 0.5;
  float w = fract(u + 0.5) - 0.5; // the same longitude, without the jump at 180 degrees
  vec3 c = texture(earth, vec2(fwidth(u) < fwidth(w) + 0.001 ? u : w, 0.5 - asin(clamp(v.z, -1.0, 1.0)) / 3.14159265359)).rgb;
  float water = smoothstep(0.03, 0.16, c.b - max(c.r, c.g));
  c *= mix(0.55, 1.12, day);
  c += vec3(0.15, 0.14, 0.13) * water * pow(max(reflect(-SUN, n).z, 0.0), 18.0); // the sun on the sea
  c = mix(c, AIR, 0.5 * pow(1.0 - n.z, 3.0) * (0.25 + 0.75 * day));
  float inside = clamp((1.0 - d) * radius + 0.5, 0.0, 1.0);
  float halo = 0.45 * exp(-max(d - 1.0, 0.0) * 42.0) * (0.2 + 0.8 * day) * (1.0 - inside);
  color = vec4(c * inside + AIR * halo, inside + halo);
}`;

// Returns a function that draws the Earth, and answers false until the picture has arrived; null without WebGL
function painter(canvas, address, ready) {
  const gl = canvas.getContext('webgl2', { premultipliedAlpha: true, antialias: false });
  if (!gl) return null;
  const program = gl.createProgram();
  for (const [type, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, text);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) { console.warn(gl.getShaderInfoLog(shader)); return null; }
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  gl.useProgram(program);
  const at = Object.fromEntries(['middle', 'radius', 'turn'].map((name) => [name, gl.getUniformLocation(program, name)]));
  let loaded = false;
  const image = new Image();
  image.onload = () => {
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, image);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    const sharp = gl.getExtension('EXT_texture_filter_anisotropic');
    if (sharp) gl.texParameterf(gl.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    loaded = true;
    ready();
  };
  image.src = address;
  return (cx, cy, r, lon, lat) => {
    if (!loaded) return false;
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.uniform2f(at.middle, cx, canvas.height - cy);
    gl.uniform1f(at.radius, r);
    gl.uniform4f(at.turn, Math.sin(lon * RAD), Math.cos(lon * RAD), Math.sin(lat * RAD), Math.cos(lat * RAD));
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    return true;
  };
}

function globe(box) {
  const [under, canvas] = box.querySelectorAll('canvas');
  const tip = box.querySelector('[data-tip]');
  const ctx = canvas.getContext('2d');
  const places = JSON.parse(box.dataset.places).map(([name, lon, lat, visits]) => ({ name, visits, at: unit(lon, lat) }));
  const most = Math.max(...places.map((p) => p.visits), 1);
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let [lon, lat] = [-88, 28]; // starts over Houghton
  let size = 1, held = null, frame = 0, last = 0, shown = [], earth = null;

  function draw() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const [w, h] = [box.clientWidth, box.clientHeight];
    const [cx, cy, r] = [w / 2, h / 2, Math.min(w / 2 - 14, h / 2 - 22)]; // the sources are named below it
    size = r;
    for (const c of [under, canvas]) {
      if (c.width !== Math.round(w * ratio) || c.height !== Math.round(h * ratio)) {
        c.width = Math.round(w * ratio);
        c.height = Math.round(h * ratio);
      }
    }
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    ctx.clearRect(0, 0, w, h);
    if (!earth || !earth(cx * ratio, cy * ratio, r * ratio, lon, lat)) {
      ctx.beginPath();
      ctx.arc(cx, cy, r, 0, 2 * Math.PI);
      ctx.fillStyle = '#123f80';
      ctx.fill();
    }

    const toScreen = view(lon, lat);
    ctx.strokeStyle = 'rgb(255 255 255 / 0.65)';
    ctx.lineWidth = 0.8;
    ctx.lineJoin = 'round';
    for (const [set, dash] of [[solid, []], [dashed, [2.5, 2]]]) {
      ctx.setLineDash(dash);
      ctx.beginPath();
      for (const line of set) {
        let on = false;
        for (const v of line) {
          const p = toScreen(v);
          if (p[2] < 0) on = false;
          else {
            if (on) ctx.lineTo(cx + r * p[0], cy + r * p[1]);
            else ctx.moveTo(cx + r * p[0], cy + r * p[1]);
            on = true;
          }
        }
      }
      ctx.stroke();
    }
    ctx.setLineDash([]);

    shown = [];
    ctx.fillStyle = '#ffcd00';
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 1.5;
    for (const p of places) {
      const [x, y, z] = toScreen(p.at);
      if (z < 0.08) continue;
      const dot = { ...p, x: cx + r * x, y: cy + r * y, radius: (3.2 + 6 * Math.sqrt(p.visits / most)) * (r / 170) * (0.55 + 0.45 * z) };
      ctx.beginPath();
      ctx.arc(dot.x, dot.y, dot.radius, 0, 2 * Math.PI);
      ctx.fill();
      ctx.stroke();
      shown.push(dot);
    }
  }

  // Turns while it is on screen, about once a minute
  function tick(now) {
    if (last && !held) lon += ((now - last) / 1000) * 6;
    last = now;
    draw();
    frame = requestAnimationFrame(tick);
  }
  new IntersectionObserver(([entry]) => {
    cancelAnimationFrame(frame);
    last = 0;
    if (entry.isIntersecting && !still) frame = requestAnimationFrame(tick);
  }).observe(box);
  new ResizeObserver(draw).observe(box);
  // The picture is only downloaded when the globe comes near the screen
  new IntersectionObserver(([entry], self) => {
    if (!entry.isIntersecting) return;
    self.disconnect();
    earth = painter(under, box.dataset.earth, draw);
  }, { rootMargin: '800px' }).observe(box);
  // A phone may take the graphics memory back while the page is in the background
  under.addEventListener('webglcontextlost', (e) => { e.preventDefault(); earth = null; });
  under.addEventListener('webglcontextrestored', () => { earth = painter(under, box.dataset.earth, draw); });

  // Drag to turn it; point at a dot, or tap it, to see the place
  function point(e) {
    const b = canvas.getBoundingClientRect();
    const hit = shown.findLast((p) => Math.hypot(e.clientX - b.left - p.x, e.clientY - b.top - p.y) < p.radius + 4);
    tip.hidden = !hit;
    if (!hit) return;
    tip.textContent = `${hit.name}: ${hit.visits.toLocaleString('en-US')}`;
    tip.style.left = `${hit.x}px`;
    tip.style.top = `${hit.y - hit.radius - 8}px`;
  }
  canvas.addEventListener('pointerdown', (e) => {
    held = [e.clientX, e.clientY, lon, lat];
    canvas.setPointerCapture(e.pointerId);
    point(e);
  });
  canvas.addEventListener('pointermove', (e) => {
    if (held) {
      lon = held[2] - (e.clientX - held[0]) / size / RAD;
      lat = Math.max(-60, Math.min(60, held[3] + (e.clientY - held[1]) / size / RAD));
      if (still) draw();
    }
    point(e);
  });
  for (const end of ['pointerup', 'pointercancel']) canvas.addEventListener(end, () => { held = null; });
  canvas.addEventListener('pointerleave', () => { tip.hidden = true; });
}

document.querySelectorAll('[data-globe]').forEach(globe);
