# Technická a provozní dokumentace

**Zadání:** Configuration of the Websockets in Kamailio

**Autoři:** Martin Kalus (KAL0326), Tomáš Kirnig (KIR0041)

**Předmět:** MKZO, VŠB-TUO

**Poslední redakce:** 4. 12. 2026. Poslední doložený funkční test: 13. 11. 2026.

## 1. Rozsah řešení

Řešení přijímá SIP zprávy z webových klientů přes zabezpečený WebSocket (WSS).
Ověření tvoří registrace Alice a Boba, sestavení hovoru a přenos hlasu.
Kamailio funguje jako SIP proxy a registrar; není plnou PBX s konferencemi,
hlasovou schránkou nebo napojením do veřejné telefonní sítě.

JsSIP vytváří SIP zprávy a SDP nabídku/odpověď. WebRTC zajišťuje mikrofon a média.
WSS signalizace přes Kamailio a DTLS-SRTP audio jsou oddělené cesty.
Zvuk může téct přímo mezi prohlížeči nebo přes samostatný coturn. Diagramy
a průběh hovoru jsou v [architektuře](docs/ARCHITECTURE.md).

## 2. Nasazení

| Položka | Nastavení ověřeného nasazení |
|---|---|
| VM | Oracle Cloud Always Free, Zurich, Ubuntu 24.04 |
| Typ VM | VM.Standard.E2.1.Micro, AMD, 1 GB RAM |
| Frontend | [mkzo-projekt.vercel.app](https://mkzo-projekt.vercel.app/) |
| SIP doména | `mkzo-kamailio.duckdns.org` |
| WSS | `wss://mkzo-kamailio.duckdns.org:4443` |
| TURN | `turn:mkzo-kamailio.duckdns.org:3478?transport=udp` |
| Backend | Kamailio a MariaDB 10.11 v Docker Compose |
| Média relay | coturn jako systémová služba mimo Compose |
| TLS | Let's Encrypt; WSS TLS končí přímo v Kamailiu |

Adresy identifikují nasazení, nepředstavují záruku nepřetržité dostupnosti.
Verze Kamailia není v Dockerfile fixovaná: instaluje se spolu s moduly z Debian
Bookworm. Verzi instance ověří `sudo docker compose exec kamailio kamailio -v`.

## 3. Soubory a závislosti

| Soubor | Význam |
|---|---|
| `docker-compose.yml` | Privátní síť DB, svazek dat, healthcheck a WSS port |
| `kamailio/Dockerfile` | Shodné balíčky serveru, modulů a SQL schématu |
| `kamailio/kamailio.cfg` | Listenery, moduly, autentizace, registrace a směrování |
| `kamailio/tls.cfg` | Cesty k certifikátu a klíči |
| `kamailio/kamctlrc` | Připojení administračního nástroje k MariaDB |
| `kamailio/scripts/add-user.sh` | Přidání SIP účtu pomocí kamctl |
| `kamailio/scripts/init-db.sh` | Samostatné spuštění a kontrola DB |
| `frontend/src/App.jsx` | Registrace, hovory, připojení audia a TURN formulář |
| [docs/TURN_ORACLE.md](docs/TURN_ORACLE.md) | Instalace coturnu a firewall |
| [docs/REPORT.md](docs/REPORT.md) | Závěrečná zpráva |

Vícefázový Dockerfile vytváří SQL inicializační obraz MariaDB ze stejného balíčku,
jaký používá Kamailio. Při prvním startu s prázdným svazkem se vytvoří version,
subscriber, location a další tabulky z příslušných skriptů. Healthcheck ověřuje
dostupnost tabulek přes TCP a Kamailio čeká na zdravou DB. Inicializace se znovu
nespustí nad již existujícím svazkem.

## 4. Konfigurace Kamailia

`#!defenvs DBURL=DB_URL` a `#!defenvs SIP_DOMAIN` přebírají údaje z Compose.
WSS listener naslouchá na 4443 a inzeruje veřejnou SIP doménu. Direktiva alias
umožní rozpoznat doménu jako vlastní při kontrole požadavků.

Moduly tls, xhttp a websocket zajišťují TLS, HTTP požadavek a WebSocket upgrade.
V `event_route[xhttp:request]` se ověřuje port a hlavičky požadavku,
poté `ws_handle_handshake()` zpracuje upgrade. Běžný HTTP GET vrací 404.

Auth, auth_db a db_mysql ověřují SIP Digest proti tabulce subscriber.
`calculate_ha1=0` používá předpočítané HA1. `use_domain=1` zahrnuje do výběru
účtu i doménu, takže alice@localhost a alice@mkzo-kamailio.duckdns.org
jsou dva různé účty. Kamctl má sjednocené přístupové údaje DBRWUSER/DBRWPW
i DBROUSER/DBROPW pro zápis a kontrolní dotazy.

Registrar a usrloc ukládají a vyhledávají kontakty. Nathelper zachovává informaci
o skutečném zdroji WebSocket požadavku a zpracovává aliasy kontaktů. Modul tm
řídí transakce a rr směrování dalších zpráv dialogu. Pouhé nadefinování WITH_*
nepřidává funkce: rozhodující jsou načtené moduly, parametry a routy.

TLS konfigurace nevyžaduje klientský certifikát. Klienta ověřuje SIP Digest.
Prohlížeč nezávisle ověřuje serverový certifikát. HTTPS frontend poskytuje
bezpečný kontext potřebný pro mikrofon; localhost je vývojová výjimka.
Neplatí, že by prohlížeče obecně zakazovaly všechny nešifrované WebSockety.

## 5. Spuštění a používání

Pro čistý lokální start postupujte podle [README](README.md). Je nutné vytvořit
vlastní hesla v .env a certifikát před startem. Na existující Oracle VM
nepřepisujte .env ani datový svazek. Stav a logy v adresáři backendu ověří:

```bash
sudo docker compose ps
sudo docker compose logs --tail=80 kamailio
sudo docker compose exec -T kamailio kamcmd ul.dump
sudo systemctl is-active coturn
```

Přidání nového veřejného SIP účtu bez vložení hesla přímo do příkazové historie:

```bash
read -rsp 'Heslo nového SIP účtu: ' sip_pass; echo
sudo bash kamailio/scripts/add-user.sh alice@mkzo-kamailio.duckdns.org "$sip_pass"
unset sip_pass
```

Existující účet nemažte jen proto, abyste změnili heslo. Databázové heslo v .env,
SIP hesla a TURN heslo slouží odlišným účelům. HA1 chraňte jako přihlašovací údaj.

Ve frontendu vyplňte veřejný WSS endpoint, SIP doménu, jméno alice nebo bob
a SIP heslo. Pro TURN vyplňte v rozbalovací sekci adresu, TURN uživatele a jeho
heslo **na obou zařízeních před hovorem**. Údaje z formuláře nejsou ukládány do
localStorage; po obnově stránky je zadejte znovu. Do veřejných VITE_* proměnných
nepatří SIP ani TURN hesla.

Po registraci je stav Online. Volající zadá druhého uživatele a stiskne Call.
Volaný klikne na Přijmout nebo Odmítnout. Hangup ukončí probíhající hovor.
Pro veřejný test nepoužívejte SIP doménu localhost ani SSH tunel.

## 6. Firewall a certifikát

Přehled portů je v [architektuře](docs/ARCHITECTURE.md#síť-a-tls).
Compose publikuje pouze WSS 4443; MariaDB, SIP 5060 a WS 8080 nemají hostitelské
mapování. Porty coturnu jsou 3478/udp, 3478/tcp a relay rozsah 49160-49200/udp.
Příchozí provoz povolte v Oracle i na hostiteli pro příslušnou službu.

Na VM se nastavilo `SIP_DOMAIN=mkzo-kamailio.duckdns.org`,
`WSS_BIND_IP=0.0.0.0` a `SSL_CERTS_DIR=/etc/mkzo/tls`. Certbot obsluhuje
HTTP-01 přes port 80. Do /etc/mkzo/tls byly zkopírovány skutečné PEM soubory,
nikoli odkazy do neviditelného adresáře archive.

Certbot má naplánovanou obnovu originálů. Automatické kopírování do mountu
Kamailia a restart služby je otevřený provozní úkol. Obnova originálů sama
neprokazuje, že WSS už používá nový certifikát. Ruční nasazení po obnově:

```bash
domain=mkzo-kamailio.duckdns.org
sudo install -d -m 700 /etc/mkzo/tls
sudo install -m 644 "/etc/letsencrypt/live/$domain/fullchain.pem" /etc/mkzo/tls/fullchain.pem
sudo install -m 600 "/etc/letsencrypt/live/$domain/privkey.pem" /etc/mkzo/tls/privkey.pem
sudo docker compose restart kamailio
```

Z klientského počítače ověřte https://mkzo-kamailio.duckdns.org:4443/.
404 bez chyby certifikátu je očekávaná; sama neověřuje SIP registraci.

## 7. Ověření a diagnostika

Dne 13. 11. 2026 fungoval čistý start DB, vytvoření účtů, veřejná WSS registrace,
příjem a ukončení hovoru. Při testu frontendu na Vercelu přímá ICE cesta selhala;
po nastavení coturnu účastníci potvrdili slyšitelný hlas v obou směrech.

| Příznak | Kontrola |
|---|---|
| WebSocket se nepřipojí | DNS, důvěryhodnost TLS, port 4443, mapování Compose |
| Authentication Error | Účet a doména, heslo, auth_db use_domain |
| Already exists s SQL Access denied | DBROUSER/DBROPW v kamctlrc; nejde o průkaz existence účtu |
| Unavailable | Aktivní registrace volaného v kamcmd ul.dump |
| SIP hovor spojen, ICE failed | TURN údaje obou klientů, port 3478 a relay rozsah |
| Audio stopa přidělena, ale ticho | inbound-rtp.bytesReceived, energie, mikrofon a výstup zvuku |
| Audio autoplay error | Povolení přehrávání prohlížečem a interakce uživatele |

V Chromu otevřete chrome://webrtc-internals před hovorem. Rostoucí bytesReceived
dokládá příjem RTP dat, nikoli jejich slyšitelný obsah. Úroveň a energie zvuku
pomohou odlišit tichý vstup od potíží s přehráváním. Relay v **použitém** ICE páru
prokazuje relay cestu; samotná existence relay kandidáta tuto cestu nedokazuje.

## 8. Omezení a předání

Řešení je demonstrátor zadání, nikoli služba s garantovanou dostupností.
Není doložen dlouhodobý zátěžový test, přesná latence ani procento úspěšných
hovorů. Není doložen konkrétní typ NAT, pouze selhání přímého ICE spojení.
Systém nezaručuje průchod libovolnou firemní sítí.

TURN používá testovací účet s dlouhodobým heslem, kvótami a omezeným relay
rozsahem. Pro trvalou službu je vhodné krátkodobé přidělování TURN přístupů.
Před obhajobou zopakujte registraci, hovor oběma směry a zavěšení, ověřte
certifikát a uložte aktuální doklady bez hesel, tokenů a soukromých klíčů.
