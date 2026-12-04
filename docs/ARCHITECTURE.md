# Architektura: SIP přes WebSockets v Kamailiu

Stav podle implementace a testů z 13. 11. 2026. Poslední redakce: 4. 12. 2026;
tímto datem není doložen nový test dostupnosti serveru.

## Komponenty a umístění

| Komponenta | Umístění | Odpovědnost |
|---|---|---|
| React, Vite a JsSIP | HTTPS frontend na Vercelu | SIP klient, mikrofon, příjem a ukončení hovoru |
| Kamailio | Docker na Ubuntu 24.04, Oracle VM v Curychu | SIP registrace, autentizace a směrování přes WSS |
| MariaDB 10.11 | Docker, privátní síť Compose | Účty, verze tabulek a registrační kontakty |
| coturn | Systémová služba na stejné VM mimo Compose | TURN relay pro média |
| Certbot / Let's Encrypt | Ubuntu VM | Certifikát veřejného WSS endpointu |
| Google STUN | Externí služba | Zjištění mapované adresy klienta |

Frontend: [mkzo-projekt.vercel.app](https://mkzo-projekt.vercel.app/).
SIP endpoint: `wss://mkzo-kamailio.duckdns.org:4443`.
Doména účtů: `mkzo-kamailio.duckdns.org`.

## Oddělení signalizace a médií

```mermaid
flowchart TB
    Web["Vercel: HTTPS frontend"]
    A["Alice: JsSIP a WebRTC"]
    B["Bob: JsSIP a WebRTC"]
    S["STUN: mapovaná adresa"]
    subgraph Oracle["Oracle VM: Ubuntu 24.04"]
        subgraph Compose["Docker Compose"]
            K["Kamailio: WSS 4443/tcp"]
            DB["MariaDB: interní 3306/tcp"]
        end
        T["coturn: TURN 3478/udp a tcp"]
        C["Certbot a kopie certifikátu"]
    end
    Web -->|"načtení aplikace"| A
    Web -->|"načtení aplikace"| B
    A <-->|"SIP přes WSS"| K
    B <-->|"SIP přes WSS"| K
    K <--> DB
    C -.-> K
    A -.-> S
    B -.-> S
    A <-->|"přímá média, pokud ICE uspěje"| B
    A <-->|"šifrovaná média přes relay"| T
    T <-->|"šifrovaná média přes relay"| B
```

WSS přenáší SIP zprávy a SDP, nikoli samotný hlas. Kamailio je SIP proxy a
registrar; nezpracovává ani nepřekóduje audio. Relay šipky představují logickou
záložní cestu; konkrétní ICE pár může využít TURN na jedné nebo obou stranách.

ICE vybírá funkční cestu mezi kandidáty klientů. STUN poskytuje server-reflexivní
kandidáty; průchod NAT sám nezaručuje. Pokud přímá cesta nefunguje, může ICE použít
relay kandidáta od TURN serveru. coturn pak přeposílá DTLS-SRTP pakety a v tomto
uspořádání nerozšifrovává jejich audio obsah.

## Zjednodušený průběh hovoru

```mermaid
sequenceDiagram
    participant A as Alice
    participant K as Kamailio
    participant D as MariaDB
    participant B as Bob
    Note over A,B: Oba klienti nejprve navážou WSS
    A->>K: REGISTER
    K-->>A: 401 + Digest výzva
    A->>K: REGISTER + Digest odpověď
    K->>D: Ověření účtu podle jména a domény
    K-->>A: 200 OK
    Note over B,K: Stejná registrace proběhne u Boba
    A->>K: INVITE + SDP nabídka
    Note over A,K: Případná proxy autentizace INVITE je zde vynechána
    K->>B: INVITE + SDP nabídka
    B-->>K: 180 Ringing
    K-->>A: 180 Ringing
    B-->>K: 200 OK + SDP odpověď
    K-->>A: 200 OK + SDP odpověď
    A->>K: ACK
    K->>B: ACK
    Note over A,B: ICE a DTLS: média přímo nebo přes coturn
    A->>K: BYE
    K->>B: BYE
    B-->>K: 200 OK
    K-->>A: 200 OK
```

První 401 je běžná výzva. Klient sestavuje Digest odpověď; neposílá heslo jako
čitelný parametr SIP zprávy. `auth_db` používá HA1 a `use_domain=1`, takže
stejné jméno pro localhost a veřejnou doménu označuje dva různé účty.
Kontakty WebSocket klientů zpracovávají registrar, usrloc a nathelper.
Živé TCP/TLS spojení samo není uložené v DB; v ní jsou registrační údaje.

## Síť a TLS

| Port / protokol | Účel | Zpřístupnění |
|---|---|---|
| 22/tcp | SSH správa | Podle pravidel Oracle; pro správu omezit zdroj |
| 80/tcp | ACME HTTP-01 | Ověření a obnova certifikátu |
| 4443/tcp | SIP přes WSS | Jediný veřejně publikovaný port Compose |
| 3478/udp, 3478/tcp | Přístup klienta k TURN | Samostatná služba coturn |
| 49160-49200/udp | TURN relay alokace | Rozsah nastavený v coturnu |
| 3306/tcp | MariaDB | Jen privátní síť Compose |
| 5060/udp, 5060/tcp, 8080/tcp | SIP / WS listenery | Uvnitř kontejneru; Compose je nepublikuje |

TCP přístup klienta na TURN 3478 není totéž co TCP relay k peeru: coturn má
`no-tcp-relay`, ale dovoluje připojení klienta přes TCP. TURN/TLS listener není
v testovací konfiguraci zapnutý. To nemění DTLS-SRTP šifrování samotných médií.

TLS WSS končí přímo v Kamailiu. Na hostiteli jsou kopie certifikátů v
`/etc/mkzo/tls`; kontejner je čte přes mount do `/etc/kamailio/certs`.
Certbot obnovuje originály v `/etc/letsencrypt/live`. Automatické přenesení
obnovených kopií a restart služby nejsou doložené jako dokončené.

## Další dokumenty a zdroje

- [Technická a provozní dokumentace](../DOKUMENTACE.md)
- [Závěrečná zpráva](REPORT.md)
- [Instalace coturnu](TURN_ORACLE.md)
- [RFC 7118: SIP přes WebSocket](https://www.rfc-editor.org/rfc/rfc7118.html)
- [WebRTC: TURN server](https://webrtc.org/getting-started/turn-server)
