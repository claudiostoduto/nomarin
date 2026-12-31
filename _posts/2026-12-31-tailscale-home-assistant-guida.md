---
layout: post
title: "Tailscale su Home Assistant: come installarlo e accedere da remoto"
date: "2026-12-31 08:00:00 +0100"
permalink: "/tecnologia/tailscale-home-assistant-guida/"
excerpt: "Come installare Tailscale su Home Assistant e accedere da remoto senza aprire porte: i passaggi, l'IP dedicato e l'automazione su iPhone."
categories: [Tecnologia]
tags: [home assistant, tailscale, accesso remoto home assistant, domotica, vpn, iPhone]
image: "/assets/images/notion/tailscale-home-assistant-guida/6e3657c2579c.png"
notion_id: "445578cf-041e-8160-b6e7-f13444404ecd"
---

Uso già <b>Tailscale</b> per entrare nella rete di casa da fuori con iPad, iPhone e Mac. Ne avevo accennato quando ho raccontato del [MacBook Air M1 trasformato in server](/tecnologia/ho-comprato-un-macbook-air-m1-con/).

Mancava un pezzo: <b>Home Assistant</b>. L'ho integrato ed è stato semplice e rapido. In questa guida trovi tutti i passaggi, più il trucco su iPhone per non doverci pensare ogni volta.

---

## In breve

- Installi l'app Tailscale dentro Home Assistant e fai l'accesso.
- Home Assistant riceve un <b>indirizzo IP dedicato</b>, di quelli che iniziano con <code>100.</code>.
- Installi Tailscale su telefono, tablet o computer con lo stesso account.
- Quando sei fuori casa attivi Tailscale e apri quell'indirizzo.

Niente porte aperte sul router e niente Home Assistant esposto su internet.

---

## Attenzione: app e integrazione sono due cose diverse

Qui è facile confondersi, perché si chiamano entrambe Tailscale.

|  | App Tailscale (ex add-on) | Integrazione Tailscale |
| --- | --- | --- |
| A cosa serve | Collega Home Assistant alla tua rete Tailscale | Mostra lo stato dei dispositivi della rete |
| Ti fa entrare da remoto? | <b>Sì</b> | No |
| Dove si trova | Impostazioni > App | Impostazioni > Dispositivi e servizi |
| È necessaria? | Sì | No, è facoltativa |

Per accedere da fuori ti serve <b>l'app</b>. L'integrazione è un extra, e la trovi più avanti.

---

## Cosa ti serve

- Un account Tailscale. Per uso personale c'è un piano gratuito.
- <b>Home Assistant OS</b>, cioè la versione che ha il negozio delle app. Fino a poco tempo fa si chiamavano add-on, o componenti aggiuntivi.
- Un computer con Chrome per il primo accesso: la documentazione avvisa che altri browser possono dare problemi in quel passaggio.

Se usi Home Assistant in un container Docker, il negozio delle app non c'è: Tailscale va installato direttamente sulla macchina che lo ospita.

![La dashboard dimostrativa di Home Assistant. Immagine: demo di Home Assistant, da [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Home_Assistant_Dashboard.png), [licenza Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)](/assets/images/notion/tailscale-home-assistant-guida/6e3657c2579c.png)

---

## Come installare Tailscale su Home Assistant

### 1. Installa l'app

1. Vai in <b>Impostazioni > App</b> e premi il pulsante per installare una nuova app.
2. Cerca <b>Tailscale</b> e aprila.
3. Premi <b>Installa</b>.

### 2. Avviala

1. Nella scheda Informazioni attiva <b>Watchdog</b>, così l'app riparte da sola se si blocca.
2. Controlla che sia attivo anche l'avvio insieme al sistema.
3. Premi <b>Avvia</b>.

### 3. Collega il tuo account

1. Premi <b>Apri interfaccia web</b>. Se non succede nulla, controlla che il browser non stia bloccando i pop-up.
2. Accedi con il tuo account Tailscale e conferma la connessione.
3. Apri la [console di Tailscale](https://login.tailscale.com/admin/machines): tra le macchine deve comparire Home Assistant, di solito con il nome <code>homeassistant</code>.

### 4. Copia l'indirizzo IP dedicato

Accanto al nome trovi il suo IP, che inizia con <code>100.</code>. Segnatelo: è l'indirizzo che userai da fuori.

### 5. Disattiva la scadenza della chiave

È il passaggio che si dimentica sempre. Di norma Tailscale chiede ai dispositivi di autenticarsi di nuovo <b>dopo 180 giorni</b>. Se succede mentre sei in vacanza, resti chiuso fuori.

Nella console, premi i tre puntini accanto a Home Assistant e scegli <b>Disable key expiry</b>.

---

## Come accedere a Home Assistant da remoto

Installa Tailscale su iPhone, iPad o Mac, accedi con <b>lo stesso account</b> e attiva la connessione. Poi apri il browser e scrivi l'IP di Home Assistant:

```javascript
http://100.x.y.z:8123
```

Al posto di <code>100.x.y.z</code> metti il tuo indirizzo.

Una nota sulla porta: da agosto 2026, con la versione 2026.8, <b>le nuove installazioni</b> di Home Assistant OS usano la porta 80. In quel caso basta l'indirizzo senza <code>:8123</code>. Se il tuo Home Assistant è più vecchio, di norma resta la 8123.

<b>Fai subito la prova:</b> spegni il WiFi del telefono, attiva Tailscale e apri l'indirizzo con la rete mobile. Se vedi la schermata di accesso, hai finito.

![Il mio Home Assistant gira su un Mac mini M1. Foto di Teddy GR su Unsplash](https://images.unsplash.com/photo-1636298813354-00d8200924a2?w=1600&q=80&fm=jpg)

---

## L'unica accortezza: accendere Tailscale fuori casa

Quando sei sotto il WiFi di casa, Home Assistant lo raggiungi come sempre. Quando esci, invece, <b>devi essere collegato a Tailscale</b>, altrimenti quell'indirizzo non risponde.

Farlo a mano ogni volta è una scocciatura. Io l'ho risolta con un <b>comando rapido su iPhone che si attiva in automatico</b>. Hai due strade.

### Con i Comandi Rapidi

L'app Tailscale mette a disposizione alcune azioni, tra cui <b>Connect</b> e <b>Disconnect</b>. L'idea è questa:

1. Apri <b>Comandi Rapidi</b> e vai in <b>Automazione</b>.
2. Crea un'automazione legata al <b>WiFi</b> e scegli la rete di casa.
3. Quando ti colleghi alla rete di casa, fai eseguire <b>Disconnect</b>.
4. Crea la seconda automazione, per quando esci di casa, con l'azione <b>Connect</b>.
5. Per entrambe scegli l'esecuzione immediata, così l'iPhone non ti chiede conferma.

### Con VPN On Demand

È la funzione già pronta dentro Tailscale, senza comandi rapidi:

1. Apri Tailscale su iPhone e tocca la tua immagine del profilo in alto a destra.
2. Entra in <b>VPN On Demand</b> e attivalo.
3. Per la rete cellulare scegli <b>Always</b>.
4. Per il WiFi scegli <b>Except On</b> e aggiungi la rete di casa.

Così Tailscale si accende ovunque, tranne che a casa tua.

Tieni presente che su iPhone può funzionare <b>una sola VPN alla volta</b>: se ne attivi un'altra, Tailscale si scollega.

![L'iPhone può accendere e spegnere Tailscale da solo. Foto: Ahmad Ali Karim, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:IPhone_17_launch_at_Apple_TRX_Malaysia_76.jpg), [CC0](https://creativecommons.org/publicdomain/zero/1.0/)](/assets/images/notion/tailscale-home-assistant-guida/7a7d33005c29.jpg)

---

## Facoltativo: usare un indirizzo HTTPS

Con l'IP funziona già tutto, e il traffico è comunque cifrato da Tailscale. Se però vuoi un indirizzo più comodo e in HTTPS, per esempio da inserire come URL esterno nell'app di Home Assistant, c'è <b>Serve</b>:

1. Nella console di Tailscale, sezione <b>DNS</b>, attiva <b>MagicDNS</b> e <b>HTTPS Certificates</b>.
2. In Home Assistant vai in <b>Impostazioni > Sistema > Rete</b>, sezione del server HTTP. Alla voce reverse proxy attiva <b>Trust X-Forwarded-For</b> e aggiungi <code>127.0.0.1</code> tra i proxy fidati.
3. Salva, attendi il riavvio e <b>conferma le nuove impostazioni</b> quando Home Assistant te lo chiede.
4. Nella configurazione dell'app Tailscale imposta la condivisione di Home Assistant su <b>serve</b> e riavvia l'app.

L'indirizzo sarà simile a questo, senza porta:

```javascript
https://homeassistant.nome-della-tua-rete.ts.net
```

Nella stessa voce trovi anche <b>Funnel</b>. Non è la stessa cosa: rende Home Assistant raggiungibile <b>da tutta internet</b>. Se lo usi solo tu, lascialo perdere.

---

## Facoltativo: aggiungere l'integrazione

Se vuoi vedere in Home Assistant quali dispositivi sono collegati, puoi aggiungere l'[integrazione ufficiale](https://www.home-assistant.io/integrations/tailscale/). È in sola lettura: controlla la rete, non la modifica.

1. Nella console di Tailscale apri <b>Trust credentials</b> e crea una credenziale <b>OAuth</b> con il permesso <b>Devices > Core > Read</b>.
2. Copia subito client ID e client secret: il secret viene mostrato <b>una volta sola</b>.
3. In Home Assistant vai in <b>Impostazioni > Dispositivi e servizi > Aggiungi integrazione</b> e cerca Tailscale.
4. Inserisci il nome della tua rete Tailscale (la tailnet), il client ID e il client secret.

Per ogni dispositivo avrai, tra le altre cose, indirizzo IP, ultimo collegamento, scadenza della chiave e aggiornamenti disponibili.

---

## Se qualcosa non funziona

- <b>La pagina non si apre da fuori:</b> controlla che Tailscale sia attivo sul telefono, poi prova con e senza <code>:8123</code>.
- <b>Il nome non funziona ma l'IP sì:</b> attiva MagicDNS nella console.
- <b>Errore 400 in HTTPS:</b> manca <code>127.0.0.1</code> tra i proxy fidati.
- <b>Dopo qualche mese non va più:</b> probabilmente è scaduta la chiave. Rifai l'accesso da casa e disattiva la scadenza.

---

## Domande frequenti

### Devo aprire porte sul router?

No. In qualche caso particolare aprirne una può aiutare la connessione diretta tra i dispositivi, ma per partire non serve.

### Tailscale è gratis?

Sì, per uso personale. A fine dicembre 2026 il piano Personal gratuito arriva a 6 utenti, senza limiti sui loro dispositivi: per una casa basta e avanza. Le condizioni possono cambiare, quindi dai un'occhiata alla [pagina dei prezzi](https://tailscale.com/pricing).

### Tutti in famiglia devono installarlo?

Sì, ogni dispositivo che vuole entrare da fuori deve avere Tailscale attivo ed essere autorizzato nella tua rete.

### Posso raggiungere anche gli altri dispositivi di casa?

Sì. Puoi installare Tailscale su ognuno, oppure far annunciare a Home Assistant tutta la rete di casa con l'opzione delle subnet, da approvare poi nella console.

---

## Ne vale la pena?

Per me sì. Se Tailscale lo usi già, aggiungere Home Assistant è un attimo. Se non lo usi, può essere la scusa giusta per iniziare. L'unica cosa a cui pensare è la connessione fuori casa, e con l'automazione su iPhone te ne dimentichi.

E tu come entri in Home Assistant quando sei fuori? Tailscale, Nabu Casa o altro?

---

## Fonti

- [Integrazione Tailscale](https://www.home-assistant.io/integrations/tailscale/), Home Assistant
- [Documentazione dell'app Tailscale per Home Assistant](https://github.com/hassio-addons/app-tailscale/blob/main/tailscale/DOCS.md), GitHub
- [Remotely access Home Assistant via Tailscale for free](https://www.tailscale.com/blog/remotely-access-home-assistant), Tailscale
- [VPN On Demand per iOS e macOS](https://tailscale.com/docs/features/client/ios-vpn-on-demand) e [azioni per Comandi Rapidi](https://tailscale.com/docs/features/mac-ios-shortcuts), Tailscale
- [Impostazioni del server HTTP](https://www.home-assistant.io/integrations/http/), Home Assistant
- [Home Assistant with Tailscale](https://raspberry.tips/en/smart-home/home-assistant-with-tailscale), [raspberry.tips](http://raspberry.tips)
