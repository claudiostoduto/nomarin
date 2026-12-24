"""Collega il database "Blog Nomarin" di Notion agli articoli in _posts.

  importa   crea in Notion gli articoli di _posts che non ci sono ancora e
            aggiorna quelli modificati direttamente su GitHub (da PRIMA a DOPO)
  pubblica  porta sul sito gli articoli "Da pubblicare" e toglie i "Da ritirare"
  conferma  aggiorna lo Stato in Notion, dopo che il push è riuscito

Lo avvia .github/workflows/notion.yml. Serve NOTION_TOKEN, il token di una
connessione interna di Notion che abbia accesso al database.
"""
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import yaml

from condividi_social import MAX_ARTICOLI, MAX_GIORNI, SITO, leggi

API = os.environ.get("NOTION_API", "https://api.notion.com/v1")
DATABASE = "440578cf-041e-8189-8b46-000b6849b682"
ROMA = ZoneInfo("Europe/Rome")
POSTS = Path("_posts")
IMMAGINI = Path("assets/images/notion")
ESITI = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "notion-esiti.json"
LATO_MASSIMO = 1600


class DaCorreggere(Exception):
    """Problema che può risolvere chi scrive: il messaggio finisce in "Esito"."""


# --- Notion -----------------------------------------------------------------

def notion(metodo, percorso, corpo=None):
    for tentativo in range(6):
        req = urllib.request.Request(
            f"{API}/{percorso}", method=metodo,
            data=None if corpo is None else json.dumps(corpo).encode(),
            headers={
                "Authorization": f"Bearer {os.environ['NOTION_TOKEN']}",
                "Notion-Version": "2026-03-11",
                "Content-Type": "application/json",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            # Una creazione fallita a metà non si ripete: farebbe un doppione.
            ripetibile = e.code == 429 or (e.code >= 500 and percorso != "pages")
            if ripetibile and tentativo < 5:
                time.sleep(float(e.headers.get("Retry-After") or 2 ** tentativo))
                continue
            raise RuntimeError(
                f"Notion, HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None


def pagine(filtro=None):
    corpo = {"page_size": 100, "result_type": "page"}
    if filtro:
        corpo["filter"] = filtro
    trovate = []
    while True:
        r = notion("POST", f"data_sources/{DATABASE}/query", corpo)
        trovate += r["results"]
        if not r.get("has_more"):
            return trovate
        corpo["start_cursor"] = r["next_cursor"]


def con_stato(*stati):
    return pagine({"or": [{"property": "Stato", "status": {"equals": s}} for s in stati]})


def testo(pagina, nome):
    p = pagina["properties"][nome]
    return "".join(t["plain_text"] for t in p[p["type"]]).strip()


def rich(valore):
    return {"rich_text": [{"text": {"content": valore[:2000]}}] if valore else []}


# --- Markdown: dal sito a Notion --------------------------------------------

def attributo(tag, nome):
    m = re.search(rf'\b{nome}="([^"]*)"', tag)
    return html.unescape(m[1]) if m else ""


def assoluto(url):
    return SITO + url if url.startswith("/") else url


def verso_notion(corpo):
    """Ogni blocco separato da righe vuote; gli "a capo" semplici sono spazi."""
    def immagine(m):
        img = re.search(r"<img\b[^>]*>", m[0])[0]
        dida = re.search(r"<figcaption>(.*?)</figcaption>", m[0], re.S)
        didascalia = " ".join((dida[1] if dida else attributo(img, "alt")).split())
        return f"\n\n![{didascalia}]({assoluto(attributo(img, 'src'))})\n\n"

    corpo = corpo.replace("\r\n", "\n").replace("\u00a0", " ")
    corpo = re.sub(r"<figure\b.*?</figure>", immagine, corpo, flags=re.S)
    corpo = re.sub(r"<iframe\b.*?</iframe>",
                   lambda m: f"\n\n<embed source=\"{attributo(m[0], 'src')}\" />\n\n", corpo, flags=re.S)
    corpo = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)",
                   lambda m: f"\n\n![{m[1]}]({assoluto(m[2])})\n\n", corpo)
    corpo = re.sub(r"<(https?://[^>\s]+)>", r"[\1](\1)", corpo)
    corpo = re.sub(r"\]\((/[^)]*)\)", lambda m: f"]({SITO}{m[1]})", corpo)

    # Notion non riconosce ** attaccati a una parola: <b> non è ambiguo.
    corpo = re.sub(r"(?<!\*)\*\*(?=[^\s*])([^*\n]+?)(?<=\S)\*\*(?!\*)", r"<b>\1</b>", corpo)

    righe = []
    for riga in corpo.split("\n"):
        pulita = riga.strip()
        prima = righe[-1] if righe else ""
        inizia_blocco = re.match(r"([-*+]|\d+\.)\s|#{1,6}\s|[>|]|<embed|!\[|-{3,}$|\*{3,}$", pulita)
        if pulita and prima.strip() and not inizia_blocco \
                and not re.match(r"\s*(#{1,6}\s|\||!\[|<embed|-{3,}$)", prima):
            # Continua il paragrafo o la voce di elenco precedente.
            a_capo = prima.endswith("  ")
            righe[-1] = prima.rstrip() + ("<br />" if a_capo else " ") + pulita
            righe[-1] += "  " if riga.endswith("  ") else ""
            continue
        elenco = re.match(r"\s*([-*+]|\d+\.)\s", riga)
        riga_simile = (elenco and re.match(r"\s*([-*+]|\d+\.)\s", prima)
                       or pulita[:1] in (">", "|") and prima.strip()[:1] == pulita[:1])
        if pulita and prima.strip() and not riga_simile:
            righe.append("")
        righe.append(riga)
    corpo = "\n".join(r.rstrip() for r in righe)
    return re.sub(r"\n{3,}", "\n\n", corpo).strip()


# --- Markdown: da Notion al sito --------------------------------------------

def da_scaricare(url):
    """I file caricati in Notion hanno indirizzi che scadono dopo poco."""
    u = urlsplit(url)
    return ("X-Amz-" in u.query or "prod-files-secure" in url
            or (u.hostname or "").endswith(("notion.so", "notion.com", "notion-static.com",
                                            "notionusercontent.com")))


def salva_immagine(url, slug):
    from PIL import Image, ImageOps
    from pillow_heif import register_heif_opener

    register_heif_opener()
    with urllib.request.urlopen(url, timeout=90) as r:
        dati = r.read()
    cartella = IMMAGINI / slug
    nome = hashlib.sha1(dati).hexdigest()[:12]
    try:
        img = Image.open(io.BytesIO(dati))
        if img.format == "GIF":
            uscita, contenuto = cartella / f"{nome}.gif", dati
        else:
            # Risalvare toglie anche i metadati, compresa la posizione GPS.
            img = ImageOps.exif_transpose(img)
            img.thumbnail((LATO_MASSIMO, LATO_MASSIMO))
            trasparente = img.mode in ("RGBA", "LA", "PA") or "transparency" in img.info
            buffer = io.BytesIO()
            if trasparente:
                img.convert("RGBA").save(buffer, "PNG")
            else:
                img.convert("RGB").save(buffer, "JPEG", quality=85,
                                        icc_profile=img.info.get("icc_profile"))
            uscita = cartella / f"{nome}.{'png' if trasparente else 'jpg'}"
            contenuto = buffer.getvalue()
    except OSError:
        raise DaCorreggere("Un'immagine non è leggibile: ricaricala in JPG o PNG.") from None
    cartella.mkdir(parents=True, exist_ok=True)
    uscita.write_bytes(contenuto)
    return "/" + uscita.as_posix()


def incorporato(url):
    m = re.search(r"(?:youtube(?:-nocookie)?\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/)|youtu\.be/)([\w-]{11})", url)
    if m:
        return (f'<iframe width="560" height="315" src="https://www.youtube.com/embed/{m[1]}" '
                'title="Video YouTube" frameborder="0" allowfullscreen></iframe>')
    if da_scaricare(url):
        raise DaCorreggere("I file e i video caricati in Notion non si possono pubblicare: "
                           "usa un link, per esempio YouTube.")
    return f"[{url}]({url})"


def verso_sito(md, scarica):
    """Da Markdown di Notion (v2) a Markdown per Jekyll."""
    codice = []

    def metti_via(m):
        blocco = m[0]
        if blocco.startswith("<code>"):
            blocco = re.sub(r"\\([^\w\s])", r"\1", blocco[6:-7])
            blocco = f"<code>{html.escape(html.unescape(blocco), quote=False)}</code>"
        codice.append(blocco)
        return f"\x00{len(codice) - 1}\x00"

    md = re.sub(r"^( *)(`{3,}).*?^\1\2`*$|<code>.*?</code>", metti_via, md, flags=re.S | re.M)

    def immagine(url, didascalia):
        url = scarica(url) if da_scaricare(url) else url.removeprefix(SITO)
        return f"![{didascalia.strip()}]({url})"

    # Le immagini senza didascalia arrivano come tag che si chiude da solo.
    md = re.sub(r'<image source="([^"]*)"[^>]*/>', lambda m: immagine(html.unescape(m[1]), ""), md)
    md = re.sub(r'<image source="([^"]*)"[^>]*>(.*?)</image>',
                lambda m: immagine(html.unescape(m[1]), m[2]), md, flags=re.S)
    md = re.sub(r"!\[((?:\\.|[^\]])*)\]\(([^)\s]+)\)", lambda m: immagine(m[2], m[1]), md)
    md = re.sub(r'<(embed|video|bookmark|audio|file|pdf) source="([^"]*)"[^>]*?(?:/>|>.*?</\1>)',
                lambda m: incorporato(html.unescape(m[2])), md, flags=re.S)
    md = re.sub(r"<date\b[^>]*/>", lambda m: "/".join(
        reversed(attributo(m[0], "start").split("-"))), md)
    md = re.sub(r"<mention\b[^>]*/>", "", md)
    md = re.sub(r"</?(?:mention|span|columns?|synced-block|p)\b[^>]*>", "", md)
    md = re.sub(r"<table-of-contents\b[^>]*/>", "", md)

    def citazione(m):
        dentro = m[3].strip()
        icona = attributo(m[2], "icon")
        if m[1] == "callout" and icona and not icona.startswith(("http", "icons/", ":")):
            dentro = f"{icona} {dentro}"
        return "\n".join(f"> {r}".rstrip() for r in dentro.split("\n"))

    def apribile(m):
        titolo, _, dentro = m[1].strip().partition("\n")
        return (f'<details markdown="1">\n<summary>{titolo.strip()}</summary>\n\n'
                f"{dentro.strip()}\n\n</details>")

    # Dall'interno verso l'esterno, per i blocchi annidati.
    prima = None
    while prima != md:
        prima = md
        md = re.sub(r"<(quote|callout)\b([^>]*)>((?:(?!<(?:quote|callout|toggle)\b).)*?)</\1>",
                    citazione, md, flags=re.S)
        md = re.sub(r"<toggle\b[^>]*>((?:(?!<(?:quote|callout|toggle)\b).)*?)</toggle>",
                    apribile, md, flags=re.S)

    ammessi = {"b", "i", "s", "u", "br", "iframe", "details", "summary"}
    altri = {t for t in re.findall(r"(?<!\\)</?([a-zA-Z][\w-]*)(?=[\s/>])", md) if t not in ammessi}
    if altri:
        raise DaCorreggere("L'articolo contiene blocchi che il sito non sa mostrare "
                           f"({', '.join(sorted(altri))}): toglili o sostituiscili con testo.")

    md = md.replace("\\<", "&lt;").replace(f"]({SITO}/", "](/")
    md = re.sub(r"^(\s*[-*+] )\[([ x])\] ", lambda m: m[1] + ("☑ " if m[2] == "x" else "☐ "), md, flags=re.M)
    md = re.sub(r"\x00(\d+)\x00", lambda m: codice[int(m[1])], md)
    md = re.sub(r"\n{3,}", "\n\n", md).strip()
    if "{{" in md or "{%" in md:  # Altrimenti Jekyll lo leggerebbe come codice.
        md = "{% raw %}\n" + md + "\n{% endraw %}"
    return md + "\n"


def confrontabile(md):
    """Testo, link e formato di ogni carattere, comunque siano scritti in Markdown."""
    protetti = []

    def proteggi(valore):
        protetti.append(valore)
        return f"\x01{len(protetti) - 1}\x02"

    md = re.sub(r"<iframe\b[^>]*?embed/([\w-]{11}).*?</iframe>",
                lambda m: proteggi(m[1]), md, flags=re.S)
    md = re.sub(r"<code>(.*?)</code>|(?<!`)`([^`\n]+)`(?!`)",
                lambda m: proteggi("`" + html.unescape(m[1] or m[2])), md)
    md = re.sub(r"\\([\W_])", lambda m: proteggi(m[1]), md)
    # Notion trasforma da solo in link i domini scritti nel testo.
    md = re.sub(r"\[((?:<b>|<i>|\*)*)([^\]\s<*]+)((?:</b>|</i>|\*)*)\]\(https?://\2/?\)", r"\1\2\3", md)
    md = re.sub(r"\]\(([^)\s]+)[^)]*\)", lambda m: proteggi(html.unescape(m[1])), md)
    md = re.sub(r"^(\s*)[*+-]\s+", lambda m: m[1] + proteggi("- "), md, flags=re.M)
    md = re.sub(r"(?<!\w)_|_(?!\w)", "*", html.unescape(md))
    grassetto = corsivo = False
    fuori = []
    for t in re.findall(r"\x01\d+\x02|\*\*|\*|</?[bi]>|\s+|.", md, re.S):
        if t in ("**", "<b>", "</b>"):
            grassetto = not grassetto
        elif t in ("*", "<i>", "</i>"):
            corsivo = not corsivo
        elif t[0] == "\x01":
            valore = protetti[int(t[1:-1])]
            if valore in "[]>":
                continue
            if len(valore) == 1:
                fuori.append((valore, grassetto, corsivo))
            else:
                fuori.append((valore, False, False))
        elif not t.isspace() and t not in "[]>":
            fuori.append((t, grassetto, corsivo))
    return fuori


# --- Intestazione degli articoli --------------------------------------------

def slug_da(valore):
    ascii_ = unicodedata.normalize("NFKD", valore).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_).strip("-")


def dividi(contenuto):
    m = re.match(r"---\s*\n(.*?)\n---[^\S\n]*(?:\n|$)", contenuto, re.S)
    return m[1], contenuto[m.end():]


def imposta(fm, chiave, valore):
    """Cambia una sola riga, senza toccare il resto dell'intestazione."""
    schema = re.compile(rf"^{chiave}:.*(?:\n[ \t]+.*|\n- .*)*$", re.M)
    if valore is None:
        return re.sub(r"\n{2,}", "\n", schema.sub("", fm)).strip("\n")
    if isinstance(valore, list):
        scritto = "[" + ", ".join(
            v if re.fullmatch(r"[^\W\d][\w ]*", v) and v.lower() not in
            ("true", "false", "yes", "no", "on", "off", "null", "y", "n")
            else json.dumps(v, ensure_ascii=False) for v in valore) + "]"
    elif isinstance(valore, bool):
        scritto = str(valore).lower()
    else:
        scritto = json.dumps(valore, ensure_ascii=False)
    riga = f"{chiave}: {scritto}"
    return schema.sub(lambda _: riga, fm, count=1) if schema.search(fm) else f"{fm}\n{riga}"


def file_della(pagina):
    percorso = testo(pagina, "File")
    if percorso and Path(percorso).parent == POSTS and Path(percorso).is_file():
        return Path(percorso)
    riga = f'notion_id: "{pagina["id"]}"'
    return next((f for f in sorted(POSTS.glob("*.md")) if riga in f.read_text(encoding="utf-8")), None)


# --- Comandi ----------------------------------------------------------------

def scheda(percorso, nomi_tag):
    contenuto = percorso.read_text(encoding="utf-8")
    fm = yaml.safe_load(dividi(contenuto)[0])
    p = leggi(str(percorso))
    tag = []
    for t in fm.get("tags") or []:
        t = nomi_tag.setdefault(str(t).casefold(), str(t)).replace(",", " ")
        if t not in tag:
            tag.append(t)
    immagine = assoluto(fm.get("image") or "")
    proprieta = {
        "Titolo": {"title": [{"text": {"content": p["titolo"]}}]},
        "Stato": {"status": {"name": "Pubblicato" if p["pubblico"] else "Ritirato"}},
        "Tag": {"multi_select": [{"name": t} for t in tag]},
        "Data": {"date": {"start": p["giorno"].isoformat()}},
        "Riassunto": rich(str(fm.get("excerpt") or "")),
        "Link": {"url": p["url"]},
        "Slug": rich(p["url"].rstrip("/").rsplit("/", 1)[1]),
        "File": rich(percorso.as_posix()),
    }
    categorie = fm.get("categories") or []
    if categorie:
        proprieta["Categoria"] = {"select": {"name": str(categorie[0])}}
    nuova = {
        "parent": {"type": "data_source_id", "data_source_id": DATABASE},
        "properties": proprieta,
        "markdown": verso_notion(dividi(contenuto)[1]),
        "markdown_version": "v2",
    }
    if immagine:
        proprieta["Copertina"] = {"files": [
            {"name": "copertina", "type": "external", "external": {"url": immagine}}]}
        nuova["cover"] = {"type": "external", "external": {"url": immagine}}
    return nuova


def modificati():
    prima, dopo = os.environ.get("PRIMA"), os.environ.get("DOPO")
    if not prima or set(prima) == {"0"}:
        return []
    out = subprocess.run(
        ["git", "-c", "core.quotepath=off", "diff", "--name-only", "--diff-filter=M",
         prima, dopo, "--", "_posts"], check=True, capture_output=True, text=True).stdout
    return [f for f in out.splitlines() if f.endswith(".md")]


def riporta(pagina, percorso, nomi_tag):
    """Copia in Notion una modifica fatta su GitHub, se lì non si sta lavorando."""
    stato = pagina["properties"]["Stato"]["status"]["name"]
    if stato not in ("Pubblicato", "Ritirato"):
        print(f"::warning::{percorso}: in Notion è \"{stato}\", non lo sovrascrivo")
        return
    nuova = scheda(percorso, nomi_tag)
    notion("PATCH", f"pages/{pagina['id']}", {"properties": nuova["properties"]})
    attuale = notion("GET", f"pages/{pagina['id']}/markdown?markdown_version=v2")["markdown"]
    atteso = confrontabile(verso_sito(nuova["markdown"], str))
    try:
        uguale = confrontabile(verso_sito(attuale, str)) == atteso
    except DaCorreggere:
        uguale = False
    if not uguale:
        notion("PATCH", f"pages/{pagina['id']}/markdown", {
            "type": "replace_content", "replace_content": {"new_str": nuova["markdown"]},
            "markdown_version": "v2"})
    print(f"Aggiornato in Notion: {percorso}")


def importa():
    gia, ids, nomi_tag = {}, {}, {}
    for p in pagine():
        gia[testo(p, "File")] = ids[p["id"]] = p
        for t in p["properties"]["Tag"]["multi_select"]:
            nomi_tag[t["name"].casefold()] = t["name"]
    creati = errori = 0
    cambiati = set(modificati())
    for f in sorted(POSTS.glob("*.md")):
        m = re.search(r'^notion_id: "([^"]+)"', f.read_text(encoding="utf-8"), re.M)
        pagina = gia.get(f.as_posix()) or (m and ids.get(m[1]))
        if pagina and f.as_posix() not in cambiati:
            continue
        try:
            if pagina:
                riporta(pagina, f, nomi_tag)
                continue
            notion("POST", "pages", scheda(f, nomi_tag))
            creati += 1
        except Exception as e:
            errori += 1
            print(f"::error::{f}: {e}")
        time.sleep(0.35)
    print(f"Importati {creati} articoli, {errori} errori, {len(gia)} già presenti.")
    return 1 if errori else 0


def momento(pagina, adesso):
    """Quando deve uscire; None se la data è ancora futura."""
    d = pagina["properties"]["Data"]["date"]
    if not d:
        return adesso
    if len(d["start"]) == 10:
        giorno = date.fromisoformat(d["start"])
        if giorno == adesso.date():
            return adesso
        quando = datetime(giorno.year, giorno.month, giorno.day, 8, tzinfo=ROMA)
        return None if giorno > adesso.date() else quando
    quando = datetime.fromisoformat(d["start"].replace("Z", "+00:00"))
    quando = quando.astimezone(ROMA) if quando.tzinfo else quando.replace(tzinfo=ROMA)
    return None if quando > adesso else quando


def prepara(pagina, adesso):
    """Scrive l'articolo in _posts e restituisce l'esito da riportare in Notion."""
    prop = pagina["properties"]
    titolo, riassunto = testo(pagina, "Titolo"), " ".join(testo(pagina, "Riassunto").split())
    categoria = (prop["Categoria"]["select"] or {}).get("name")
    if not titolo:
        raise DaCorreggere("Manca il titolo.")
    if not categoria:
        raise DaCorreggere("Manca la categoria: serve per l'indirizzo dell'articolo.")
    quando = momento(pagina, adesso)
    percorso = file_della(pagina)
    if quando is None:
        if percorso:
            raise DaCorreggere("L'articolo è già sul sito: la data non può essere futura.")
        return None

    risposta = notion("GET", f"pages/{pagina['id']}/markdown?markdown_version=v2")
    if risposta.get("truncated") or risposta.get("unknown_block_ids"):
        raise DaCorreggere("L'articolo contiene blocchi che non riesco a leggere, "
                           "o è troppo lungo.")
    nuovo = percorso is None
    if nuovo:
        slug = slug_da(testo(pagina, "Slug") or titolo)
        if not slug:
            raise DaCorreggere("Dal titolo non ricavo un indirizzo: compila lo Slug.")
        percorso = POSTS / f"{quando:%Y-%m-%d}-{slug}.md"
        via = f"/{slug_da(categoria)}/{slug}/"
        usati = {urlsplit(leggi(str(f))["url"]).path.lower() for f in POSTS.glob("*.md")}
        if percorso.exists() or via in usati:
            raise DaCorreggere(f"Esiste già un articolo su {SITO}{via}: cambia lo Slug.")
        fm, vecchio, vecchia_via = "layout: post", "", None
    else:
        slug = re.sub(r"^\d{4}-\d\d-\d\d-", "", percorso.stem)
        fm, vecchio = dividi(percorso.read_text(encoding="utf-8"))
        vecchia_via = urllib.request.unquote(urlsplit(leggi(str(percorso))["url"]).path)
    prima = yaml.safe_load(fm)

    corpo = verso_sito(risposta["markdown"], lambda u: salva_immagine(u, slug_da(slug)))
    if not corpo.strip():
        raise DaCorreggere("L'articolo è vuoto.")
    file_ = prop["Copertina"]["files"]
    if file_:
        copertina = (file_[0].get("external") or file_[0]["file"])["url"]
        copertina = (salva_immagine(copertina, slug_da(slug)) if da_scaricare(copertina)
                     else copertina.removeprefix(SITO))
    else:
        m = re.search(r"!\[(?:\\.|[^\]])*\]\(([^)\s]+)\)", corpo)
        copertina = m[1] if m else None

    fm = imposta(fm, "title", titolo) if prima.get("title") != titolo else fm
    if nuovo or leggi(str(percorso))["giorno"] != quando.date():
        fm = imposta(fm, "date", f"{quando:%Y-%m-%d %H:%M:%S %z}")
    if nuovo:
        fm = imposta(fm, "permalink", via)
    if " ".join(str(prima.get("excerpt") or "").split()) != riassunto:
        fm = imposta(fm, "excerpt", riassunto or None)
    if (prima.get("categories") or [None])[0] != categoria:
        fm = imposta(fm, "categories", [categoria])
        if vecchia_via and not prima.get("permalink"):
            fm = imposta(fm, "permalink", vecchia_via)  # L'indirizzo non deve cambiare.
    tag = [t["name"] for t in prop["Tag"]["multi_select"]]
    if nuovo or {t.casefold() for t in tag} != {str(t).casefold() for t in prima.get("tags") or []}:
        fm = imposta(fm, "tags", tag)
    if (prima.get("image") or "").removeprefix(SITO) != (copertina or ""):
        fm = imposta(fm, "image", copertina)
    if prima.get("published") is False:
        fm = imposta(fm, "published", None)
    if nuovo:
        fm = imposta(fm, "notion_id", pagina["id"])
    elif confrontabile(corpo) == confrontabile(verso_sito(verso_notion(vecchio), str)):
        corpo = vecchio  # Solo le proprietà sono cambiate: il testo resta com'era.
    else:
        fm = imposta(fm, "last_modified_at", f"{adesso:%Y-%m-%d %H:%M:%S %z}")
        corpo = "\n" + corpo
    if nuovo:
        corpo = "\n" + corpo
    percorso.write_text(f"---\n{fm}\n---\n{corpo}", encoding="utf-8")

    articolo = leggi(str(percorso))
    recente = (adesso.date() - articolo["giorno"]).days <= MAX_GIORNI
    return {
        "stato": "Pubblicato", "file": percorso.as_posix(), "link": articolo["url"],
        "slug": articolo["url"].rstrip("/").rsplit("/", 1)[1],
        "data": None if prop["Data"]["date"] else quando.date().isoformat(),
        "condividi": nuovo and recente,
        "esito": f"{'Pubblicato' if nuovo else 'Aggiornato'} il {adesso:%d/%m/%Y alle %H:%M}. "
                 "Il sito si aggiorna in pochi minuti.",
    }


def ritira(pagina, adesso):
    percorso = file_della(pagina)
    if not percorso:
        raise DaCorreggere("Questo articolo non è sul sito, quindi non c'è nulla da ritirare.")
    fm, corpo = dividi(percorso.read_text(encoding="utf-8"))
    percorso.write_text(f"---\n{imposta(fm, 'published', False)}\n---\n{corpo}", encoding="utf-8")
    return {"stato": "Ritirato", "file": percorso.as_posix(),
            "esito": f"Ritirato il {adesso:%d/%m/%Y alle %H:%M}. "
                     "Per rimetterlo online usa \"Da pubblicare\"."}


def pubblica():
    adesso = datetime.now(ROMA).replace(microsecond=0)
    esiti = {}
    for pagina in con_stato("Da pubblicare", "Da ritirare"):
        stato = pagina["properties"]["Stato"]["status"]["name"]
        try:
            esito = (ritira if stato == "Da ritirare" else prepara)(pagina, adesso)
        except DaCorreggere as e:
            esito = {"stato": "Errore", "esito": str(e)}
        except Exception as e:  # Un articolo difettoso non deve fermare gli altri.
            print(f"::error::{testo(pagina, 'Titolo')}: {e}")
            esito = {"stato": "Errore", "esito": "Problema tecnico: rimetti lo Stato su "
                     f"\"Da pubblicare\" per riprovare. Dettaglio: {str(e)[:300]}"}
        if esito is None:
            messaggio = "In attesa: uscirà alla data indicata."
            if testo(pagina, "Esito") != messaggio:
                notion("PATCH", f"pages/{pagina['id']}", {"properties": {"Esito": rich(messaggio)}})
            continue
        esiti[pagina["id"]] = esito
        print(f"{esito['stato']}: {esito.get('file') or testo(pagina, 'Titolo')}")
    ESITI.write_text(json.dumps(esiti), encoding="utf-8")
    da_condividere = [e["file"] for e in esiti.values() if e.get("condividi")]
    if len(da_condividere) > MAX_ARTICOLI:
        print(f"::warning::condivido solo {MAX_ARTICOLI} articoli su {len(da_condividere)}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"condividi={' '.join(sorted(da_condividere)[-MAX_ARTICOLI:])}\n")
    return 0


def conferma():
    for id_, e in json.loads(ESITI.read_text(encoding="utf-8")).items():
        p = {"Stato": {"status": {"name": e["stato"]}}, "Esito": rich(e["esito"])}
        if e.get("file"):
            p["File"] = rich(e["file"])
        if e.get("link"):
            p["Link"] = {"url": e["link"]}
            p["Slug"] = rich(e["slug"])
        if e.get("data"):
            p["Data"] = {"date": {"start": e["data"]}}
        notion("PATCH", f"pages/{id_}", {"properties": p})
    return 0


if __name__ == "__main__":
    if not os.environ.get("NOTION_TOKEN"):
        sys.exit("NOTION_TOKEN non è impostato.")
    sys.exit({"importa": importa, "pubblica": pubblica, "conferma": conferma}[sys.argv[1]]())
