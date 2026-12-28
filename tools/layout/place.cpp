#include <bits/stdc++.h>
using namespace std;
struct Pad {
  string num;
  int net;
  double x, y, hx, hy;
  string L;
};
struct Part {
  string ref;
  double c[4];
  vector<Pad> p;
  double x = 0, y = 0;
  int r = 0;
  double m = 0.12;
  int grp = 0;
};
vector<Part> P;
map<string, int> id;
vector<string> nn;
map<string, int> nid;
struct Ref {
  int a, b;
};
struct Edge {
  double x1, y1, x2, y2;
  int net;
};
vector<vector<Ref>> nets;
vector<double> nw, cw;
struct Link {
  int a, ap, b, bp;
  double w;
};
vector<Link> links;
vector<vector<int>> pn, pl;
double W, H;
int sdTop;
mt19937_64 rg;
double U() { return uniform_real_distribution<double>(0, 1)(rg); }
inline void rot(int r, double x, double y, double& X, double& Y) {
  if (r == 0)
    X = x, Y = y;
  else if (r == 1)
    X = y, Y = -x;
  else if (r == 2)
    X = -x, Y = -y;
  else
    X = -y, Y = x;
}
inline void pp(int a, int k, double& X, double& Y) {
  rot(P[a].r, P[a].p[k].x, P[a].p[k].y, X, Y);
  X += P[a].x;
  Y += P[a].y;
}
void box(int a, double* b) {
  double x1, y1, x2, y2;
  auto& q = P[a];
  rot(q.r, q.c[0], q.c[1], x1, y1);
  rot(q.r, q.c[2], q.c[3], x2, y2);
  b[0] = min(x1, x2) + q.x;
  b[2] = max(x1, x2) + q.x;
  b[1] = min(y1, y2) + q.y;
  b[3] = max(y1, y2) + q.y;
}
int pf(string s) {
  auto d = s.find('.');
  int a = id.at(s.substr(0, d));
  for (int i = 0; i < (int)P[a].p.size(); i++)
    if (P[a].p[i].num == s.substr(d + 1)) return i;
  cerr << "nopad " << s << "\n";
  exit(1);
}
double yR;
int sckpad = 0;
double ovl(int a) {  // overlap of a with everything
  double b[4], c[4], s = 0;
  box(a, b);
  double m = P[a].m;
  if (P[a].grp == 0) {
    s += max(0., 0.35 - b[0]) + max(0., 0.35 - b[1]) + max(0., b[2] - W + 0.35) + max(0., b[3] - H + 0.35);
    s *= 8;
  }
  for (int i = 0; i < (int)P.size(); i++)
    if (i != a) {
      if (P[a].grp && P[a].grp == P[i].grp) continue;
      box(i, c);
      double g = max(m, P[i].m);
      double ox = min(b[2], c[2]) - max(b[0], c[0]) + g, oy = min(b[3], c[3]) - max(b[1], c[1]) + g;
      if (ox > 0 && oy > 0) s += min(ox, oy) * 4 + ox * oy;
    }
  return s;
}
double zone(int a) {
  auto& r = P[a].ref;
  double s = 0, b[4];
  box(a, b);
  if (P[a].grp == 0 && r != "R17" && r != "TP3" && r[0] != 'H') {
    double ox = min(b[2], W) - max(b[0], W - 13.0), oy = min(b[3], yR + 5.6) - max(b[1], yR - 5.6);
    if (ox > 0 && oy > 0) s += min(ox, oy) * 3;
  }
  if (r == "J3") {
    double X_, Y_;
    pp(a, sckpad, X_, Y_);
    double d = hypot(X_ - (W - 6.6), Y_ - yR);
    s += max(0., 15 - d) * 2.5;
  }
  if (r == "U3") {
    auto& q = P[id["U5"]];
    double d = hypot(q.x - P[a].x, q.y - P[a].y);
    s += max(0., 18 - d) * 1.5;
  }
  if (r == "U6") {
    for (auto t : {"U3"}) {
      auto& q = P[id[t]];
      double d = hypot(q.x - P[a].x, q.y - P[a].y);
      s += max(0., 9 - d) * 2;
    }
    for (auto t : {"H1", "H2", "H3", "H4"}) {
      auto& q = P[id[t]];
      double d = hypot(q.x - P[a].x, q.y - P[a].y);
      s += max(0., 7 - d) * 2;
    }
  }
  return s;
}
void mst(int n, vector<Edge>& E, double& len) {
  auto& v = nets[n];
  int k = v.size();
  static thread_local vector<double> X, Y, D;
  static thread_local vector<int> F;
  X.resize(k);
  Y.resize(k);
  D.assign(k, 1e9);
  F.assign(k, -1);
  E.clear();
  len = 0;
  for (int i = 0; i < k; i++) pp(v[i].a, v[i].b, X[i], Y[i]);
  vector<char> in(k, 0);
  int c = 0;
  in[0] = 1;
  for (int s = 1; s < k; s++) {
    for (int i = 0; i < k; i++)
      if (!in[i]) {
        double d = v[i].a == v[F[i] < 0 ? c : F[i]].a && 0
                       ? 0
                       : abs(X[i] - X[c]) * .6 + abs(Y[i] - Y[c]) * .6 + .4 * hypot(X[i] - X[c], Y[i] - Y[c]);
        if (d < D[i]) D[i] = d, F[i] = c;
      }
    int b = -1;
    for (int i = 0; i < k; i++)
      if (!in[i] && (b < 0 || D[i] < D[b])) b = i;
    in[b] = 1;
    len += D[b];
    E.push_back({X[b], Y[b], X[F[b]], Y[F[b]], n});
    c = b;
  }
}
inline double cr(double ax, double ay, double bx, double by) { return ax * by - ay * bx; }
inline bool X(const Edge& a, const Edge& b) {
  double d1 = cr(a.x2 - a.x1, a.y2 - a.y1, b.x1 - a.x1, b.y1 - a.y1),
         d2 = cr(a.x2 - a.x1, a.y2 - a.y1, b.x2 - a.x1, b.y2 - a.y1),
         d3 = cr(b.x2 - b.x1, b.y2 - b.y1, a.x1 - b.x1, a.y1 - b.y1),
         d4 = cr(b.x2 - b.x1, b.y2 - b.y1, a.x2 - b.x1, a.y2 - b.y1);
  return d1 * d2 < 0 && d3 * d4 < 0;
}
vector<vector<Edge>> NE;
vector<double> NL;
double crossn(int n, const vector<Edge>& E, const vector<char>& skip) {
  double s = 0;
  for (int m = 0; m < (int)nets.size(); m++)
    if (m != n && !skip[m])
      for (auto& f : NE[m])
        for (auto& e : E)
          if (X(e, f)) s += cw[n] * cw[m];
  return s;
}
double lk(int l) {
  auto& k = links[l];
  double a, b, c, d;
  pp(k.a, k.ap, a, b);
  pp(k.b, k.bp, c, d);
  double e = hypot(a - c, b - d);
  return k.w * (e + 0.12 * e * e);
}
double Wx = 3.5, OW = 6;
double partial(vector<int>& ps, vector<int>& ns, vector<int>& ls, vector<char>& skip) {
  double s = 0;
  for (int a : ps) s += OW * ovl(a) + zone(a);
  for (int l : ls) s += lk(l);
  for (int n : ns) {
    s += nw[n] * NL[n] + Wx * crossn(n, NE[n], skip);
    skip[n] = 1;
  }
  for (int n : ns) skip[n] = 0;
  return s;
}
int main(int c, char** v) {
  W = atof(v[1]);
  H = atof(v[2]);
  sdTop = atoi(v[3]);
  rg.seed(atoi(v[4]));
  double secs = atof(v[5]);
  ifstream f("parts.txt");
  string l;
  nets.clear();
  while (getline(f, l)) {
    stringstream s(l);
    string t, r;
    s >> t >> r;
    if (t == "PART") {
      Part q;
      q.ref = r;
      for (double& z : q.c) s >> z;
      id[r] = P.size();
      P.push_back(q);
    } else if (t == "PAD") {
      Pad q;
      string n;
      double dr;
      s >> q.num >> n >> q.x >> q.y >> q.hx >> q.hy >> q.L >> dr;
      q.net = -1;
      if (n != "-" && n != "GND") {
        if (!nid.count(n)) {
          nid[n] = nn.size();
          nn.push_back(n);
          nets.push_back({});
        }
        q.net = nid[n];
        nets[q.net].push_back({id[r], (int)P[id[r]].p.size()});
      }
      P[id[r]].p.push_back(q);
    }
  }
  int N = P.size();
  for (int i = 0; i < (int)nn.size(); i++) {
    double w = 1, k = 1;
    auto& s = nn[i];
    if (s == "+3V3")
      w = .35, k = .35;
    else if (s.substr(0, 2) == "+V")
      w = 1.2, k = 1;
    else if (s == "+1V35")
      w = 1;
    if (s == "/SD_SCK") w = 2.2, k = 1.6;
    if (s == "/SD_MISO" || s == "/SD_MOSI") w = 1.3;
    if (s.find("HFX") != string::npos) w = 2, k = 7;
    if (s.find("USB") != string::npos) k = 2;
    if (s.find("INT") != string::npos || s.find("RTS") != string::npos || s.find("CTS") != string::npos ||
        s == "/SD_DET" || s == "/NRST")
      w = .7, k = .8;
    if (s.find("GPS_RF") != string::npos) w = .1, k = 3;
    nw.push_back(w);
    cw.push_back(k);
  }
  auto LK = [&](string a, string b, double w) {
    links.push_back({id.at(a.substr(0, a.find('.'))), pf(a), id.at(b.substr(0, b.find('.'))), pf(b), w});
  };
  LK("C20.1", "U1.6", 4);
  LK("C20.2", "U1.7", 3);
  LK("C1.1", "U1.6", 2);
  LK("C1.2", "U1.7", 1.5);
  LK("C2.1", "U1.48", 4);
  LK("C3.1", "U1.43", 2);
  LK("C3.2", "U1.39", 2);
  LK("R1.1", "U1.39", .5);
  LK("C4.1", "U1.4", 1.5);
  LK("R2.1", "U1.4", .5);
  LK("x1.1", "U1.11", 3.5);
  LK("x1.3", "U1.12", 3.5);
  LK("C6.1", "x1.1", 2.5);
  LK("C5.1", "x1.3", 2.5);
  LK("R3.2", "U1.8", 3);
  LK("C11.1", "U3.4", 3);
  LK("C10.1", "U3.5", 3);
  LK("C9.1", "U3.1", 3);
  LK("C8.1", "R4.2", 2);
  LK("C7.1", "R4.1", 2);
  LK("C7.1", "U2.5", 1);
  LK("C12.1", "U4.7", 3);
  LK("C13.2", "U4.10", 3);
  LK("C14.2", "U6.8", 3);
  LK("C14.2", "U6.5", 1.5);
  LK("C16.1", "J3.4", 5);
  LK("C15.1", "J3.4", 1.5);
  LK("C18.1", "U5.8", 3);
  LK("C17.1", "U5.8", 1.5);
  LK("R5.1", "J1.A5", 1);
  LK("R6.1", "J1.B5", 1);
  LK("R7.1", "D1.2", 1);
  LK("R17.1", "U5.14", 1.5);
  LK("R17.2", "C19.1", 1.5);
  LK("R16.1", "U1.33", .3);
  pn.resize(N);
  pl.resize(N);
  for (int n = 0; n < (int)nets.size(); n++)
    for (auto& r : nets[n])
      if (pn[r.a].empty() || pn[r.a].back() != n)
        if (::find(pn[r.a].begin(), pn[r.a].end(), n) == pn[r.a].end()) pn[r.a].push_back(n);
  for (int i = 0; i < (int)links.size(); i++) pl[links[i].a].push_back(i), pl[links[i].b].push_back(i);
  auto G = [&](string r, double x, double y, int ro, int g) {
    auto& q = P[id.at(r)];
    q.x = x;
    q.y = y;
    q.r = ro;
    q.grp = g;
  };
  double yJ = H / 2, xS = W * .55;
  yR = H / 2;
  double jlo = 6.2 + 5.4, jhi = H - 6.2 - 5.4, rlo = 6.2 + 6.8, rhi = H - 6.2 - 5.7, slo = 6.2 + 8, shi = W - 6.2 - 8;
  auto gJ = [&] {
    G("J1", 3.67, yJ, 3, 1);
    G("U2", 10.9, yJ, 0, 1);
    G("U4", 15.1, yJ, 1, 1);
  };
  auto gR = [&] {
    G("J4", W - 2.54, yR, 0, 2);
    G("U5", W - 14.1, yR - 3.3, 0, 2);
    G("L1", W - 6.6, yR - 1.1, 3, 2);
    G("C19", W - 6.6, yR - 3.85, 1, 2);
  };
  auto gS = [&] { sdTop ? G("J3", xS, 8.6, 2, 3) : G("J3", xS, H - 8.6, 0, 3); };
  gJ();
  gR();
  gS();
  G("H1", 3.2, 3.2, 0, 4);
  G("H2", W - 3.2, 3.2, 0, 4);
  G("H3", 3.2, H - 3.2, 0, 4);
  G("H4", W - 3.2, H - 3.2, 0, 4);
  P[id["U1"]].m = .55;
  P[id["U6"]].m = .35;
  P[id["U3"]].m = .2;
  P[id["J3"]].m = .2;
  P[id["U5"]].m = .3;
  P[id["U4"]].m = .3;
  P[id["J1"]].m = .15;
  sckpad = pf("J3.5");
  vector<int> mv;
  for (int i = 0; i < N; i++)
    if (!P[i].grp) {
      mv.push_back(i);
      P[i].x = 3 + U() * (W - 6);
      P[i].y = 3 + U() * (H - 6);
      P[i].r = rg() % 4;
    }
  P[id["U1"]].x = W * .42;
  P[id["U1"]].y = sdTop ? H * .7 : H * .3;
  int K = nets.size();
  NE.resize(K);
  NL.resize(K);
  vector<char> skip(K, 0);
  for (int n = 0; n < K; n++) mst(n, NE[n], NL[n]);
  vector<int> gm[4];
  for (int i = 0; i < N; i++)
    if (P[i].grp && P[i].grp < 4) gm[P[i].grp].push_back(i);
  double T0 = c > 7 ? atof(v[7]) : 30, T1 = .05;
  if (c > 6) {
    ifstream q(v[6]);
    string l;
    getline(q, l);
    string r;
    double a, b, o;
    while (q >> r >> a >> b >> o) {
      auto& p = P[id.at(r)];
      if (r == "J3")
        xS = round(a * 10) / 10;
      else if (!p.grp) {
        p.x = a, p.y = b, p.r = o / 90;
      }
    }
    gJ();
    gR();
    gS();
    for (int n = 0; n < K; n++) mst(n, NE[n], NL[n]);
  }
  double RS = c > 7 ? atof(v[7]) / 30 : 1;
  auto t0 = chrono::steady_clock::now();
  double fr = 0;
  long it = 0, ac = 0;
  while (1) {
    if (it++ % 256 == 0) {
      fr = chrono::duration<double>(chrono::steady_clock::now() - t0).count() / secs;
      if (fr >= 1) break;
    }
    OW = 6 + 20 * fr * fr;
    double T = T0 * pow(T1 / T0, fr);
    double R = max(.15, (1 - fr) * (1 - fr) * W * .5 * RS);
    vector<int> ps;
    double oJ = yJ, oR = yR, oS = xS;
    int g = 0;
    double u = U();
    if (u < .02) {
      g = 3;
      ps = gm[g];
    } else if (u < .2) {
      int a = mv[rg() % mv.size()], b = mv[rg() % mv.size()];
      if (a == b) continue;
      ps = {a, b};
    } else
      ps = {mv[rg() % mv.size()]};
    vector<int> ns, ls;
    for (int a : ps) {
      for (int n : pn[a])
        if (::find(ns.begin(), ns.end(), n) == ns.end()) ns.push_back(n);
      for (int x : pl[a])
        if (::find(ls.begin(), ls.end(), x) == ls.end()) ls.push_back(x);
    }
    double zz = 0;
    if (g == 2) {
      for (int a : mv) zz -= zone(a);
      zz -= zone(id["J3"]);
    }
    double c0 = partial(ps, ns, ls, skip);
    vector<array<double, 3>> sv;
    for (int a : ps) sv.push_back({P[a].x, P[a].y, (double)P[a].r});
    vector<vector<Edge>> se;
    vector<double> sl;
    for (int n : ns) se.push_back(NE[n]), sl.push_back(NL[n]);
    auto s1 = [](double z) { return round(z * 10) / 10; };
    auto sn = [](double z) { return round(z * 20) / 20; };
    if (g) {
      double d = (U() - .5) * 2 * max(.3, R * .4);
      if (g == 1) {
        yJ = s1(min(jhi, max(jlo, yJ + d)));
        gJ();
      } else if (g == 2) {
        yR = s1(min(rhi, max(rlo, yR + d)));
        gR();
      } else {
        xS = s1(min(shi, max(slo, xS + d)));
        gS();
      }
    } else if (ps.size() == 2) {
      swap(P[ps[0]].x, P[ps[1]].x);
      swap(P[ps[0]].y, P[ps[1]].y);
      if (U() < .3) P[ps[0]].r = rg() % 4;
    } else {
      auto& q = P[ps[0]];
      if (U() < .25) q.r = (q.r + 1 + rg() % 3) % 4;
      if (U() < .85) {
        q.x = sn(q.x + (U() - .5) * 2 * R);
        q.y = sn(q.y + (U() - .5) * 2 * R);
        q.x = min(W - 1, max(1., q.x));
        q.y = min(H - 1, max(1., q.y));
      }
      if (q.ref == "U1") {
        q.x = floor(q.x * 10 + 1e-6) / 10 + .05;
        q.y = floor(q.y * 10 + 1e-6) / 10 + .05;
      }
    }
    for (int n : ns) mst(n, NE[n], NL[n]);
    if (g == 2) {
      for (int a : mv) zz += zone(a);
      zz += zone(id["J3"]);
    }
    double c1 = partial(ps, ns, ls, skip) + zz;
    if (c1 <= c0 || U() < exp((c0 - c1) / T))
      ac++;
    else {
      if (g) {
        yJ = oJ;
        yR = oR;
        xS = oS;
        gJ();
        gR();
        gS();
      } else
        for (int i = 0; i < (int)ps.size(); i++)
          P[ps[i]].x = sv[i][0], P[ps[i]].y = sv[i][1], P[ps[i]].r = (int)sv[i][2];
      for (int i = 0; i < (int)ns.size(); i++) NE[ns[i]] = se[i], NL[ns[i]] = sl[i];
    }
  }
  double ov = 0, len = 0, x = 0, lks = 0;
  for (int a = 0; a < N; a++) ov += ovl(a);
  ov /= 1;
  for (int n = 0; n < K; n++) {
    len += nw[n] * NL[n];
    x += crossn(n, NE[n], skip);
  }
  for (int i = 0; i < (int)links.size(); i++) lks += lk(i);
  double z = 0;
  for (int a : mv) z += zone(a);
  double hd = 0;
  for (auto& q : P) q.m = 0;
  for (int a = 0; a < N; a++) hd += ovl(a);
  printf("# hard %.2f cost %.1f overlap %.2f len %.0f cross %.0f links %.0f zone %.1f it %ld W %.1f H %.1f top %d\n",
         hd, 6 * ov / 2 + len + Wx * x / 2 + lks + z, ov / 2, len, x / 2, lks, z, it, W, H, sdTop);
  for (auto& q : P) printf("%s %.3f %.3f %d\n", q.ref.c_str(), q.x, q.y, q.r * 90);
}
