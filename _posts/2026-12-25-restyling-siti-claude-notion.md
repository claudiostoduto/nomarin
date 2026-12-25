---
layout: post
title: "Ho rifatto i miei siti in una sera con Claude e Notion"
date: "2026-12-25 08:44:23 +0100"
permalink: "/tecnologia/restyling-siti-claude-notion/"
excerpt: "Nuovo look per Mr. Claus e Nomarin, blog gestito da Notion, offerte e Chronodaddy: come ho rifatto i miei siti in una sera con Claude."
categories: [Tecnologia]
tags: [blog, Jekyll blog, Tech Review, offerte amazon]
image: "/assets/images/notion/restyling-siti-claude-notion/4cf281e68e30.jpg"
notion_id: "441578cf-041e-8164-8462-e2a223519635"
---

C’è chi la sera della Vigilia gioca a tombola. Io ho rifatto i miei siti.

A febbraio vi avevo raccontato [il mio addio a Substack](/crescita-personale/ciao-substack/) e la voglia di tornare ad avere qualcosa di mio, a compartimenti: un sito per presentarmi, un blog, uno spazio per gli orologi. L’idea era giusta, ma mancava la cura. Così mi sono messo lì con <b>Claude</b>, l’intelligenza artificiale di Anthropic, e in una sera (ok, lunga, siamo arrivati a notte fonda) abbiamo sistemato quattro progetti.

Ve li racconto uno per uno.

## Mr. Claus: la porta d’ingresso

![La nuova immagine del sito di Mr. Claus](/assets/images/notion/restyling-siti-claude-notion/4cf281e68e30.jpg)

[Mrclaus.xyz](https://mrclaus.xyz) resta quello che volevo: non un blog, ma il posto dove capire in pochi secondi chi sono e cosa faccio. È cambiato tutto il resto.

- <b>Una home minimal.</b> Via il vecchio tema, dentro una pagina sola con Chronodaddy, il blog e le offerte.
- <b>Un orologio che funziona davvero.</b> Nella sezione Chronodaddy c’è un orologio disegnato che segna l’ora di chi sta guardando. Provate, è il mio dettaglio preferito.
- <b>Una pagina Chi sono</b> nuova, con la mia storia: ex giornalista, ex podcaster in pensione.
- <b>I vecchi link recuperati.</b> Più di 250 indirizzi del passato ora portano al posto giusto, su Nomarin o su Chronodaddy, invece di dare errore.

Quest’ultimo è il lavoro che non si vede, ma chi arriva da un vecchio link apprezzerà.

## Nomarin: nuovo look e un motore che si chiama Notion

![](/assets/images/notion/restyling-siti-claude-notion/0919529e3e21.jpg)

Lo state leggendo proprio adesso, quindi potete giudicare da soli. Il [nuovo Nomarin](https://nomar.in) è bianco, nero e rosso come il logo, e mette al centro i testi.

- In home trovate subito l’ultimo articolo e l’ultima corsa.
- L’elenco è diviso per anno e si filtra per argomento con un tocco.
- Le guide più utili hanno una sezione tutta loro.
- Gli articoli di corsa hanno un grafico con il passo di ogni chilometro.
- C’è il tema scuro, che segue le impostazioni del vostro dispositivo.

Sotto il cofano il sito è molto più leggero: abbiamo tolto migliaia di righe di codice che non servivano più.

### Il blog adesso vive in un database

Qui arriva la parte che mi piace di più. Il blog è fatto con Jekyll, quindi pagine statiche e nessun costo oltre al dominio. Il rovescio della medaglia è che per scrivere bisognava mettere mano ai file. Se scrivi dal divano, magari da iPad, non è il massimo.

Ora tutti i <b>194 articoli</b> sono in un database su <b>Notion</b>. Funziona così:

1. Creo una pagina, scrivo e trascino le immagini.
2. Compilo categoria, tag, riassunto e copertina.
3. Porto lo stato su «Da pubblicare».

Al resto pensa un’automazione su GitHub, che controlla il database, prepara le immagini, pubblica l’articolo e riporta in Notion il link finale. Se qualcosa non va, trovo scritto cosa correggere. Posso anche programmare un’uscita, aggiornare un pezzo già online o ritirarlo.

Il primo articolo uscito così è [quello sul mio ginocchio](/crescita-personale/frattura-menisco/). E sì, anche questo è nato lì dentro.

## Voglio solo risparmiare: offerte e codici, senza trucchi

![](/assets/images/notion/restyling-siti-claude-notion/e4439e9c9425.jpg)

[Vogliosolorisparmiare.it](https://vogliosolorisparmiare.it) è il sito dove raccolgo le offerte che comprerei anch’io. La vecchia versione è andata in pensione e quella nuova è gialla, impossibile non vederla.

Oltre alla vetrina c’è tutto quello che le gira intorno:

- <b>Le offerte</b>, con filtri per categoria e negozio. Accanto a ognuna trovate la data della segnalazione, perché i prezzi cambiano di continuo.
- <b>I codici amico</b>, in una [pagina dedicata](https://vogliosolorisparmiare.it/codici-amico/). Per ogni invito c’è scritto quanto ricevete voi e quanto ricevo io.
- <b>La pagina Come guadagno</b>, che [spiega](https://vogliosolorisparmiare.it/trasparenza/) link affiliati e commissioni.
- <b>Il canale Telegram</b>, per chi preferisce [ricevere le segnalazioni](https://t.me/vogliosolorisparmiare) sul telefono.

Le pagine del sito si generano in automatico. A me resta la parte che conta: scegliere cosa segnalare.

Lo dico chiaramente anche qui: alcuni di quei link mi fanno guadagnare qualcosa, ed è giusto saperlo.

## Chronodaddy: sistemato e convalidato

![Citizen NY0040, uno dei video che ha il suo articolo sul sito di Chronodaddy](/assets/images/notion/restyling-siti-claude-notion/c615bc14e2a2.jpg)

A febbraio scrivevo che avrei voluto costruire qualcosa anche per <b>Chronodaddy</b>. Il [sito](https://chronodaddy.it) aveva bisogno di una bella revisione. Prima lo abbiamo analizzato, poi abbiamo corretto quello che non andava.

- <b>Ogni video è diventato un articolo.</b> Sono 97, da leggere o da guardare, e per 47 abbiamo scritto un testo di approfondimento.
- <b>Gli Shorts hanno il loro spazio</b>, separato dai video lunghi.
- <b>Le foto di Instagram</b> arrivano in home da sole.
- <b>I miei consigli su Amazon</b> sono in una piccola vetrina, con i link affiliati dichiarati.
- <b>I nuovi video e gli Shorts</b> avranno un annuncio automatico sul [canale Telegram](https://t.me/chronodaddy).

Poi le correzioni tecniche: la scheda vuota che compariva in home, le anteprime mancanti quando si condivideva un link, la lingua della pagina e il file che indica ai motori di ricerca dove trovare la mappa del sito.

## Cosa mi porto a casa

Quattro siti, ognuno con il suo compito, che finalmente si parlano tra loro. E soprattutto meno manutenzione: scrivo su Notion, carico un video su YouTube, e i siti si aggiornano.

L’intelligenza artificiale ha fatto il lavoro pesante sul codice. Le scelte, i gusti e i ripensamenti sono rimasti miei. Lo avevo già scritto a febbraio e lo confermo: per me questo è un uso sensato di questi strumenti. Poi ognuno la pensi come meglio crede, ci sta.

Fatevi un giro e, se trovate qualcosa che non funziona, [scrivetemi](mailto:hello@mrclaus.xyz). Buone feste!
