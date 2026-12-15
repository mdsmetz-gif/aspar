import re, os, sys, urllib.parse, urllib.request, hashlib
BASE = "https://labo-5426f1.webflow.io"
OUT = sys.argv[1]
PAGES = ["", "notre-histoire", "contact", "partenaires", "privacy-policy", "savoir-faire-copy", "travaux-copy"]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
HOSTS = r"(?:cdn\.prod\.website-files\.com|assets-global\.website-files\.com|uploads-ssl\.webflow\.com|d3e54v103j8qbb\.cloudfront\.net|cdnjs\.cloudflare\.com|unpkg\.com|cdn\.jsdelivr\.net|ajax\.googleapis\.com|fonts\.gstatic\.com)"
URL_RE = re.compile(r"https?://" + HOSTS + r"/[^\s\"'()<>,]*[^\s\"'()<>,.]")
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()
mapping = {}
used = set()
def local_name(url):
    u = urllib.parse.urlsplit(url)
    path = urllib.parse.unquote(u.path)
    fname = os.path.basename(path) or "index"
    host = u.netloc
    if host == "unpkg.com":
        fname = path.strip("/").split("/")[0].split("@")[0]
        if not fname.endswith(".js"): fname += ".js"
    fname = re.sub(r"[^A-Za-z0-9._-]+", "-", fname.replace("̀", "").replace("́", "")).strip("-")
    # Webflow-style id prefix "699b..._name" -> keep (unique) 
    ext = os.path.splitext(fname)[1].lower()
    if "/css/" in path or ext == ".css": d = "css"
    elif ext == ".js":
        d = "js" if "website-files" in host else "js/vendor"
        if "cloudfront" in host: d = "js/vendor"
    elif ext in (".woff", ".woff2", ".ttf", ".otf", ".eot"): d = "fonts"
    elif ext == ".json": d = "documents"
    else: d = "images"
    rel = f"{d}/{fname}"
    if host == "cdnjs.cloudflare.com":
        m = re.search(r"/(\d+\.\d+\.\d+)/", path)
        if m: rel = f"{d}/{os.path.splitext(fname)[0].replace('.min','')}-{m.group(1)}{'.min' if '.min' in fname else ''}{ext}"
    if rel in used and mapping.get(url) != rel:
        h = hashlib.md5(url.encode()).hexdigest()[:6]
        rel = f"{d}/{os.path.splitext(fname)[0]}-{h}{ext}"
    used.add(rel)
    return rel
def fetch_asset(url):
    if url in mapping: return mapping[url]
    rel = local_name(url)
    mapping[url] = rel
    try:
        data = get(url)
    except Exception as e:
        print("FAIL", url, e); return rel
    dest = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if rel.endswith(".css"):
        text = data.decode("utf-8")
        text = rewrite(text, prefix="../")
        data = text.encode("utf-8")
    elif rel.endswith((".js", ".json")):
        text = data.decode("utf-8", "replace")
        found = set(URL_RE.findall(text))
        if found: print("NOTE url inside", rel, list(found)[:5])
    open(dest, "wb").write(data)
    print("ok", rel, len(data))
    return rel
def rewrite(text, prefix=""):
    def rep(m):
        url = m.group(0)
        if re.fullmatch(r"https?://[^/]+/?", url): return url
        return prefix + fetch_asset(url)
    if prefix:
        text = re.sub(r'url\("(https?://' + HOSTS + r'/[^"]+)"\)', lambda m: 'url("' + prefix + fetch_asset(m.group(1)) + '")', text)
    return URL_RE.sub(rep, text)
def page_file(slug): return (slug or "index") + ".html"
# Google font localisation
def fonts_css(families):
    css = get("https://fonts.googleapis.com/css?family=" + "|".join(families)).decode()
    return rewrite(css, prefix="../")
for slug in PAGES:
    html = get(f"{BASE}/{slug}").decode("utf-8")
    # drop preconnect to webflow cdn
    html = re.sub(r'<link href="https://cdn\.prod\.website-files\.com" rel="preconnect"[^>]*/>', "", html)
    html = re.sub(r'\s(?:integrity="[^"]*"|crossorigin="anonymous")', "", html)
    html = re.sub(r' data-wf-domain="[^"]*"', "", html)
    html = rewrite(html)
    # internal links
    def lrep(m):
        attr, path, frag = m.group(1), m.group(2), m.group(3) or ""
        p = path.strip("/")
        if p in PAGES: return f'{attr}="{page_file(p)}{frag}"'
        return m.group(0)
    html = re.sub(r'(href)="(/[a-z0-9-]*)(#[^"]*)?"', lrep, html)
    # fonts: WebFont google -> local custom
    m = re.search(r'WebFont\.load\(\{\s*google:\s*\{\s*families:\s*\[([^\]]*)\]\s*\}\s*\}\)', html)
    if m:
        fams = [f.strip().strip('"') for f in m.group(1).split(",") if f.strip()]
        fams = [f for f in re.findall(r'"([^"]+)"', m.group(1))]
        if not os.path.exists(os.path.join(OUT, "css/fonts.css")):
            os.makedirs(os.path.join(OUT, "css"), exist_ok=True)
            open(os.path.join(OUT, "css/fonts.css"), "w").write(fonts_css(fams))
        custom = []
        for f in fams:
            name, _, w = f.partition(":")
            custom.append(name + (":" + ",".join("n" + x[0] for x in w.split(",")) if w else ""))
        html = html.replace(m.group(0), 'WebFont.load({  custom: {    families: %s,    urls: ["css/fonts.css"]  }})' % str(custom).replace("'", '"'))
    html = re.sub(r'<link href="https://fonts\.(googleapis|gstatic)\.com" rel="preconnect"[^>]*/>', "", html)
    open(os.path.join(OUT, page_file(slug)), "w").write(html)
    print("PAGE", page_file(slug))
left = set(re.findall(r"https?://[^\s\"'<>]+", "".join(open(os.path.join(OUT, page_file(s))).read() for s in PAGES)))
print("REMAINING ABSOLUTE URLS:"); [print(" ", u) for u in sorted(left)]
