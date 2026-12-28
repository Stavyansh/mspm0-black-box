import sys
import xml.etree.ElementTree as E


def load(f):
    r = E.parse(f).getroot()
    c = {x.get("ref"): (x.findtext("value"), x.findtext("footprint")) for x in r.iter("comp")}
    n = {
        x.get("name"): sorted((p.get("ref"), p.get("pin"), p.get("pinfunction") or "") for p in x.iter("node"))
        for x in r.iter("net")
    }
    return c, n


if __name__ == "__main__":
    a, b = load(sys.argv[1]), load(sys.argv[2])
    for k in sorted(set(a[0]) | set(b[0])):
        if a[0].get(k) != b[0].get(k):
            print("COMP", k, a[0].get(k), "->", b[0].get(k))
    sa = {tuple(v) for v in a[1].values()}
    sb = {tuple(v) for v in b[1].values()}
    for k, v in a[1].items():
        if tuple(v) not in sb:
            print("OLDNET", k, v)
    for k, v in b[1].items():
        if tuple(v) not in sa:
            print("NEWNET", k, v)
