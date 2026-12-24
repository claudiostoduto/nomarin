---
layout: post
title: "PEC Aruba su iPhone, Android e Outlook: parametri IMAP e SMTP"
date: "2021-10-16 18:23:00 +0200"
last_modified_at: "2026-12-24 22:00:00 +0100"
excerpt: "I parametri per configurare la PEC Aruba: server IMAP, POP3 e SMTP, porte, password per le app e procedura su iPhone, iPad, Android, Gmail e Outlook."
categories: [Tecnologia]
tags: [PEC, Aruba, iPhone, Gmail, Outlook]
image: "https://substack-post-media.s3.amazonaws.com/public/images/d6500418-a3f7-42d0-b43e-da195ead6f29_7380x3400.png"
---
*Guida aggiornata il 24 dicembre 2026.*

Puoi usare la **PEC Aruba** nel programma di posta che hai già, senza installare l'app Aruba PEC. Qui trovi prima i parametri, poi i passaggi per i vari dispositivi.

## Parametri PEC Aruba: IMAP, POP3 e SMTP

| Voce | Server | Porta | Sicurezza |
|---|---|---|---|
| Posta in arrivo IMAP (consigliato) | `imaps.pec.aruba.it` | 993 | SSL/TLS |
| Posta in arrivo POP3 | `pop3s.pec.aruba.it` | 995 | SSL/TLS |
| Posta in uscita SMTP | `smtps.pec.aruba.it` | 465 | SSL/TLS |

- **Nome utente:** il tuo indirizzo PEC completo, sia in arrivo sia in uscita.
- **Autenticazione SMTP:** richiesta.
- **Password:** quella della casella. Se hai la verifica in due passaggi, serve la password per i programmi di posta.
- **Account multiutente:** il nome utente è nel formato `multiutente/nomecasella@dominio`.

Meglio IMAP: tiene messaggi e cartelle sincronizzati tra i dispositivi. POP3 scarica solo la Posta in arrivo.

## Verifica in due passaggi: la password per le app

Con la verifica in due passaggi attiva, la password normale non funziona nei programmi di posta.

1. Accedi a [Gestione account PEC](https://account.aruba.it/pec) e conferma con l'app Aruba PEC.
2. Vai in **Sicurezza**, poi **Password per programmi di posta** e tocca **Attiva**.
3. Copia subito la password: non potrai rivederla.

**Attenzione: la password scade dopo 6 mesi.** Se la PEC smette all'improvviso di funzionare sul telefono, controlla prima questo. Puoi posticipare la scadenza o generarne una nuova.

## Configurare la PEC Aruba su iPhone e iPad (app Mail)

![Configurazione PEC Aruba su iPhone: aggiunta dell'account](https://substack-post-media.s3.amazonaws.com/public/images/d6500418-a3f7-42d0-b43e-da195ead6f29_7380x3400.png)

![Configurazione PEC Aruba su iPhone: server di posta](https://substack-post-media.s3.amazonaws.com/public/images/8537d619-0ae4-4cc2-8cf5-8ce851455375_5520x3400.png)

1. Apri **Impostazioni**, poi **App**, **Mail** e **Account Mail**.
2. Tocca **Aggiungi account**, inserisci l'indirizzo PEC e tocca **Avanti**.
3. Tocca **Aggiungi un altro account**, poi **Account Mail**.
4. Inserisci nome, indirizzo PEC, password e una descrizione (io ho messo un banale "PEC").
5. Seleziona **IMAP** e inserisci i server in arrivo e in uscita indicati sopra, con nome utente e password in entrambi.
6. Tocca **Avanti**, poi **Salva**.

## Configurare la PEC Aruba nell'app Gmail

- **Android:** menu, **Impostazioni**, **Aggiungi account**, **Altro**. Inserisci l'indirizzo PEC e scegli **Configurazione manuale**, poi **IMAP**.
- **iPhone e iPad:** tocca l'immagine del profilo, **Aggiungi un altro account**, poi **Altro (IMAP)**.

In entrambi i casi usa i parametri della tabella. Da Gmail web non puoi più aggiungere la PEC con il recupero POP3 per i nuovi account.

## Configurare la PEC Aruba su Outlook

Aggiungi un account scegliendo la configurazione manuale **IMAP** e inserisci server, porte e sicurezza della tabella. I menu cambiano tra le versioni di Outlook, i parametri no.

## Se non funziona

- Controlla che il nome utente sia l'indirizzo PEC completo.
- Con la verifica in due passaggi, usa la password per i programmi di posta e controlla che non sia scaduta.
- Verifica nella Webmail PEC che il protocollo che usi (IMAP, POP3 o SMTP) sia attivo.

## Mail o app Aruba PEC?

Un client generico potrebbe non mostrare bene allegati e ricevute di accettazione e consegna. Se ti serve solo consultare la PEC, Mail va benissimo: io preferisco così, per non avere un'altra app installata. Se la usi per invii importanti, controlla le ricevute nella Webmail o nell'app Aruba PEC.

Fonti ufficiali: [parametri Aruba](https://guide.aruba.it/pec/configurazione-programmi-di-posta/client-posta-e-dispositivi-mobili), [password per i programmi di posta](https://guide.aruba.it/pec/account-e-sicurezza/password/generare-password-programmi-posta), [PEC su Gmail](https://guide.aruba.it/pec/configurazione-programmi-di-posta/configurazione-gmail) e [account email su iPhone](https://support.apple.com/it-it/102619).

Se ti interessa la posta su iPhone, leggi anche [come configurare un dominio email personalizzato con iCloud](/tecnologia/come-configurare-il-dominio-email-personalizzato-icloud/).
