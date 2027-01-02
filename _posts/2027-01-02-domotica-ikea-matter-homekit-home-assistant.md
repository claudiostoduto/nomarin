---
layout: post
title: "Provo la domotica di Ikea: sensori Matter senza hub, con HomePod e Home Assistant"
date: "2027-01-02 08:00:00 +0100"
permalink: "/tecnologia/domotica-ikea-matter-homekit-home-assistant/"
excerpt: "Sensori Ikea Matter da 7,95 euro, senza hub Ikea: perché li provo con HomePod, HomeKit e Home Assistant su Mac mini M1."
categories: [Tecnologia]
tags: [ikea, domotica ikea, domotica, homekit, home assistant, matter, thread, apple, mac mini m1 2020]
image: "/assets/images/notion/domotica-ikea-matter-homekit-home-assistant/fef912b33c74.jpg"
notion_id: "447578cf-041e-8123-882c-e471be82cb59"
---

Sto ricalibrando la casa e ho deciso di provare la <b>domotica di Ikea</b>. Questa non è una recensione, ma il racconto di come ci sono arrivato e di cosa voglio farci.

In breve: sono sensori che costano poco, parlano <b>Matter</b> e non hanno bisogno dell'hub di Ikea. A me basta l'HomePod che ho già in casa.

![Il negozio Ikea di Sesto Fiorentino. Foto di [Sailko](https://commons.wikimedia.org/wiki/File:Sesto_fiorentino,_ikea_%28osmannoro%29.JPG), Wikimedia Commons, CC BY 3.0](/assets/images/notion/domotica-ikea-matter-homekit-home-assistant/47f2a391ccc1.jpg)

---

## Si parte da HomeKit, che resta la base

Da anni casa mia gira su <b>HomeKit</b>, tra app Casa e Siri. L'ho [scelto conoscendone i limiti](/tecnologia/sono-passato-ad-homekit-come-riferimento/), per due motivi: la privacy e la voglia di non avere malfunzionamenti. I dispositivi che ho tenuto non mi hanno mai dato problemi e [dopo sei mesi](/tecnologia/come-va-con-homekit-dopo-circa-sei/) lo avevo già messo nero su bianco.

Sono contento, quindi. Però la tecnologia si è evoluta, è arrivato Matter e io voglio fare qualcosa in più su ottimizzazione, gestione e visione globale di tutto quello che ho in casa.

L'idea è semplice: <b>HomeKit resta la base</b>, con le luci e alcune automazioni, e piano piano ci affianco <b>Home Assistant</b>.

---

## Home Assistant sul Mac mini M1

Home Assistant non è per tutti, va studiato. Io ci sto dietro da un po', dopo una prima esperienza che non mi aveva entusiasmato. All'epoca girava su un Raspberry Pi, con cui non ho mai avuto un buon rapporto.

Questa volta avevo fermo il mio [Mac mini M1](/tecnologia/ho-comprato-un-mac-mini/). L'ho messo nel mobile BESTÅ di Ikea sotto la TV, con il suo supporto avvitato, collegato in HDMI al televisore come backup e con mouse e tastiera pronti. Fa tutte quelle attività di casa che devono restare sempre accese e che prima affidavo al piccolo server.

![Un Mac mini, il computer su cui ora gira il mio Home Assistant. Foto di Teddy GR su Unsplash](https://images.unsplash.com/photo-1636298813354-00d8200924a2?w=1600&q=80&fm=jpg)

Ho scoperto che su macOS Home Assistant gira dentro una <b>macchina virtuale</b> e che la procedura è completamente guidata. Io non ho fatto praticamente nulla: è l'installer a proporla, e nel frattempo seguivo le guide in parallelo.

L'unica modifica rispetto allo standard riguarda la memoria:

- di base la macchina virtuale prende <b>4 GB di RAM</b>;
- io gliene ho dati <b>2 GB</b>, che è il minimo previsto dalla documentazione.

Il motivo è pratico: il mio Mac mini ha 8 GB in tutto e ci gira regolarmente anche [Claude](/tecnologia/amore-con-claude-ai/). In 15 minuti, 20 al massimo, era online e stava già trovando i dispositivi sulla rete locale.

![La dashboard dimostrativa di Home Assistant. Immagine del progetto Home Assistant, Wikimedia Commons, Apache 2.0](https://upload.wikimedia.org/wikipedia/commons/d/d8/Home_Assistant_Dashboard.png)

### Stavolta vado piano

La volta scorsa avevo combinato un pasticcio con le entità, per cui oggi aggiungo le cose una alla volta. Un esempio? <b>Non collego il FRITZ!Box</b>. Si porterebbe dietro tutti i dispositivi connessi alla rete, molti dei quali doppi, e poi andrebbero tolti a mano.

---

## Perché proprio i sensori Ikea

Mi sono imbattuto nei sensori smart di Ikea. Funzionano con <b>Matter su Thread</b> e la parte che mi ha convinto è questa: <b>non serve l'hub di Ikea</b>.

Serve però qualcosa in casa che faccia da ponte per la rete Thread, il cosiddetto <i>border router</i>. Se avete un HomePod mini, un HomePod di seconda generazione o una Apple TV 4K con supporto Thread, siete già a posto.

![Un HomePod. Quello in foto è il primo modello, che non ha Thread: servono la seconda generazione o il mini. Foto di [KKPCW](https://commons.wikimedia.org/wiki/File:HomePod_in_Apple_Store_Nagoya_Sakae.jpg), Wikimedia Commons, CC BY-SA 4.0](/assets/images/notion/domotica-ikea-matter-homekit-home-assistant/6325863b0a95.jpg)

Il procedimento, sulla carta, è questo:

1. si prende il prodotto;
2. si inquadra il codice dall'app Casa;
3. lo si aggiunge alla propria abitazione.

Niente app in più e niente scatolotto in più attaccato al router.

### Quanto costano

| Prodotto | A cosa serve | Prezzo |
| --- | --- | --- |
| MYGGBETT | Sensore porta/finestra | 7,95 € |
| MYGGSPRAY | Sensore di movimento | 7,95 € |
| KLIPPBOK | Sensore perdite d'acqua | 7,95 € |
| GRILLPLATS | Presa smart | da 6,95 € |

In gamma c'è anche TIMMERFLOTTE, che misura temperatura e umidità. Occhio alle batterie: per il MYGGBETT, ad esempio, la pila AAA va comprata a parte.

---

## Zigbee o Thread?

Prima di scoprire questi sensori avevo comprato su Amazon <b>tre sensori Zigbee per le porte</b>, spendendo circa 30 euro. Li uso tramite un hub Moes. Su AliExpress si parte da 9 o 10 euro tra prodotto e importazione, più l'attesa.

Ikea quindi è competitiva, e il prodotto lo prendo in negozio il giorno stesso.

|  | Zigbee | Thread (Matter) |
| --- | --- | --- |
| Cosa serve | Un hub Zigbee | Un border router, come HomePod o Apple TV compatibili |
| Batteria | Consuma meno, ed è il suo punto forte | Consuma un po' di più |
| App Casa di Apple | Solo se l'hub è compatibile | Diretto, si inquadra il codice |
| Quanto ho visto | Circa 10 € a sensore | 7,95 € a sensore da Ikea |

Dipende tutto da <b>come volete mappare la casa</b>. Se avete già un hub Zigbee che funziona, non c'è motivo di buttare via niente. Se partite da zero e avete un HomePod, io guarderei prima qui.

Nel mio caso le porte e le finestre importanti sono già coperte: mi servono per l'allarme e per il termostato, così il riscaldamento non lavora con la finestra aperta.

---

## HomeKit e Home Assistant insieme

Ho messo in comunicazione HomeKit e Home Assistant. L'obiettivo è aggiungere i dispositivi da una parte e ritrovarmeli anche dall'altra, saltando le varie app dei produttori: i sensori e le telecamere Aqara, quelli Zigbee e così via.

Con i prodotti Matter c'è un passaggio da conoscere: <b>non passano da soli</b>. Un sensore aggiunto all'app Casa va condiviso anche con Home Assistant:

1. aprite l'app di Home Assistant sul telefono;
2. andate in <b>Impostazioni</b>, poi nella sezione dedicata a Matter;
3. scegliete di aggiungere un dispositivo e indicate che è <b>già in uso</b> in Apple Casa;
4. seguite la procedura di condivisione.

Da quel momento lo stesso sensore risponde a tutti e due.

---

## Due cose da sapere prima di comprarli

Non è tutto perfetto. Su GitHub c'è una segnalazione di utenti che vedono MYGGBETT e MYGGSPRAY <b>perdere la connessione con Home Assistant</b>, anche usando un HomePod mini come ponte.

Inoltre, chi usa un border router Apple non può aggiornare il firmware dei dispositivi Thread da Home Assistant.

Sono proprio gli aspetti da tenere d'occhio durante la prova.

---

## Per ora mi fermo qui

Li provo e vi aggiorno. Di Home Assistant parlerò meglio quando avrò configurato tutto per bene: di idee ne ho parecchie e voglio applicarle un poco alla volta. Intanto, se vi interessa usarlo anche fuori casa, ho scritto una [guida su Tailscale](/tecnologia/tailscale-home-assistant-guida/).

E voi cosa usate in casa: Zigbee, Thread o ancora il caro vecchio Wi-Fi? Qualcuno ha già questi sensori Ikea? Raccontatemi come vanno.

---

## Fonti

- [Ikea Italia: MYGGBETT, sensore porta/finestra](https://www.ikea.com/it/it/p/myggbett-sensore-porta-finestra-smart-00624705/)
- [XiaomiToday: prezzi di prese e sensori Matter di Ikea](https://www.xiaomitoday.it/ikea-smart-home-prese-sensori-matter-prezzi-costi.html)
- [Macitynet: i 21 dispositivi Matter di Ikea](https://www.macitynet.it/ikea-annuncia-21-dispositivi-matter-per-la-casa-smart/)
- [Home Assistant: installazione su macOS](https://www.home-assistant.io/installation/macos)
- [Home Assistant: integrazione Matter](https://www.home-assistant.io/integrations/matter/)
- [GitHub: segnalazione sulle disconnessioni di MYGGBETT e MYGGSPRAY](https://github.com/home-assistant/core/issues/162230)
