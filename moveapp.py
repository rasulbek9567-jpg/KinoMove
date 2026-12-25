import os
import requests
from flask import Flask, request, render_template_string, abort, url_for

app = Flask(__name__)
API_KEY = os.environ.get("TMDB_API_KEY", "aca3d521c93eacda6d56d74548152d31")
NOM = "KinoUz"  # ilovangiz nomi

# kalit: (belgi, nom, tur, TMDB yo‘li, filtrlar)
ASOSIY = {"bosh": ("🏠", "Bosh sahifa", "movie", "trending/movie/week", {})}
BOLIMLAR = {
    "kino": ("🎞", "Kinolar", "movie", "movie/popular", {}),
    "hind": ("🌐", "Hind kinolari", "movie", "discover/movie", {"with_original_language": "hi"}),
    "turk": ("📹", "Turk kinolari", "movie", "discover/movie", {"with_original_language": "tr"}),
    "turkserial": ("📺", "Turk seriallari", "tv", "discover/tv", {"with_original_language": "tr"}),
    "serial": ("📺", "Seriallar", "tv", "tv/popular", {}),
    "mult": ("🖼", "Multfilmlar", "movie", "discover/movie", {"with_genres": 16}),
    "treyler": ("★", "Tez kunda (treylerlar)", "movie", "movie/upcoming", {}),
}
PREMYERA = {"premyera": ("🎬", "Premyeralar", "movie", "movie/now_playing", {})}
HAMMASI = {**ASOSIY, **BOLIMLAR, **PREMYERA}


def tmdb(yol, **params):
    params["api_key"] = API_KEY
    params.setdefault("language", "ru-RU")
    r = requests.get(f"https://api.themoviedb.org/3/{yol}", params=params, timeout=10)
    r.raise_for_status()
    return r.json()


BOSH = """<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{nom}}</title>
<script>try{if(localStorage.getItem("mavzu")==="kun")document.documentElement.className="kun"}catch(e){}</script>
<style>
:root{--f:#07090d;--p:#0d1016;--m:#e8ebf0;--k:#8b93a1;--y:#3fbf55;color-scheme:dark}
.kun{--f:#f2f4f7;--p:#fff;--m:#161a22;--k:#596170;--y:#1d8a35;color-scheme:light}
body{margin:0;background:var(--f);color:var(--m);font-family:system-ui,sans-serif}
a{color:inherit;text-decoration:none}
header{position:sticky;top:0;z-index:1;display:flex;gap:10px;padding:12px;background:var(--f)}
header input{flex:1;min-width:0;padding:12px 18px;border-radius:30px;border:1px solid #8884;background:var(--p);color:var(--m)}
button{background:none;border:0;color:var(--m);font:inherit;font-size:20px;cursor:pointer}
aside{position:fixed;z-index:2;inset:0 auto 0 0;width:280px;overflow-y:auto;background:var(--p);transform:translateX(-100%);transition:.2s}
aside.ochiq{transform:none;box-shadow:0 0 0 100vmax #000a}
aside a,summary,#mavzu{display:block;padding:14px 20px;color:var(--k);font-size:16px;cursor:pointer}
details a{padding-left:38px}
aside a.faol{color:var(--y);background:#3fbf5522;border-left:4px solid var(--y)}
.logo{display:flex;justify-content:space-between;align-items:center;padding:16px 20px;font-size:24px;font-weight:800;color:var(--y)}
h1{margin:8px 14px;font-size:22px}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px;padding:14px}
.karta{position:relative;background:var(--p);border-radius:14px;overflow:hidden}
.karta img{display:block;width:100%;aspect-ratio:2/3;object-fit:cover}
.karta div{padding:10px}
.karta small{display:block;color:var(--k)}
.baho{position:absolute;top:8px;right:8px;background:var(--y);color:#fff;border-radius:8px;padding:4px 8px;font-size:13px}
.matn{max-width:700px;padding:0 14px 30px}
iframe{width:100%;aspect-ratio:16/9;border:0}
.tugma{background:var(--y);color:#fff;border-radius:10px;padding:10px 16px;font-size:16px}
</style>
<header>
<button onclick="menyu.classList.add('ochiq')" aria-label="Menyu">☰</button>
<form action="/" style="display:flex;flex:1"><input name="q" value="{{q}}" placeholder="Qidirish, masalan Flash..."></form>
</header>
{% macro havola(k, v) %}<a href="/?b={{k}}" class="{{'faol' if k == b}}">{{v[0]}} {{v[1]}}</a>{% endmacro %}
<aside id="menyu">
<div class="logo">▶ {{nom}}<button onclick="menyu.classList.remove('ochiq')" aria-label="Yopish">✕</button></div>
{% for k, v in asosiy.items() %}{{havola(k, v)}}{% endfor %}
<a href="/sevimli">♡ Sevimlilar</a>
<details open><summary>☰ Bo‘limlar</summary>{% for k, v in bolimlar.items() %}{{havola(k, v)}}{% endfor %}</details>
{% for k, v in premyera.items() %}{{havola(k, v)}}{% endfor %}
<details><summary>🧭 Kolleksiyalar</summary>{% for j in janrlar %}<a href="/?janr={{j.id}}">{{j.name}}</a>{% endfor %}</details>
<a href="/aktyorlar">👥 Aktyorlar</a>
<hr>
<button id="mavzu" onclick="const k=document.documentElement.classList.toggle('kun');try{localStorage.setItem('mavzu',k?'kun':'tun')}catch(e){}">☀ Kunduzgi / tungi</button>
</aside>
"""

ROYXAT = BOSH + """
<h1>{{sarlavha}}</h1>
<p class="matn">{{xato}}</p>
<main>
{% for f in kinolar %}{% set t = f.media_type or tur %}
<a class="karta" href="{{'/kino/%s/%s'|format(t, f.id) if t != 'person' else '#'}}">
{% set rasm = f.poster_path or f.profile_path %}
{% if rasm %}<img src="https://image.tmdb.org/t/p/w342{{rasm}}" alt="" loading="lazy">{% endif %}
{% if f.vote_average %}<span class="baho">★ {{"%.1f"|format(f.vote_average)}}</span>{% endif %}
<div>{{f.title or f.name}}<small>{{(f.release_date or f.first_air_date or "")[:4]}}</small></div>
</a>
{% endfor %}
</main>
<p class="matn">
{% if bet > 1 %}<a class="tugma" href="{{oldingi}}">Oldingi</a>{% endif %}
{% if bet < jami %}<a class="tugma" href="{{keyingi}}">Keyingi</a>{% endif %}
</p>
"""

KINO = BOSH + """
<div class="matn">
<h1>{{f.title or f.name}}</h1>
<p>★ {{"%.1f"|format(f.vote_average)}}, {{(f.release_date or f.first_air_date or "")[:4]}}, {{f.genres|map(attribute="name")|join(", ")}}</p>
{% if treyler %}<iframe src="https://www.youtube.com/embed/{{treyler}}" allowfullscreen></iframe>
{% else %}<p>Treyler topilmadi.</p>{% endif %}
<p><button class="tugma" id="sev"></button></p>
<p>{{f.overview or "Tavsif yo‘q."}}</p>
</div>
<script>
const kino = {{ {"url": request.path, "nom": f.title or f.name, "poster": f.poster_path or ""}|tojson }};
const oqi = () => JSON.parse(localStorage.getItem("sevimli2") || "[]");
const bor = () => oqi().some(k => k.url === kino.url);
const yoz = () => sev.textContent = bor() ? "Sevimlilardan olib tashlash" : "♡ Sevimlilarga qo‘shish";
sev.onclick = () => {
  localStorage.setItem("sevimli2", JSON.stringify(bor() ? oqi().filter(k => k.url !== kino.url) : [...oqi(), kino]));
  yoz();
};
yoz();
</script>
"""

SEVIMLI = BOSH + """
<h1>Sevimlilar</h1>
<main id="royxat"></main>
<script>
const r = JSON.parse(localStorage.getItem("sevimli2") || "[]");
if (!r.length) royxat.textContent = "Hali kino qo‘shilmagan.";
for (const k of r) {
  const a = document.createElement("a");
  a.className = "karta"; a.href = k.url;
  if (k.poster) {
    const img = document.createElement("img");
    img.src = "https://image.tmdb.org/t/p/w342" + k.poster;
    a.append(img);
  }
  const d = document.createElement("div");
  d.textContent = k.nom;
  a.append(d);
  royxat.append(a);
}
</script>
"""


def sahifa(shablon, **qiymat):
    try:
        janrlar = tmdb("genre/movie/list")["genres"]
    except requests.RequestException:
        janrlar = []
    qiymat.setdefault("q", "")
    qiymat.setdefault("b", "")
    return render_template_string(shablon, nom=NOM, asosiy=ASOSIY, bolimlar=BOLIMLAR,
                                  premyera=PREMYERA, janrlar=janrlar, **qiymat)


def royxat(yol, tur, sarlavha, filtr, **qiymat):
    bet = max(1, min(request.args.get("bet", 1, type=int), 500))
    kinolar, jami, xato = [], 1, ""
    try:
        data = tmdb(yol, page=bet, **filtr)
        kinolar, jami = data["results"], min(data["total_pages"], 500)
    except requests.RequestException:
        xato = "Yuklanmadi. API kalit va internetni tekshiring."
    link = lambda n: url_for(request.endpoint, **{**request.args.to_dict(), "bet": n})
    return sahifa(ROYXAT, kinolar=kinolar, tur=tur, sarlavha=sarlavha, xato=xato,
                  bet=bet, jami=jami, oldingi=link(bet - 1), keyingi=link(bet + 1), **qiymat)


@app.route("/")
def bosh_sahifa():
    q = request.args.get("q", "").strip()
    janr = request.args.get("janr", type=int)
    if q:
        return royxat("search/multi", "movie", "Qidiruv natijalari", {"query": q}, q=q)
    if janr:
        return royxat("discover/movie", "movie", "Kolleksiya", {"with_genres": janr})
    b = request.args.get("b", "bosh")
    _, nom, tur, yol, filtr = HAMMASI.get(b, HAMMASI["bosh"])
    return royxat(yol, tur, nom, filtr, b=b)


@app.route("/aktyorlar")
def aktyorlar():
    return royxat("person/popular", "person", "Aktyorlar", {})


@app.route("/kino/<any(movie, tv):tur>/<int:kino_id>")
def kino(tur, kino_id):
    try:
        f = tmdb(f"{tur}/{kino_id}", append_to_response="videos", include_video_language="ru,en")
    except requests.RequestException:
        abort(404)
    treyler = next((v["key"] for v in f["videos"]["results"]
                    if v["site"] == "YouTube" and v["type"] == "Trailer"), None)
    return sahifa(KINO, f=f, treyler=treyler)


@app.route("/sevimli")
def sevimli():
    return sahifa(SEVIMLI)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
