#include <bits/stdc++.h>
using namespace std;
typedef unsigned char u8;
const double G = 0.1, VR = 0.3;
double CLR = 0.2, EDGE = 0.5;
struct Pad {
  int part;
  string num;
  int net;
  double x1, y1, x2, y2;
  int L;
  bool np;
  double clr;
  double cx, cy;
  bool tp = false;
  string ref;
};
struct Blk {
  double x1, y1, x2, y2;
  int L;
  function<bool(int)> ex;
  bool viaonly;
};
struct Path {
  int net;
  vector<int> c;
  vector<u8> nar;
  bool fix = false;
  double hw, hn;
  struct S {
    double x1, y1, x2, y2, h;
    int l;
  };
  vector<S> s;
  vector<pair<double, double>> v;
};
double W, H;
int NX, NY, NC;
vector<Pad> pads;
vector<string> nn;
map<string, int> nid;
map<string, array<double, 3>> pl;
map<string, array<double, 4>> cy;
vector<Blk> blk;
map<int, Path> paths;
int pidc = 0;
int net(const string& s) {
  if (!nid.count(s)) {
    nid[s] = nn.size();
    nn.push_back(s);
  }
  return nid[s];
}
inline void rot(int r, double x, double y, double& X, double& Y) {
  r /= 90;
  if (r == 0)
    X = x, Y = y;
  else if (r == 1)
    X = y, Y = -x;
  else if (r == 2)
    X = -x, Y = -y;
  else
    X = -y, Y = x;
}
inline int ix(int x, int y, int l) { return l * NX * NY + y * NX + x; }
inline double cxx(int c) { return (c % (NX * NY) % NX) * G; }
inline double cyy(int c) { return (c % (NX * NY) / NX) * G; }
inline int lay(int c) { return c / (NX * NY); }
double segd(double px, double py, double x1, double y1, double x2, double y2) {
  double dx = x2 - x1, dy = y2 - y1, L = dx * dx + dy * dy,
         t = L > 0 ? max(0., min(1., ((px - x1) * dx + (py - y1) * dy) / L)) : 0;
  return hypot(px - x1 - t * dx, py - y1 - t * dy);
}
double cr(double a, double b, double c, double d) { return a * d - b * c; }
double ssd(const Path::S& a, const Path::S& b) {
  double d1 = cr(a.x2 - a.x1, a.y2 - a.y1, b.x1 - a.x1, b.y1 - a.y1),
         d2 = cr(a.x2 - a.x1, a.y2 - a.y1, b.x2 - a.x1, b.y2 - a.y1),
         d3 = cr(b.x2 - b.x1, b.y2 - b.y1, a.x1 - b.x1, a.y1 - b.y1),
         d4 = cr(b.x2 - b.x1, b.y2 - b.y1, a.x2 - b.x1, a.y2 - b.y1);
  if (d1 * d2 < 0 && d3 * d4 < 0) return 0;
  return min({segd(a.x1, a.y1, b.x1, b.y1, b.x2, b.y2), segd(a.x2, a.y2, b.x1, b.y1, b.x2, b.y2),
              segd(b.x1, b.y1, a.x1, a.y1, a.x2, a.y2), segd(b.x2, b.y2, a.x1, a.y1, a.x2, a.y2)});
}
struct Cls {
  double hw, hn;
  bool top;
  double rip;
};
vector<Cls> cl;
template <class T>
void rrect(vector<T>& m, int l, double x1, double y1, double x2, double y2, double r, int add) {
  int a = max(0, (int)floor((x1 - r) / G)), b = min(NX - 1, (int)ceil((x2 + r) / G)),
      c = max(0, (int)floor((y1 - r) / G)), d = min(NY - 1, (int)ceil((y2 + r) / G));
  for (int y = c; y <= d; y++)
    for (int x = a; x <= b; x++) {
      double px = x * G, py = y * G, dx = max({x1 - px, 0., px - x2}), dy = max({y1 - py, 0., py - y2});
      if (r > 0 ? dx * dx + dy * dy < (r - 1e-4) * (r - 1e-4) : (dx <= 0 && dy <= 0))
        m[ix(x, y, l)] = min<int>(250, m[ix(x, y, l)] + add);
    }
}
template <class T>
void rseg(vector<T>& m, int l, const Path::S& s, double r, int add) {
  int a = max(0, (int)floor((min(s.x1, s.x2) - r) / G)), b = min(NX - 1, (int)ceil((max(s.x1, s.x2) + r) / G)),
      c = max(0, (int)floor((min(s.y1, s.y2) - r) / G)), d = min(NY - 1, (int)ceil((max(s.y1, s.y2) + r) / G));
  for (int y = c; y <= d; y++)
    for (int x = a; x <= b; x++)
      if (segd(x * G, y * G, s.x1, s.y1, s.x2, s.y2) < r - 1e-4) m[ix(x, y, l)] = min<int>(250, m[ix(x, y, l)] + add);
}
int GND, SCK;
void hard(int n, double hw, vector<u8>& m) {
  m.assign(2 * NC, 0);
  for (auto& p : pads)
    if (p.net != n || p.np)
      for (int l = 0; l < 2; l++)
        if (p.np) {
          double cx = p.cx, cy = p.cy, r = p.x2 - p.cx;
          Path::S s{cx, cy, cx, cy, 0, l};
          rseg(m, l, s, r + max(.25, .2) + hw, 1);
        } else if (p.L >> l & 1)
          rrect(m, l, p.x1, p.y1, p.x2, p.y2, hw + p.clr, 1);
  for (auto& b : blk)
    if (!b.viaonly && !b.ex(n))
      for (int l = 0; l < 2; l++)
        if (b.L >> l & 1) rrect(m, l, b.x1, b.y1, b.x2, b.y2, hw, 1);
  for (auto& q : paths)
    if (q.second.fix && q.second.net != n) {
      for (auto& s : q.second.s) rseg(m, s.l, s, s.h + hw + CLR, 1);
    }
  double e = EDGE + hw;
  for (int l = 0; l < 2; l++)
    for (int y = 0; y < NY; y++)
      for (int x = 0; x < NX; x++)
        if (x * G < e || y * G < e || x * G > W - e || y * G > H - e) m[ix(x, y, l)] = 1;
}
void hardv(int n, vector<u8>& m) {
  m.assign(2 * NC, 0);
  for (auto& p : pads) {
    double r;
    if (p.np) {
      Path::S s{p.cx, p.cy, p.cx, p.cy, 0, 0};
      rseg(m, 0, s, (p.x2 - p.cx) + .25 + VR, 1);
      continue;
    }
    r = p.net == n ? VR + .1 : VR + max(CLR, p.clr);
    rrect(m, 0, p.x1, p.y1, p.x2, p.y2, r, 1);
  }
  for (auto& b : blk)
    if (b.viaonly || !b.ex(n)) rrect(m, 0, b.x1, b.y1, b.x2, b.y2, VR, 1);
  for (auto& q : paths)
    if (q.second.fix && q.second.net != n)
      for (auto& s : q.second.s) rseg(m, 0, s, s.h + VR + CLR, 1);
  double e = EDGE + VR;
  for (int y = 0; y < NY; y++)
    for (int x = 0; x < NX; x++)
      if (x * G < e || y * G < e || x * G > W - e || y * G > H - e) m[ix(x, y, 0)] = 1;
}
struct HM {
  vector<u8> w, n, v;
};
map<int, HM> hc;
HM& hm(int n) {
  auto it = hc.find(n);
  if (it != hc.end()) return it->second;
  auto& h = hc[n];
  hard(n, cl[n].hw, h.w);
  if (cl[n].hn < cl[n].hw)
    hard(n, cl[n].hn, h.n);
  else
    h.n = h.w;
  hardv(n, h.v);
  return h;
}
void build(Path& p) {
  p.s.clear();
  p.v.clear();
  int k = p.c.size();
  if (!k) return;
  int i = 0;
  while (i < k - 1) {
    int a = p.c[i], b = p.c[i + 1];
    if (lay(a) != lay(b)) {
      p.v.push_back({cxx(a), cyy(a)});
      i++;
      continue;
    }
    int d = b - a;
    int j = i + 1;
    u8 w = p.nar[i] | p.nar[i + 1];
    while (j < k - 1 && p.c[j + 1] - p.c[j] == d && lay(p.c[j + 1]) == lay(a) && (p.nar[j] | p.nar[j + 1]) == w) j++;
    p.s.push_back({cxx(a), cyy(a), cxx(p.c[j]), cyy(p.c[j]), w ? p.hn : p.hw, lay(a)});
    i = j;
  }
  if (k == 1) p.s.push_back({cxx(p.c[0]), cyy(p.c[0]), cxx(p.c[0]), cyy(p.c[0]), p.hw, lay(p.c[0])});
}
bool conf(const Path& a, const Path& b) {
  for (auto& s : a.s)
    for (auto& t : b.s)
      if (s.l == t.l && ssd(s, t) < s.h + t.h + CLR - 1e-4) return true;
  for (auto& v : a.v)
    for (auto& t : b.s)
      if (segd(v.first, v.second, t.x1, t.y1, t.x2, t.y2) < VR + t.h + CLR - 1e-4) return true;
  for (auto& v : b.v)
    for (auto& t : a.s)
      if (segd(v.first, v.second, t.x1, t.y1, t.x2, t.y2) < VR + t.h + CLR - 1e-4) return true;
  for (auto& v : a.v)
    for (auto& u : b.v)
      if (hypot(v.first - u.first, v.second - u.second) < 2 * VR + CLR - 1e-4) return true;
  return false;
}
vector<float> hist_;
double PRES = 3;
float EXC = 9;
double KB = 3, VC = 25;
struct DSU {
  vector<int> p;
  int f(int x) {
    while (p[x] != x) x = p[x] = p[p[x]];
    return x;
  }
};
vector<vector<int>> padcells;
bool routeone(int n, vector<int>& q, bool hardall) {  // returns false if fully connected or failed (q flag)
  auto& h = hm(n);
  vector<int> pi;
  for (int i = 0; i < (int)pads.size(); i++)
    if (pads[i].net == n && !pads[i].np) pi.push_back(i);
  vector<int> pa;
  for (auto& k : paths)
    if (k.second.net == n) pa.push_back(k.first);
  int m = pi.size(), t = pa.size();
  DSU d;
  d.p.resize(m + t);
  iota(d.p.begin(), d.p.end(), 0);
  static vector<int> own;
  own.assign(2 * NC, -1);
  for (int i = 0; i < m; i++)
    for (int c : padcells[pi[i]]) {
      if (own[c] >= 0) d.p[d.f(i)] = d.f(own[c]);
      own[c] = i;
    }
  for (int i = 0; i < t; i++)
    for (int c : paths[pa[i]].c) {
      if (own[c] >= 0)
        d.p[d.f(m + i)] = d.f(own[c]);
      else
        own[c] = m + i;
    }
  bool gnd = n == GND;
  int src = -1;
  set<int> good;
  if (gnd) {  // components having via or TH pad are good
    for (int i = 0; i < m; i++)
      if (pads[pi[i]].L & 2) good.insert(d.f(i));
    for (int i = 0; i < t; i++)
      if (paths[pa[i]].v.size()) good.insert(d.f(m + i));
    for (int i = 0; i < m; i++)
      if (!good.count(d.f(i))) {
        src = d.f(i);
        break;
      }
    if (src < 0) return false;
  } else {
    map<int, int> cnt;
    for (int i = 0; i < m; i++) cnt[d.f(i)]++;
    if (cnt.size() < 2) return false;
    // start from the smallest component for locality
    int b = 1e9;
    for (auto& k : cnt)
      if (k.second < b) b = k.second, src = k.first;
    vector<int> o;
    for (auto& k : cnt)
      if (k.second == b) o.push_back(k.first);
    src = o[rand() % o.size()];
  }
  static vector<u8> sf, sn, sv;
  sf.assign(2 * NC, 0);
  sv.assign(2 * NC, 0);
  bool two = cl[n].hn < cl[n].hw;
  static vector<float> ex;
  ex.assign(2 * NC, 0);
  for (auto& k : paths) {
    auto& p = k.second;
    if (p.net == n) {
      for (auto& v : p.v) {
        Path::S s{v.first, v.second, v.first, v.second, 0, 0};
        rseg(sv, 0, s, .56, 60);
        sv[ix(round(v.first / G), round(v.second / G), 0)] = 0;
      }
      continue;
    }
    if (p.fix) continue;
    int w = max(2., 2 * cl[p.net].rip);
    for (auto& s : p.s) {
      rseg(sf, s.l, s, s.h + cl[n].hw + CLR, w);
      rseg(sv, 0, s, s.h + VR + CLR, w);
      if (p.net == SCK) {
        Path::S z = s;
        rseg(sf, 1, z, .6, 0);
      }
    }
    for (auto& v : p.v) {
      Path::S s{v.first, v.second, v.first, v.second, 0, 0};
      rseg(sf, 0, s, VR + cl[n].hw + CLR, w);
      rseg(sf, 1, s, VR + cl[n].hw + CLR, w);
      rseg(sv, 0, s, 2 * VR + CLR, w);
    }
    if (p.net == SCK || nn[p.net].find("HFX") != string::npos)
      for (auto& s : p.s)
        for (int y = max(0., (min(s.y1, s.y2) - .6) / G); y <= min(NY - 1., (max(s.y1, s.y2) + .6) / G); y++)
          for (int x = max(0., (min(s.x1, s.x2) - .6) / G); x <= min(NX - 1., (max(s.x1, s.x2) + .6) / G); x++)
            if (segd(x * G, y * G, s.x1, s.y1, s.x2, s.y2) < .6) {
              ex[ix(x, y, 1)] = EXC;
              sv[ix(x, y, 0)] = max<int>(sv[ix(x, y, 0)], 1);
            }
  }
  static vector<float> g;
  static vector<int> par;
  g.assign(2 * NC, 1e30);
  par.assign(2 * NC, -1);
  typedef pair<float, int> P;
  priority_queue<P, vector<P>, greater<P>> pq;
  for (int c = 0; c < 2 * NC; c++)
    if (own[c] >= 0 && d.f(own[c]) == src) {
      g[c] = 0;
      pq.push({0, c});
    }
  int end = -1;
  bool vend = false;
  const int dx[8] = {1, 1, 0, -1, -1, -1, 0, 1}, dy[8] = {0, 1, 1, 1, 0, -1, -1, -1};
  int N1 = NX * NY;
  while (!pq.empty()) {
    auto [f, c] = pq.top();
    pq.pop();
    if (f > g[c] + 1e-4) continue;
    if (own[c] >= 0) {
      int o = d.f(own[c]);
      if (o != src && (!gnd || good.count(o))) {
        end = c;
        break;
      }
    }
    int l = c / N1, y = c % N1 / NX, x = c % N1 % NX;
    int pd = -1;
    if (par[c] >= 0 && par[c] / N1 == l) {
      int e = c - par[c];
      for (int k = 0; k < 8; k++)
        if (dy[k] * NX + dx[k] == e) pd = k;
    }
    if (c >= 2 * NC) continue;
    // via
    int vc = c % N1;
    if (!h.v[vc] && !(cl[n].top && !gnd)) {
      double s = sv[vc] * (double)PRES * 4 + hist_[vc];
      if (hardall && sv[vc] > 1) s = 1e9;
      if (s < 1e8) {
        double ng = f + (gnd ? 8 : VC) + s;
        if (gnd) {  // finishing
          int o = ix(x, y, 1 - l);
          if (ng < g[o]) {
            g[o] = ng;
            par[o] = c;
            pq.push({(float)ng, o});
          }
        } else {
          int o = ix(x, y, 1 - l);
          if (!h.n[o] && ng < g[o]) {
            g[o] = ng;
            par[o] = c;
            pq.push({(float)ng, o});
          }
        }
      }
    }
    if (gnd && l == 1) {
      end = c;
      vend = true;
      break;
    }
    for (int k = 0; k < 8; k++) {
      int X = x + dx[k], Y = y + dy[k];
      if (X < 0 || Y < 0 || X >= NX || Y >= NY) continue;
      int o = ix(X, Y, l);
      if (h.n[o]) continue;
      if (cl[n].top && l == 1) continue;
      double st = (k & 1 ? 1.4142 : 1.);
      double cs = st * (l ? KB : 1);
      if (h.w[o]) cs *= two ? 2.5 : 1;
      cs += ex[o] * st;
      if (own[o] >= 0 && pads.size() && d.f(own[o]) == src) cs *= .5;
      if (pd >= 0) {
        int t = abs(k - pd);
        if (t > 4) t = 8 - t;
        if (t == 1)
          cs += 2;
        else if (t == 2)
          cs += 9;
        else if (t > 2)
          continue;
      }
      if (sf[o]) {
        if (hardall) continue;
        cs += st * PRES * sf[o];
      }
      cs += hist_[o] * st;
      double ng = f + cs;
      if (ng < g[o] - 1e-4) {
        g[o] = ng;
        par[o] = c;
        pq.push({(float)ng, o});
      }
    }
  }
  if (end < 0) {
    q.push_back(-1);
    if (getenv("DBG"))
      for (int i = 0; i < m; i++)
        if (d.f(i) == src)
          fprintf(stderr, "fail %s pad %s.%s at %.2f,%.2f\n", nn[n].c_str(), pads[pi[i]].ref.c_str(),
                  pads[pi[i]].num.c_str(), pads[pi[i]].cx, pads[pi[i]].cy);
    return false;
  }
  Path p;
  p.net = n;
  p.hw = cl[n].hw;
  p.hn = cl[n].hn;
  for (int c = end; c >= 0; c = par[c]) p.c.push_back(c);
  reverse(p.c.begin(), p.c.end());
  for (int c : p.c) p.nar.push_back(two && h.w[c]);
  build(p);
  vector<int> rp;
  for (auto& k : paths)
    if (k.second.net != n && !k.second.fix && conf(p, k.second)) rp.push_back(k.first);
  for (int r : rp) {
    for (int c : p.c)
      if (sf[c]) hist_[c] += .0f;
    q.push_back(paths[r].net);
    paths.erase(r);
  }
  if (rp.size())
    for (int c : p.c)
      if (sf[c]) hist_[c] += 1.0;
  paths[pidc++] = p;
  return true;
}
int main(int c, char** v) {
  if (getenv("VC")) VC = atof(getenv("VC"));
  if (getenv("EXC")) EXC = atof(getenv("EXC"));
  ifstream f("parts.txt"), g(v[1]);
  srand(c > 3 ? atoi(v[3]) : 1);
  string l;
  double lim = c > 4 ? atof(v[4]) : 50;
  getline(g, l);
  {
    stringstream s(l);
    string t;
    while (s >> t) {
      if (t == "W") s >> W;
      if (t == "H") s >> H;
    }
  }
  {
    string r;
    double x, y, o;
    while (g >> r >> x >> y >> o) pl[r] = {x, y, o};
  }
  NX = round(W / G) + 1;
  NY = round(H / G) + 1;
  NC = NX * NY;
  hist_.assign(2 * NC, 0);
  map<string, int> pid;
  net("GND");
  GND = 0;
  auto RB = [&](string r, double x1, double y1, double x2, double y2, double* b) {
    auto& q = pl.at(r);
    double X1, Y1, X2, Y2;
    rot(q[2], x1, y1, X1, Y1);
    rot(q[2], x2, y2, X2, Y2);
    b[0] = min(X1, X2) + q[0];
    b[2] = max(X1, X2) + q[0];
    b[1] = min(Y1, Y2) + q[1];
    b[3] = max(Y1, Y2) + q[1];
  };
  while (getline(f, l)) {
    stringstream s(l);
    string t, r;
    s >> t >> r;
    if (t == "PART") {
      pid[r] = pid.size();
      auto& a = cy[r];
      for (auto& z : a) s >> z;
    } else if (t == "PAD") {
      Pad p;
      string n, L;
      double x, y, hx, hy, dr;
      s >> p.num >> n >> x >> y >> hx >> hy >> L >> dr;
      double b[4];
      RB(r, x - hx, y - hy, x + hx, y + hy, b);
      p.part = pid[r];
      p.ref = r;
      p.tp = r.substr(0, 2) == "TP" || (r[0] == 'H');
      p.x1 = b[0];
      p.y1 = b[1];
      p.x2 = b[2];
      p.y2 = b[3];
      p.cx = (b[0] + b[2]) / 2;
      p.cy = (b[1] + b[3]) / 2;
      p.np = L == "N";
      p.L = L == "F" ? 1 : L == "B" ? 2 : 3;
      p.net = n == "-" ? -1 : net(n);
      p.clr = (r == "U4" || r == "U6") ? .15 : (r == "U1" ? .195 : CLR);
      pads.push_back(p);
    } else {
      string k;
      double x1, y1, x2, y2;
      s >> k >> x1 >> y1 >> x2 >> y2;
      double b[4];
      RB(r, x1, y1, x2, y2, b);
      blk.push_back({b[0], b[1], b[2], b[3], 1, [](int) { return false; }, k == "V"});
    }
  }
  SCK = net("/SD_SCK");
  for (auto& s : nn) {
    Cls k{.1, .1, false, 1};
    if (s == "GND") k = {.15, .1, true, 1};
    if (s == "+3V3") k = {.25, .1, false, 1};
    if (s == "+VBUS" || s == "+VBUSF") k = {.3, .15, false, 1};
    if (s == "+1V35") k = {.15, .1, true, 2};
    if (s.find("HFX") != string::npos) k = {.1, .1, true, 4};
    if (s == "/SD_SCK") k = {.1, .1, true, 3};
    if (s.find("USBD") != string::npos || s.find("USBCD") != string::npos || s.find("RF") != string::npos ||
        s.find("C19") != string::npos || s.find("VCC_RF") != string::npos)
      k = {.125, .125, true, 3};
    if (s.find("C19") != string::npos || s.find("VCC_RF") != string::npos) k = {.1, .1, true, 3};
    if (s.find("VREF") != string::npos) k = {.125, .1, false, 1};
    if (s.find("BP") != string::npos) k = {.1, .1, true, 2};
    cl.push_back(k);
  }
  auto has = [&](vector<string> k) {
    return [k](int n) {
      if (n == GND) return true;
      for (auto& s : k)
        if (nn[n].find(s) != string::npos) return true;
      return false;
    };
  };
  auto& u5 = pl["U5"];
  double yR = pl["J4"][1];
  blk.push_back({u5[0] - 3.6, u5[1] - 5.05, u5[0] + 3.6, u5[1] + 5.05, 3, has({}), false});
  blk.push_back({u5[0] - 5.2, u5[1] - 5.05, u5[0] + 5.2, u5[1] + 5.05, 2, has({}), false});
  blk.push_back({u5[0] + 5.0, yR - 5.6, W, yR + 5.6, 3, has({"RF", "C19"}), false});
  double b[4];
  RB("U6", -.8, -.55, .8, .55, b);
  blk.push_back({b[0], b[1], b[2], b[3], 1, [](int) { return false; }, false});
  RB("U6", -1.6, -1.35, 1.6, 1.35, b);
  blk.push_back({b[0], b[1], b[2], b[3], 1, [](int) { return false; }, true});
  RB("x1", -2.1, -1.7, 2.1, 1.7, b);
  blk.push_back({b[0], b[1], b[2], b[3], 3, has({"HFX"}), false});
  {
    auto& a = cy.at("x1");
    double c[4];
    RB("x1", a[0], a[1], a[2], a[3], c);
    int P3 = net("+3V3");
    blk.push_back({c[0] - .3, min(c[1], c[1] < 6 ? 0. : c[1]) - .3, c[2] + .1, c[3] + .3, 3,
                   [P3](int n) { return n != P3; }, false});
  }
  double y = pl["J1"][1];
  blk.push_back({5.75, y - 1.3, 14.9, y + 1.3, 2, has({}), false});
  blk.push_back({13.4, y - 1.3, 15.2, y + 2.9, 2, has({}), false});
  blk.push_back({0, y - 4.7, 6.65, y + 4.7, 1, has({}), false});
  auto fx = [&](string n, vector<array<double, 3>> q) {
    Path p;
    p.net = net(n);
    p.fix = true;
    p.hw = p.hn = q[0][2];
    for (size_t i = 0; i + 1 < q.size(); i++) {
      p.s.push_back({q[i][0], q[i][1], q[i + 1][0], q[i + 1][1], q[i + 1][2], 0});
      double L = hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]);
      for (double t = 0; t <= L; t += .05) {
        int cc = ix(round((q[i][0] + (q[i + 1][0] - q[i][0]) * t / L) / G + 1e-4),
                    round((q[i][1] + (q[i + 1][1] - q[i][1]) * t / L) / G + 1e-4), 0);
        if (p.c.empty() || p.c.back() != cc) p.c.push_back(cc);
      }
    }
    p.nar.assign(p.c.size(), 0);
    paths[pidc++] = p;
  };
  double u = .1;
  fx("/USBCD-", {{7.35, y - .75, u}, {9.0, y - .75, u}, {9.2, y - .95, u}, {9.76, y - .95, u}});
  fx("/USBCD-", {{7.35, y + .25, u},
                 {6.45, y + .25, u},
                 {6.35, y + .15, u},
                 {6.35, y - .65, u},
                 {6.45, y - .75, u},
                 {7.35, y - .75, u}});
  fx("/USBCD+", {{7.35, y + .75, u}, {9.0, y + .75, u}, {9.2, y + .95, u}, {9.76, y + .95, u}});
  fx("/USBCD+", {{7.35, y - .25, u}, {8.25, y - .25, u}, {8.4, y - .1, u}, {8.4, y + .75, u}});
  double z = pl["U4"][0];
  fx("/USBD-", {{12.04, y - .95, u},
                {z - 2.2, y - .95, u},
                {z - 1.5, y - .25, u},
                {z - .75, y - .25, u},
                {z - .5, y, u},
                {z - .5, y + 2.1, u}});
  fx("/USBD+", {{12.04, y + .95, u},
                {z - 2.2, y + .95, u},
                {z - 1.5, y + .25, u},
                {z - 1.25, y + .25, u},
                {z - 1.0, y + .5, u},
                {z - 1.0, y + 2.1, u}});
  fx("/Peripherals/GPS_RF", {{u5[0] + 4.75, yR, .4}, {u5[0] + 6.5, yR, .4}, {W - 2.54, yR, .65}});
  for (auto& p : pads) {
    vector<int> q;
    double ax = min(.12, (p.x2 - p.x1) / 2 - .08), ay = min(.12, (p.y2 - p.y1) / 2 - .08);
    bool rd = p.tp;
    if (!p.np)
      for (int l = 0; l < 2; l++)
        if (p.L >> l & 1) {
          for (int Y = ceil((p.y1 + ay) / G - 1e-6); Y * G <= p.y2 - ay + 1e-6; Y++)
            for (int X = ceil((p.x1 + ax) / G - 1e-6); X * G <= p.x2 - ax + 1e-6; X++)
              if (X >= 0 && Y >= 0 && X < NX && Y < NY &&
                  (!rd || hypot(X * G - p.cx, Y * G - p.cy) < (p.x2 - p.x1) / 2 - .12))
                q.push_back(ix(X, Y, l));
        }
    padcells.push_back(q);
  }
  vector<int> od;
  auto pr = [&](int n) {
    auto& s = nn[n];
    if (s.find("HFX") != string::npos) return 0;
    if (s == "/SD_SCK") return 1;
    if (s == "+1V35") return 2;
    if (s.find("SD_M") != string::npos) return 3;
    if (s == "GND") return 9;
    if (s == "+3V3") return 8;
    return 5;
  };
  for (int i = 0; i < (int)nn.size(); i++) od.push_back(i);
  stable_sort(od.begin(), od.end(), [&](int a, int b) { return pr(a) < pr(b); });
  auto t0 = chrono::steady_clock::now();
  auto el = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  deque<int> Q(od.begin(), od.end());
  set<int> in(od.begin(), od.end());
  long k = 0;
  int fail = 0;
  set<int> bad;
  while (!Q.empty() && el() < lim) {
    int n = Q.front();
    Q.pop_front();
    in.erase(n);
    while (el() < lim) {
      vector<int> q;
      bool r = routeone(n, q, false);
      k++;
      for (int m : q) {
        if (m < 0) {
          bad.insert(n);
          fail++;
        } else if (!in.count(m)) {
          in.insert(m);
          Q.push_back(m);
        }
      }
      if (!r) break;
    }
    PRES = min(100., 3 + k * .015);
  }
  bool conv = Q.empty();
  // polishing: reroute whole nets with everything else hard
  if (conv)
    for (int r = 0; r < 2; r++)
      for (int n : od) {
        if (el() > lim * 1.4) break;
        map<int, Path> old;
        for (auto& q : paths)
          if (q.second.net == n && !q.second.fix) old[q.first] = q.second;
        for (auto& q : old) paths.erase(q.first);
        vector<int> q;
        fill(hist_.begin(), hist_.end(), 0);
        while (routeone(n, q, true));
        if (q.size()) {
          vector<int> dl;
          for (auto& w : paths)
            if (w.second.net == n && !w.second.fix) dl.push_back(w.first);
          for (int w : dl) paths.erase(w);
          for (auto& w : old) paths[w.first] = w.second;
        }
      }
  double bl = 0, tl = 0, sk = 0;
  int nv = 0, gv = 0;
  map<string, double> bn;
  FILE* o = fopen(v[2], "w");
  for (auto& q : paths) {
    for (auto& s : q.second.s) {
      double L = hypot(s.x1 - s.x2, s.y1 - s.y2);
      (s.l ? bl : tl) += L;
      if (q.second.net == SCK) sk += L;
      if (s.l) bn[nn[q.second.net]] += L;
      if (L > 0)
        fprintf(o, "T %s %d %.3f %.3f %.3f %.3f %.3f\n", nn[q.second.net].c_str(), s.l, 2 * s.h, s.x1, s.y1, s.x2,
                s.y2);
    }
    for (auto& w : q.second.v) {
      fprintf(o, "V %s %.3f %.3f\n", nn[q.second.net].c_str(), w.first, w.second);
      (q.second.net == GND ? gv : nv)++;
    }
  }
  fclose(o);
  bad.clear();
  for (int n = 0; n < (int)nn.size(); n++) {
    vector<int> q;
    auto keep = paths;
    int pc = pidc;
    if (routeone(n, q, true) || q.size()) bad.insert(n);
    paths = keep;
    pidc = pc;
  }
  string st;
  for (int n : bad) st += nn[n] + " ";
  double miss = 0;
  for (auto& q : paths) {
    auto& nm = nn[q.second.net];
    double wt = q.second.net == SCK              ? 1
                : nm.find("HFX") != string::npos ? 1
                                                 : (nm.find("SD_M") != string::npos ? .25 : 0);
    if (wt == 0) continue;
    for (auto& s : q.second.s)
      if (s.l == 0) {
        double L = hypot(s.x2 - s.x1, s.y2 - s.y1);
        int k = max(1, (int)(L / .1));
        for (int i = 0; i <= k; i++) {
          double x = s.x1 + (s.x2 - s.x1) * i / k, y = s.y1 + (s.y2 - s.y1) * i / k;
          bool hit = false;
          for (auto& o : paths) {
            if (o.first == q.first || o.second.net == GND) continue;
            for (auto& t : o.second.s)
              if (t.l == 1 && segd(x, y, t.x1, t.y1, t.x2, t.y2) < t.h + .2 + .35) {
                hit = true;
                break;
              }
            if (!hit && o.second.net != q.second.net)
              for (auto& v : o.second.v)
                if (hypot(v.first - x, v.second - y) < VR + .2 + .25) {
                  hit = true;
                  break;
                }
            if (hit) break;
          }
          if (hit) miss += wt * L / (k + 1);
        }
      }
  }
  printf(
      "%s conv=%d left=%zu bad=[%s] routes=%ld t=%.0f top=%.0f bot=%.1f sigvias=%d gndvias=%d sck=%.1f miss=%.2f "
      "score=%.0f |",
      v[1], conv, Q.size(), st.c_str(), k, el(), tl, bl, nv, gv, sk, miss,
      tl + 3 * bl + 2 * nv + 2 * sk + (conv ? 0 : 2000) + 2000 * bad.size() + 40 * miss);
  for (auto& w : bn) printf(" %s:%.1f", w.first.c_str(), w.second);
  puts("");
}
