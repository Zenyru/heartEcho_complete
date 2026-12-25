import * as THREE from "three";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";

// The orb. Same look, colours and waves as the website's HeartSphere, rebuilt for phones:
//   - the shells share their points (6x less work for the phone)
//   - the glow is a tiny blurred copy, not a full-size one
//   - if the phone is slow, it quietly lowers the sharpness to stay smooth
//   - you can spin it with your finger
type RGB = [number, number, number];

// "top" is the upper colour of the orb, "bottom" the lower one. Values are 0–255.
const COLOR_STOPS: { at: number; top: RGB; bottom: RGB }[] = [
  { at: 100, top: [255, 60, 90], bottom: [220, 30, 170] }, //  fast heart: vivid crimson-pink → magenta
  { at: 88, top: [255, 45, 225], bottom: [130, 45, 255] }, //  settling: magenta → violet (your reference image)
  { at: 75, top: [150, 80, 255], bottom: [60, 90, 255] }, //   calmer: violet → royal blue
  { at: 62, top: [60, 210, 255], bottom: [40, 110, 255] }, //  calm: bright cyan → blue
];
const IDLE = { top: [255, 45, 225] as RGB, bottom: [115, 45, 255] as RGB };

const LAYERS = 7;

export function colorsFor(bpm: number | null): { top: RGB; bottom: RGB } {
  if (bpm === null) return IDLE;
  if (bpm >= COLOR_STOPS[0].at) return COLOR_STOPS[0];
  const last = COLOR_STOPS[COLOR_STOPS.length - 1];
  if (bpm <= last.at) return last;
  for (let i = 0; i < COLOR_STOPS.length - 1; i++) {
    const hi = COLOR_STOPS[i];
    const lo = COLOR_STOPS[i + 1];
    if (bpm <= hi.at && bpm >= lo.at) {
      const f = (hi.at - bpm) / (hi.at - lo.at);
      return { top: mix(hi.top, lo.top, f), bottom: mix(hi.bottom, lo.bottom, f) };
    }
  }
  return last;
}

function mix(a: RGB, b: RGB, f: number): RGB {
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
}


// 3D simplex noise (Ashima Arts / Stefan Gustavson, MIT licence): smooth random waves
const NOISE = /* glsl */ `
vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 mod289(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 permute(vec4 x){return mod289(((x*34.0)+1.0)*x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
float snoise(vec3 v){
  const vec2 C=vec2(1.0/6.0,1.0/3.0); const vec4 D=vec4(0.0,0.5,1.0,2.0);
  vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx);
  vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.0-g; vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy);
  vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
  i=mod289(i);
  vec4 p=permute(permute(permute(i.z+vec4(0.0,i1.z,i2.z,1.0))+i.y+vec4(0.0,i1.y,i2.y,1.0))+i.x+vec4(0.0,i1.x,i2.x,1.0));
  float n_=0.142857142857; vec3 ns=n_*D.wyz-D.xzx;
  vec4 j=p-49.0*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.0*x_);
  vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.0-abs(x)-abs(y);
  vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
  vec4 s0=floor(b0)*2.0+1.0; vec4 s1=floor(b1)*2.0+1.0; vec4 sh=-step(h,vec4(0.0));
  vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
  vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
  vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
  p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
  vec4 m=max(0.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0); m=m*m;
  return 42.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
}`;

const VERTEX = /* glsl */ `
uniform float uTime;
uniform float uPulse;
uniform float uLayer;
varying vec3 vNormal;
varying vec3 vView;
varying vec3 vObj;
${NOISE}

// Push each point out/in along its direction using two layers of noise
vec3 shape(vec3 p){
  float t = uTime * 0.3;
  float l = uLayer * 0.09; // each shell is a slightly shifted copy → layered, wispy edges
  float n = snoise(p * 1.15 + vec3(t + l, t * 0.8 - l, -t * 0.6)) * 0.24
          + snoise(p * 2.1 - vec3(t * 0.9, l * 2.0, t * 0.7)) * 0.07;
  float r = 1.0 + n + uLayer * 0.012 + uPulse * 0.04;
  return p * r;
}

void main(){
  vec3 p = normalize(position);
  vec3 displaced = shape(p);

  // Work out the bent surface's direction from two nearby points
  vec3 helper = abs(p.y) < 0.99 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0);
  vec3 t1 = normalize(cross(p, helper));
  vec3 t2 = cross(p, t1);
  float e = 0.01;
  vec3 a = shape(normalize(p + t1 * e)) - displaced;
  vec3 b = shape(normalize(p + t2 * e)) - displaced;
  vec3 n = normalize(cross(a, b));
  if (dot(n, p) < 0.0) n = -n;

  vec4 mv = modelViewMatrix * vec4(displaced, 1.0);
  vNormal = normalize(normalMatrix * n);
  vView = -mv.xyz;
  vObj = displaced;
  gl_Position = projectionMatrix * mv;
}`;

const FRAGMENT = /* glsl */ `
uniform vec3 uTop;
uniform vec3 uBottom;
uniform float uPulse;
uniform float uLayer;
uniform float uLayers;
uniform float uTime;
varying vec3 vNormal;
varying vec3 vView;
varying vec3 vObj;

void main(){
  // Bright where the surface is edge-on to you (the rim), see-through in the middle
  float facing = abs(dot(normalize(vNormal), normalize(vView)));
  float rim = pow(1.0 - facing, 1.6);

  // Fine streaks running around the shell, like the reference's silky texture
  float streak = 0.8 + 0.2 * sin(vObj.y * 140.0 + vObj.x * 20.0 + uLayer * 2.1);

  // Colour: top colour above, bottom colour below
  float g = -vView.y + 0.35 * vView.x; // up and to the left on screen
  vec3 col = mix(uBottom, uTop, smoothstep(-1.0, 0.9, g));

  float layerFade = 1.0 - 0.6 * uLayer / uLayers;
  float alpha = (0.26 + 0.85 * rim) * streak * layerFade * (1.0 + 0.06 * uPulse) * 0.62;
  gl_FragColor = vec4(col * alpha * 1.3, alpha);
}`;


const GLOW = 56; // the blurred copy is only this many pixels wide

export class Orb {
  bpm: number | null = null;
  paused = false;
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
  private group = new THREE.Group();
  private materials: THREE.ShaderMaterial[] = [];
  private geometry: THREE.BufferGeometry;
  private top = new THREE.Color();
  private bottom = new THREE.Color();
  private target = new THREE.Color();
  private glow: CanvasRenderingContext2D;
  private frame = 0;
  private last = performance.now();
  private lastBeat = -1e4;
  private clock = 0;
  private speed = 1;
  private spin = { x: 0, y: 0, vx: 0, vy: 0, held: false, px: 0, py: 0 };
  private slow = 0;
  private frames = 0;
  private ratio: number;
  private calmMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  constructor(
    private host: HTMLElement,
    glowCanvas: HTMLCanvasElement,
    private size: number,
  ) {
    this.renderer = new THREE.WebGLRenderer({ antialias: false, alpha: true, powerPreference: "high-performance" });
    this.ratio = Math.min(devicePixelRatio || 1, 2);
    this.renderer.setPixelRatio(this.ratio);
    this.renderer.setSize(size, size);
    this.renderer.setClearColor(0, 0);
    host.appendChild(this.renderer.domElement);
    glowCanvas.width = glowCanvas.height = GLOW;
    this.glow = glowCanvas.getContext("2d")!;

    this.camera.position.z = 5.4;
    this.scene.add(this.group);
    const c = colorsFor(null);
    this.top.setRGB(c.top[0] / 255, c.top[1] / 255, c.top[2] / 255, THREE.LinearSRGBColorSpace);
    this.bottom.setRGB(c.bottom[0] / 255, c.bottom[1] / 255, c.bottom[2] / 255, THREE.LinearSRGBColorSpace);

    const ball = new THREE.IcosahedronGeometry(1, 26);
    ball.deleteAttribute("uv");
    ball.deleteAttribute("normal");
    this.geometry = mergeVertices(ball, 1e-4);
    ball.dispose();
    for (let i = 0; i < LAYERS; i++) {
      const m = new THREE.ShaderMaterial({
        vertexShader: VERTEX,
        fragmentShader: FRAGMENT,
        uniforms: {
          uTime: { value: 0 },
          uPulse: { value: 0 },
          uLayer: { value: i },
          uLayers: { value: LAYERS },
          uTop: { value: this.top },
          uBottom: { value: this.bottom },
        },
        transparent: true,
        depthWrite: false,
        side: THREE.DoubleSide,
        blending: THREE.AdditiveBlending,
      });
      this.materials.push(m);
      const mesh = new THREE.Mesh(this.geometry, m);
      mesh.frustumCulled = false;
      this.group.add(mesh);
    }
    this.frame = requestAnimationFrame(this.draw);
  }

  beat() {
    this.lastBeat = performance.now();
  }

  // ---- spinning it with a finger ----
  hold(x: number, y: number) {
    Object.assign(this.spin, { held: true, px: x, py: y, vx: 0, vy: 0 });
  }
  drag(x: number, y: number) {
    const s = this.spin;
    if (!s.held) return;
    s.vy = (x - s.px) * 0.008;
    s.vx = (y - s.py) * 0.008;
    s.y += s.vy;
    s.x += s.vx;
    s.px = x;
    s.py = y;
  }
  letGo() {
    this.spin.held = false;
  }

  private draw = (now: number) => {
    this.frame = requestAnimationFrame(this.draw);
    const gap = now - this.last;
    this.last = now;
    if (this.paused || document.hidden) return;
    const dt = Math.min(gap / 1000, 0.05);
    this.keepSmooth(gap);

    // faster heart → slightly faster waves (changes gently)
    const wanted = 0.7 + 0.3 * ((this.bpm ?? 60) / 70);
    this.speed += (wanted - this.speed) * (1 - Math.exp(-dt * 0.8));
    this.clock += dt * this.speed * (this.calmMotion ? 0.15 : 1);

    // one soft swell per heartbeat: out over 150 ms, back over 450 ms
    const d = now - this.lastBeat;
    const pulse = d < 150 ? Math.sin((d / 150) * (Math.PI / 2)) ** 2 : d < 600 ? Math.cos(((d - 150) / 450) * (Math.PI / 2)) ** 2 : 0;

    const c = colorsFor(this.bpm);
    const f = 1 - Math.exp(-dt * 1.8);
    const mixTo = (col: THREE.Color, to: RGB) => col.lerp(this.target.setRGB(to[0] / 255, to[1] / 255, to[2] / 255, THREE.LinearSRGBColorSpace), f);
    mixTo(this.top, c.top);
    mixTo(this.bottom, c.bottom);

    for (const m of this.materials) {
      m.uniforms.uTime.value = this.clock;
      m.uniforms.uPulse.value = pulse;
    }

    const s = this.spin;
    if (!s.held) {
      const slow = Math.exp(-dt * 1.6);
      s.vx *= slow;
      s.vy *= slow;
      s.x = (s.x + s.vx) * Math.exp(-dt * 0.5); // leans back upright by itself
      s.y += s.vy;
    }
    this.group.rotation.y = this.clock * 0.25 + s.y;
    this.group.rotation.x = 0.3 + Math.sin(this.clock * 0.2) * 0.2 + s.x;
    this.renderer.render(this.scene, this.camera);

    this.glow.clearRect(0, 0, GLOW, GLOW);
    this.glow.filter = "blur(2.5px)";
    this.glow.drawImage(this.renderer.domElement, 0, 0, GLOW, GLOW);
  };

  // too many slow frames → draw a little less sharp
  private keepSmooth(gap: number) {
    if (gap > 250) return; // the app was in the background
    this.frames++;
    if (gap > 24) this.slow++;
    if (this.frames < 90) return;
    if (this.slow > 45 && this.ratio > 1) {
      this.ratio = Math.max(1, this.ratio - 0.5);
      this.renderer.setPixelRatio(this.ratio);
      this.renderer.setSize(this.size, this.size);
    }
    this.frames = this.slow = 0;
  }

  dispose() {
    cancelAnimationFrame(this.frame);
    this.materials.forEach((m) => m.dispose());
    this.geometry.dispose();
    this.renderer.dispose();
    this.host.removeChild(this.renderer.domElement);
  }
}
