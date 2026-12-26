#version 410
out vec4 O;
uniform vec2 R, tt; uniform vec3 cpos0, cpos1, cat0, cat1; uniform vec4 cq0, cq1;
uniform int NL, pass_, npass, seed; uniform vec4 Lp[6], Ld[6]; uniform vec3 Lc[6];
uniform float P0[16], P1[16];
float P[16];
const float PI = 3.14159265;
struct Hit { float t; vec3 n, alb, emi; float rough, spec; bool metal; };
uint S;
float rnd() { S = S * 747796405u + 2891336453u; uint w = ((S >> ((S >> 28u) + 4u)) ^ S) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
vec2 rnd2() { return vec2(rnd(), rnd()); }
float h1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float h1(float p) { return h1(vec2(p, p * 1.37 + 7.1)); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.1; a *= .5; } return s; }
void put(inout Hit h, float t, vec3 n, vec3 alb, float rough, float spec) { h.t = t; h.n = n; h.alb = alb; h.rough = rough; h.spec = spec; h.emi = vec3(0); h.metal = false; }
bool box(vec3 ro, vec3 rd, vec3 c, vec3 b, float tmax, out float t, out vec3 n) {
  vec3 m = 1. / rd, k = abs(m) * b, a = -m * (ro - c) - k, z = -m * (ro - c) + k;
  float tn = max(max(a.x, a.y), a.z), tf = min(min(z.x, z.y), z.z);
  if (tn > tf || tf < 1e-4) return false;
  t = tn > 1e-4 ? tn : tf; if (t >= tmax) return false;
  n = tn > 1e-4 ? -sign(rd) * step(a.yzx, a.xyz) * step(a.zxy, a.xyz) : -sign(rd) * step(z.xyz, z.yzx) * step(z.xyz, z.zxy);
  return true; }
bool ball(vec3 ro, vec3 rd, vec3 c, float r, float tmax, out float t) {
  vec3 o = ro - c; float b = dot(o, rd), q = b * b - dot(o, o) + r * r; if (q < 0.) return false;
  q = sqrt(q); t = -b - q; if (t < 1e-4) t = -b + q; return t > 1e-4 && t < tmax; }
void lamp(vec3 ro, vec3 rd, vec3 c, float r, vec3 e, inout Hit h) { float t; if (ball(ro, rd, c, r, h.t, t)) { put(h, t, normalize(ro + rd * t - c), vec3(0), 1., 0.); h.emi = e; } }
//SCENE//
void frame3(vec3 n, out vec3 a, out vec3 b) { a = normalize(abs(n.x) > .5 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))); b = cross(n, a); }
float ggx(float nh, float a) { float d = nh * nh * (a * a - 1.) + 1.; return a * a / (PI * d * d); }
vec3 brdf(Hit h, vec3 v, vec3 l) {
  vec3 H = normalize(v + l); float nl = max(dot(h.n, l), 0.), nv = max(dot(h.n, v), 1e-3), nh = max(dot(h.n, H), 0.), a = max(h.rough * h.rough, .002);
  float k = a * .5, g = 1. / ((nl * (1. - k) + k) * (nv * (1. - k) + k) * 4.); float f = pow(1. - max(dot(H, v), 0.), 5.);
  vec3 F0 = h.metal ? h.alb : vec3(h.spec); vec3 F = F0 + (1. - F0) * f * (1. - h.rough) * step(1e-4, h.spec);
  return (h.metal ? vec3(0) : h.alb * (1. - F) / PI) + F * ggx(nh, a) * g; }
#ifndef BOUNCES
#define BOUNCES 3
#endif
#ifndef SKY
#define SKY(d) vec3(0)
#endif
vec3 radiance(vec3 ro, vec3 rd, float tm) {
  vec3 L = vec3(0), w = vec3(1); bool sharp = true;
  for (int b = 0; b < BOUNCES; b++) {
    Hit h; h.t = 1e4; h.emi = vec3(0); scene(ro, rd, tm, h);
    if (h.t >= 1e4) { L += w * SKY(rd); break; }
    if (sharp || b == 0) L += w * h.emi; else L += w * min(h.emi, vec3(1));
    if (h.alb == vec3(0) && h.spec == 0.) break;
    vec3 v = -rd; if (dot(h.n, v) < 0.) h.n = normalize(h.n - 1.02 * dot(h.n, v) * v);
    vec3 p = ro + rd * h.t + h.n * 2e-4;
    if (NL > 0) { int i = min(int(rnd() * float(NL)), NL - 1); vec3 u; float z = 1. - 2. * rnd(), f = 2. * PI * rnd(); u = vec3(sqrt(1. - z * z) * vec2(cos(f), sin(f)), z);
      vec3 q = Lp[i].xyz + u * Lp[i].w, d = q - p; float D = length(d); d /= D;
      if (dot(d, h.n) > 0.) { float s = 1.; if (Ld[i].w > -1.5) { float c = dot(-d, normalize(Ld[i].xyz)); s = smoothstep(Ld[i].w, Ld[i].w + (1. - Ld[i].w) * .35, c); }
        if (s > 0.) { Hit o; o.t = D - Lp[i].w * 1.05; float D0 = o.t; o.emi = vec3(0); scene(p, d, tm, o);
          if (o.t >= D0) L += w * min(brdf(h, v, d) * dot(d, h.n) * Lc[i] * s * float(NL) / (D * D), vec3(30)); } } }
    float ps = h.metal ? 1. : clamp(h.spec * 4. , 0., .5); vec3 a, c; frame3(h.n, a, c); vec2 r = rnd2();
    if (rnd() < ps) { float al = max(h.rough * h.rough, .002), ct = sqrt((1. - r.x) / (1. + (al * al - 1.) * r.x)), sn = sqrt(1. - ct * ct);
      vec3 H = normalize(a * sn * cos(2. * PI * r.y) + c * sn * sin(2. * PI * r.y) + h.n * ct); rd = reflect(-v, H); if (dot(rd, h.n) <= 0.) break;
      float f = pow(1. - max(dot(H, v), 0.), 5.); vec3 F0 = h.metal ? h.alb : vec3(h.spec); w *= (F0 + (1. - F0) * f * (1. - h.rough)) / ps; sharp = h.rough < .25; }
    else { float q = sqrt(r.x); rd = normalize(a * q * cos(2. * PI * r.y) + c * q * sin(2. * PI * r.y) + h.n * sqrt(1. - r.x)); w *= h.alb / (1. - ps); sharp = false; }
    ro = p; if (max(w.x, max(w.y, w.z)) < .01) break;
  }
  return L; }
void main() {
  S = uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(pass_) * 26699u + uint(seed) * 31337u; rnd(); rnd();
  vec3 sum = vec3(0);
  for (int i = 0; i < 8; i++) {
    float k = (float(i + pass_ * 8) + rnd()) / float(npass * 8), tm = mix(tt.x, tt.y, k);
    for (int j = 0; j < 16; j++) P[j] = mix(P0[j], P1[j], k);
    vec3 ro = mix(cpos0, cpos1, k), at = mix(cat0, cat1, k); vec4 q = mix(cq0, cq1, k);
    vec3 f = normalize(at - ro), r = normalize(cross(f, vec3(sin(q.w), cos(q.w), 0))), u = cross(r, f);
    vec2 px = (gl_FragCoord.xy + rnd2() - .5 - R * .5) / R.y;
    vec3 d = normalize(f + 2. * tan(q.x * PI / 360.) * (px.x * r + px.y * u)); vec3 fp = ro + d * q.y / dot(d, f);
    float a = 2. * PI * rnd(), l = sqrt(rnd()) * q.z; ro += (cos(a) * r + sin(a) * u) * l; d = normalize(fp - ro);
    vec3 c = radiance(ro, d, tm); if (any(isnan(c)) || any(isinf(c))) c = vec3(0); sum += min(c, vec3(60));
  }
  O = vec4(sum, 1); }
