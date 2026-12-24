"""Condivide i nuovi articoli su Telegram (bot) e su X e Instagram (Buffer).

Lo avvia .github/workflows/condividi-social.yml dopo ogni push con nuovi file
in _posts. Con PROVA=true mostra i testi senza pubblicare nulla.
"""
import base64
import html
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

SITO = "https://nomar.in"
# Evita raffiche quando si caricano molti articoli o si importa l'archivio.
MAX_ARTICOLI = 3
MAX_GIORNI = 7
ATTESA_SITO = 15 * 60
AGENTE = "nomarin-condivisione/1.0"


def richiesta(url, dati=None, intestazioni=None, timeout=90):
    req = urllib.request.Request(
        url, data=dati, headers={"User-Agent": AGENTE, **(intestazioni or {})}
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        # L'indirizzo di Telegram contiene il token: non va mai stampato.
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:500]}") from None


def nuovi_file(prima, dopo):
    if not prima or set(prima) == {"0"}:
        return []
    out = subprocess.run(
        ["git", "-c", "core.quotepath=off", "diff", "--name-only", "--diff-filter=A",
         "-M", prima, dopo, "--", "_posts"],
        check=True, capture_output=True, text=True,
    ).stdout
    return [f for f in out.splitlines() if f.endswith((".md", ".markdown"))]


def primo_paragrafo(corpo):
    """Primo paragrafo di testo, senza Markdown: serve se manca il riassunto."""
    for blocco in re.split(r"\n\s*\n", corpo):
        blocco = blocco.strip()
        if not blocco or re.match(r"[<#!>{|`\-*_]{1}(?![*_]?\w)|[<#!>{|`]", blocco):
            continue
        blocco = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", blocco)
        blocco = re.sub(r"\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", r"\1", blocco)
        return re.sub(r"\*+|`|(?<!\w)_|_(?!\w)", "", blocco)
    return ""


def leggi(percorso):
    testo = Path(percorso).read_text(encoding="utf-8")
    m = re.match(r"---\s*\n(.*?)\n---\s*(?:\n|$)", testo, re.S)
    if not m:
        raise ValueError(f"{percorso}: intestazione mancante")
    fm = yaml.safe_load(m.group(1)) or {}
    nome = re.match(r"(\d{4}-\d\d-\d\d)-(.+)\.\w+$", Path(percorso).name)
    if not nome:
        raise ValueError(f"{percorso}: nome del file non valido")
    giorno = date.fromisoformat(str(fm.get("date") or nome[1])[:10])
    categorie = fm.get("categories") or fm.get("category") or []
    if isinstance(categorie, str):
        categorie = categorie.split()
    slug = fm.get("slug") or nome[2]
    via = fm.get("permalink") or "/" + "/".join([*(str(c).lower() for c in categorie), slug]) + "/"
    sommario = re.sub(r"<[^>]+>", "", str(fm.get("excerpt") or fm.get("description") or primo_paragrafo(testo[m.end():])))
    immagine = fm.get("image") or ""
    if isinstance(immagine, dict):
        immagine = immagine.get("path") or immagine.get("feature") or ""
    if immagine.startswith("/"):
        immagine = SITO + immagine
    return {
        "file": percorso,
        "titolo": str(fm.get("title") or slug).strip(),
        "sommario": " ".join(sommario.split()),
        "url": SITO + urllib.request.quote(via, safe="/%"),
        "immagine": immagine,
        "giorno": giorno,
        "pubblico": fm.get("published", True) is not False,
    }


def peso_x(testo):
    """Conteggio di X, per eccesso: emoji e simboli valgono 2."""
    return sum(1 if ord(c) < 0x1100 or 0x2000 <= ord(c) <= 0x201F else 2 for c in testo)


def accorcia(testo, massimo, misura=len):
    if misura(testo) <= massimo:
        return testo
    while testo and misura(testo) + 2 > massimo:
        testo = testo[:-1]
    return testo.rsplit(" ", 1)[0].rstrip(" ,;:.-") + "…"


def testo_x(p):
    # Un link vale 23 caratteri; ogni parte è separata da due "a capo".
    titolo = accorcia(p["titolo"], 280 - 23 - 2, peso_x)
    resto = 280 - 23 - 4 - peso_x(titolo)
    parti = [titolo]
    if p["sommario"] and resto >= 40:
        parti.append(accorcia(p["sommario"], resto, peso_x))
    return "\n\n".join([*parti, p["url"]])


def testo_telegram(p):
    parti = [f"<b>{html.escape(p['titolo'], quote=False)}</b>"]
    if p["sommario"]:
        parti.append(html.escape(accorcia(p["sommario"], 800), quote=False))
    return "\n\n".join([*parti, html.escape(p["url"])])


def testo_instagram(p):
    parti = [p["titolo"]]
    if p["sommario"]:
        parti.append(accorcia(p["sommario"], 1500))
    return "\n\n".join([*parti, "Articolo completo su nomar.in"])


def attendi_online(url):
    fine = time.monotonic() + ATTESA_SITO
    while True:
        try:
            richiesta(url, timeout=30)
            return
        except (RuntimeError, OSError) as e:
            if time.monotonic() > fine:
                raise RuntimeError(f"{url} non è online: {e}") from None
            time.sleep(20)


def pubblica_telegram(p):
    corpo = {
        "chat_id": os.environ["TELEGRAM_CANALE"],
        "text": testo_telegram(p),
        "parse_mode": "HTML",
        "link_preview_options": {"url": p["url"], "prefer_large_media": True},
    }
    richiesta(
        f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
        json.dumps(corpo).encode(), {"Content-Type": "application/json"},
    )


def buffer(query, variabili=None):
    risposta = json.loads(richiesta(
        "https://api.buffer.com",
        json.dumps({"query": query, "variables": variabili or {}}).encode(),
        {"Content-Type": "application/json",
         "Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}"},
    ))
    if risposta.get("errors"):
        raise RuntimeError(f"Buffer: {risposta['errors'][0].get('message')}")
    return risposta["data"]


def canale_buffer(servizio):
    """Restituisce (organizzazione, canale), oppure None se non è collegato."""
    trovati = []
    for org in buffer("{ account { organizations { id } } }")["account"]["organizations"]:
        dati = buffer(
            "query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id service } }",
            {"o": org["id"]},
        )
        trovati += [(org["id"], c["id"]) for c in dati["channels"] if c["service"] == servizio]
    if len(trovati) > 1:
        raise RuntimeError(f"Buffer ha più canali {servizio} collegati: lasciane uno solo")
    return trovati[0] if trovati else None


def immagine_instagram(url):
    """JPEG con proporzioni accettate da Instagram (da 4:5 a 1,91:1)."""
    from PIL import Image, ImageOps

    img = ImageOps.exif_transpose(Image.open(io.BytesIO(richiesta(url))))
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        sfondo = Image.new("RGBA", img.size, "white")
        img = Image.alpha_composite(sfondo, img)
    img = img.convert("RGB")
    rapporto = img.width / img.height
    ammesso = min(max(rapporto, 0.8), 1.91)
    if ammesso != rapporto:
        if rapporto > ammesso:
            misura = (round(img.height * ammesso), img.height)
        else:
            misura = (img.width, round(img.width / ammesso))
        img = ImageOps.fit(img, misura)
    img.thumbnail((1440, 1800))
    out = io.BytesIO()
    img.save(out, "JPEG", quality=90)
    return out.getvalue()


def carica_buffer(org, dati):
    def b64(s):
        return base64.b64encode(s.encode()).decode()

    risposta = json.loads(richiesta("https://uploads.buffer.com/uploads", dati, {
        "Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}",
        "Tus-Resumable": "1.0.0",
        "Content-Type": "application/offset+octet-stream",
        "Upload-Length": str(len(dati)),
        "Upload-Metadata": f"filename {b64('copertina.jpg')},organizationId {b64(org)}",
    }))
    return risposta["id"]


def pubblica_buffer(p, destinazione, testo, instagram=False):
    org, canale = destinazione
    dati = {
        "text": testo,
        "channelId": canale,
        "schedulingType": "automatic",
        "mode": "customScheduled",
        "dueAt": (datetime.now(timezone.utc) + timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
    }
    if instagram:
        dati["assets"] = [{"image": {
            "id": carica_buffer(org, immagine_instagram(p["immagine"])),
            "metadata": {"altText": p["titolo"]},
        }}]
        dati["metadata"] = {"instagram": {"type": "post", "shouldShareToFeed": True}}
    esito = buffer(
        "mutation($i: CreatePostInput!) { createPost(input: $i) {"
        " ... on PostActionSuccess { post { id } } ... on MutationError { message } } }",
        {"i": dati},
    )["createPost"]
    if not esito.get("post"):
        raise RuntimeError(f"Buffer: {esito.get('message')}")


def main():
    servizio = os.environ["SERVIZIO"]
    prova = os.environ.get("PROVA") == "true"
    scelto = os.environ.get("POST")
    if scelto:
        articoli = [leggi(scelto)]
    else:
        limite = date.today() - timedelta(days=MAX_GIORNI)
        articoli = [leggi(f) for f in nuovi_file(os.environ.get("PRIMA"), os.environ["DOPO"])]
        articoli = [p for p in articoli if p["pubblico"] and p["giorno"] >= limite]
        articoli.sort(key=lambda p: p["giorno"])
        if len(articoli) > MAX_ARTICOLI:
            print(f"::warning::{len(articoli)} articoli nuovi: condivido solo i {MAX_ARTICOLI} più recenti")
            articoli = articoli[-MAX_ARTICOLI:]
    if not articoli:
        print("Nessun articolo nuovo da condividere.")
        return 0

    testo = {"telegram": testo_telegram, "x": testo_x, "instagram": testo_instagram}[servizio]
    if prova:
        for p in articoli:
            print(f"--- {servizio}: {p['file']}\n{testo(p)}\n")
        return 0

    segreto = "TELEGRAM_BOT_TOKEN" if servizio == "telegram" else "BUFFER_API_KEY"
    if not os.environ.get(segreto):
        print(f"::warning::{segreto} non è impostato: {servizio} saltato")
        return 0
    destinazione = None
    if servizio != "telegram":
        destinazione = canale_buffer({"x": "twitter"}.get(servizio, servizio))
        if not destinazione:
            print(f"::warning::{servizio} non è collegato a Buffer: saltato")
            return 0

    errori = 0
    for p in articoli:
        try:
            if servizio == "instagram" and not p["immagine"]:
                print(f"::warning::{p['file']} non ha una copertina: Instagram saltato")
                continue
            attendi_online(p["url"])
            if servizio == "telegram":
                pubblica_telegram(p)
            else:
                pubblica_buffer(p, destinazione, testo(p), servizio == "instagram")
            print(f"{servizio}: condiviso {p['url']}")
        except Exception as e:
            errori += 1
            print(f"::error::{servizio}, {p['file']}: {e}")
    return 1 if errori else 0


if __name__ == "__main__":
    sys.exit(main())
