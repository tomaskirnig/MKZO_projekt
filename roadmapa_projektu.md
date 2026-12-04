# Projekt: WebSockets v Kamailio (WebRTC SIP Proxy)
**Cíl:** Zprovoznit server pro směrování hovorů mezi webovými klienty pomocí WebRTC a SIP přes WebSockets.

---

## 📊 Přehled stavu projektu

| Fáze | Popis | Stav vývoje v kódu | Stav nasazení / testů |
| :--- | :--- | :---: | :---: |
| **Fáze 1** | Infrastruktura a certifikáty (Cloud / Lokál) | 🟡 Zbývá automaticky nasazovat obnovený certifikát do Kamailia | 🟢 Oracle VM, DNS a veřejné TLS ověřeny |
| **Fáze 2** | Backend (Kamailio, MariaDB, WSS v Dockeru) | 🟢 Ověřený start s čistou databází a založení SIP účtů | 🟢 Alice a Bob se registrují přes veřejné WSS |
| **Fáze 3** | Frontend (WebRTC webový klient JsSIP + React) | 🟢 Konfigurace TURN pro volání i příjem | 🟢 Nasazeno na Vercelu |
| **Fáze 4** | Integrace a E2E testing hovorů | 🟢 Po nasazení TURN ověřen obousměrný zvuk | 🟢 Úspěšný hovor mezi dvěma klienty přes internet (13. 11. 2026) |
| **Fáze 5** | Dokumentace, prezentace a obhajoba | 🟢 Dokumentace a report včetně PDF dokončeny 4. 12. 2026 | 🟡 Před obhajobou zopakovat demo; prezentace zatím beze změn |

---

## Fáze 1: Infrastruktura a Certifikáty (Odhad: 1-2 dny)

Cílem je zajistit běhové prostředí pro backend a platný SSL certifikát, bez kterého prohlížeče odmítají WebSockets i přístup k mikrofonu.

### Lokální testování (Připraveno):
* [x] **Generátor lokálních certifikátů:** Připraven skript [`certs/generate-self-signed.sh`](certs/generate-self-signed.sh) pro běh na `localhost`.

### Produkce na Cloud Serveru:
* [x] **1. Server (Oracle Cloud Always Free):**
  * Založ Always Free instanci (Ubuntu). AMD Micro instance je obvykle ihned dostupná, u ARM Ampere bývá občas plná kapacita regionu.
  * V Oracle Cloud Security Lists povol příchozí porty:
    * `22/tcp` (SSH)
    * `80/tcp` (Let's Encrypt certbot HTTP-01 challenge)
    * `4443/tcp` (Kamailio WSS)
    * `5060/udp` a `5060/tcp` (volitelně pro klasický SIP)
  * > **Důležité (Firewall v Ubuntu):** Oracle Cloud instance mívají v Ubuntu předkonfigurované interní `iptables`. Po otevření portů v cloudové konzoli je nutné povolit porty i v OS:
    > ```bash
    > sudo iptables -I INPUT -p tcp --dport 4443 -j ACCEPT
    > sudo iptables -I INPUT -p tcp --dport 80 -j ACCEPT
    > sudo netfilter-persistent save
    > ```
* [x] **2. Doména:**
  * Zaregistruj free subdoménu (např. na [DuckDNS.org](https://www.duckdns.org)) a nasměruj ji na veřejnou IP adresu Oracle serveru.
* [x] **3. SSL/TLS Certifikát (Let's Encrypt):**
  * Nainstaluj certbot a vygeneruj platný certifikát:
    ```bash
    sudo apt update && sudo apt install -y certbot
    sudo certbot certonly --standalone -d tvoje-domena.duckdns.org
    ```
  * Certifikáty se uloží do `/etc/letsencrypt/live/tvoje-domena.duckdns.org/`.
* [x] **4. Docker & Docker Compose na serveru:**
  * Nainstaluj Docker engine a plugin Docker Compose na server podle oficiálního návodu.

---

## Fáze 2: Konfigurace Backend (Kamailio v Dockeru) (Odhad: 2-4 dny)

Backend byl ověřen na Oracle VM. Pro aktuální příkazy použijte [README](README.md#-rychlý-start-pro-vývoj).

* [x] **1. Konfigurace Kamailio pro WebSockets & TLS:**
  * Připraven [`kamailio/kamailio.cfg`](kamailio/kamailio.cfg) s aktivními direktivami:
    ```text
    #!define WITH_MYSQL
    #!define WITH_AUTH
    #!define WITH_USRLOCDB
    #!define WITH_TLS
    #!define WITH_WEBSOCKETS
    ```
  * Nastaven `event_route[xhttp:request]` s voláním `ws_handle_handshake()`, který přepíná HTTP WebSocket upgrade na SIP transport.
  * Připraven [`kamailio/tls.cfg`](kamailio/tls.cfg) s konfigurací WSS na portu 4443.
  * Vytvořen [`kamailio/Dockerfile`](kamailio/Dockerfile) s instalací potřebných modulů (`kamailio-websocket-modules`, `kamailio-tls-modules`, `kamailio-mysql-modules`).
* [x] **2. Docker Compose stack:**
  * Připraven [`docker-compose.yml`](docker-compose.yml) propojující službu `mariadb` (v10.11 s volume) a `kamailio`.
  * Konfigurace mapování certifikátů přes proměnnou `SSL_CERTS_DIR` v [`.env.example`](.env.example):
    * Pro lokál: `./certs`
    * Pro produkci na serveru: adresář s kopiemi skutečných souborů `fullchain.pem` a `privkey.pem`, aktualizovaný při obnově certifikátu.
* [x] **3. Správa databáze a uživatelů:**
  * MariaDB inicializuje schéma z balíčku Kamailia při prvním startu s prázdným svazkem. [`kamailio/scripts/init-db.sh`](kamailio/scripts/init-db.sh) spustí a ověří samostatnou databázi.
  * Vytvořen pomocný skript [`kamailio/scripts/add-user.sh`](kamailio/scripts/add-user.sh) pro přidávání SIP účtů (např. Alice a Boba) pomocí `kamctl add`.

### Co zbývá provést (Nasazení):
* [x] Nahrát backend na server, připravit `.env` a nastavit doménu a cestu k certifikátům.
* [x] Připravit certifikát, spustit `docker compose up -d --build --wait` a ověřit oba kontejnery.
* [x] Vytvořit uživatele přes `./kamailio/scripts/add-user.sh` a ověřit WSS registraci.
* [ ] Přidat a otestovat deploy hook pro obnovený certifikát (pro dlouhodobý provoz; neblokuje krátké demo).

---

## Fáze 3: Vývoj Frontendu (Webový klient) (Odhad: 2-3 dny)

Klientská aplikace je již plně vyvinutá v repozitáři ve složce [`frontend/`](frontend/).

* [x] **1. Výběr a integrace knihovny:**
  * Použita knihovna **JsSIP** (verze 3.13+) v moderní React aplikaci běžící na Vite.
* [x] **2. Uživatelské rozhraní a WebRTC logika:**
  * Hotová komponenta [`frontend/src/App.jsx`](frontend/src/App.jsx) s:
    * Konfigurací domény a WSS serveru (`wss://<domena>:4443`).
    * SIP registrací (`JsSIP.UA`) a sledováním stavů spojení (WebSocket connecting, connected, registered, call states).
    * Ovládáním hovorů (Call / Hangup / Answer / Reject).
    * Zvukovým HTML5 prvkem `<audio id="remoteAudio" autoplay></audio>`.
    * Nastavením STUN a volitelného TURN v `pcConfig` při odeslání a přijetí hovoru.
    * Real-time oknem s diagnostickými logy pro snadný debugging.
* [x] **3. Build & konfigurace prostředí:**
  * Podpora proměnných prostředí `VITE_SIP_DOMAIN` a `VITE_SIP_WS_SERVER`.

### Stav nasazení (Vercel):
* [x] Nahrát změny na GitHub.
* [x] Propojit repozitář s [Vercel.com](https://vercel.com) (Root Directory: `frontend`).
* [x] Nastavit produkční prostředí a proměnné na Vercelu.
* [x] Nasadit frontend s podporou TURN.
* [x] Připojit klienta k `wss://mkzo-kamailio.duckdns.org:4443`.
* [x] Ověřit [funkční HTTPS frontend](https://mkzo-projekt.vercel.app/).

---

## Fáze 4: Integrace a Testing (Odhad: 1-2 dny)

* [x] **1. Lokální test hovoru:** Ověřeno ve dvou kartách lokálního frontendu s backendem na Oracle VM přes SSH tunel.
* [x] **2. Produkční E2E test přes internet (Vercel + Kamailio):**
  * Připojení přes veřejné WSS ověřeno na produkčním serveru.
  * SIP registrace Alice a Boba s doménou `mkzo-kamailio.duckdns.org` funguje.
  * Při prvním testu se SIP hovor spojil, ale přímé ICE spojení pro zvuk selhalo.
  * Po nastavení [TURN na Oracle VM](docs/TURN_ORACLE.md) byl hlas slyšet na obou stranách.
  * **Obousměrný přenos hovoru mezi dvěma klienty přes internet ověřen 13. 11. 2026.**
* [ ] **3. Finální kontrola a podklady pro evaluaci:**
  * Pořídit finální screenshoty aktivního hovoru a logů pro dokumentaci a prezentaci.
  * Provést kontrolu stability delšího hovoru.

---

## Fáze 5: Dokumentace, prezentace a obhajoba (Odhad: 1-2 dny)

Podklady a struktura pro odevzdání jsou předpřipraveny v repozitáři:
* [x] **Podrobný popis fungování:** Vytvořena [DOKUMENTACE.md](DOKUMENTACE.md) s vysvětlením principů SIP, WSS a toku zpráv.
* [x] **Diagram architektury:** Vytvořen [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) včetně sekvenčních diagramů.
* [x] **Závěrečná zpráva:** Dokončena [docs/REPORT.md](docs/REPORT.md) se zachovanou strukturou:
  * **a. Title:** WebRTC and WebSockets in Kamailio PBX
  * **b. Description:** Rozdíl mezi klasickým SIPem (UDP) a WebRTC (WSS + DTLS-SRTP).
  * **c. Task solution:** Architektura (Docker + Kamailio + Vercel frontend), kód JsSIP, konfigurace `kamailio.cfg`.
  * **d. Conclusion:** Výsledky, výhody webového klienta oproti tlustému klientu.
  * **e. References:** Odkazy na dokumentaci JsSIP, Kamailio a standardy (RFC 7118, RFC 3261).

### Co zbývá provést:
* [x] **Závěrečná zpráva (Report):**
  * Popsat konfiguraci WSS, skutečné nasazení a průběh řešení ICE/STUN/TURN.
  * Přiložit screenshot rozhraní a skutečný výřez signalizačního logu; označit jejich důkazní limity.
  * Exportovat [PDF](output/pdf/MKZO_report.pdf) a zkontrolovat vykreslení.
* [ ] **Aktuální doklady před obhajobou:** Zopakovat hovor a případně přiložit nové screenshoty aktivního hovoru a použitého ICE páru. Poslední potvrzené funkční testy jsou z 13. 11. 2026.
* [ ] **Prezentace pro obhajobu projektu:**
  * Vytvořit strukturu prezentace (cca 5–8 slidů):
    1. **Titulní slide & cíl:** WebRTC a SIP přes WebSockets v Kamailio.
    2. **Architektura:** Oracle Cloud VM, Docker (Kamailio, MariaDB), Vercel frontend.
    3. **Problém & řešení médií:** Překonání NAT/firewallu, doplnění záložní cesty, obousměrný audio tok.
    4. **Demonstrace výsledků:** Screenshoty aplikace, WSS signalizace a probíhající hovor.
    5. **Zhodnocení:** Zkušenosti, výhody/nevýhody webového WebRTC klienta oproti SIP hardwaru/softphonu.
  * Připravit podklady pro live demo / záložní video ukázku hovoru pro samotnou obhajobu.
