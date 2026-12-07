# Poznámky k obhajobě: Slidy 2–4

**Rozsah:** Slidy 2–4 z 8 (bez úvodního slidu)  
**Celkový čas:** cca 3,5–4 minuty  
**Zdroj:** `presentation/slides.md`, `kamailio/kamailio.cfg`

---

## Slide 2 — Motivace a cíle (~45–60 s)

### Co řešíme + princip
- Prohlížeč = sandbox → blokuje surové UDP/TCP sockety (klasický SIP port `5060`).
- Princip: **rozdělení signalizace a médií**. SIP zabalený do WebSocketu nad TLS (**WSS**, RFC 7118) domluví hovor; zvuk teče bokem přes **WebRTC** (Opus, povinné šifrování DTLS-SRTP).

### Co říct
> „Klasický SIP běží nad UDP/TCP na portu 5060, k čemuž webový prohlížeč z bezpečnostních důvodů nemá přístup. Řešením je standard RFC 7118 — přenos SIP signalizace přes šifrované WebSockets. Kamailio tak funguje jako SIP Proxy pro prohlížeč a samotný hlas teče přímo přes WebRTC s kodekem Opus a povinným šifrováním DTLS-SRTP. Cíl: rozjet Kamailio v cloudu, napsat webového klienta v Reactu a dotáhnout obousměrný hovor přes NAT.“

### Co vypíchnout
1. **Nulová instalace** — otevřeš URL, žádný softphone.
2. **RFC 7118** — standardní SIP v novém transportu, žádný vlastní hack.
3. **Povinné šifrování** — WSS + DTLS-SRTP už z návrhu.

---

## Slide 3 — Architektura systému (~75–90 s)

### Co řešíme + princip
- Rozdělení na cloud backend + web frontend + zjištění cesty pro audio.
- Princip: **Kamailio = čistá SIP Proxy + registrar**, ne media server (nesahá do audia → nízká zátěž). **MariaDB** drží účty (`subscriber`) a živé registrace (`location`). Prohlížeč vynucuje Secure Context (HTTPS + platný TLS cert), jinak zakáže mikrofon i `wss://`.

### Co říct
> „Systém má dvě části. Backend běží na Oracle Cloud VM v Docker Compose: Kamailio poslouchá na portu 4443 s certifikátem Let's Encrypt a MariaDB 10.11 ukládá účty v tabulce `subscriber` a registrace v `location`. Frontend v Reactu s knihovnou JsSIP hostujeme na Vercelu pod HTTPS — bez platného HTTPS a TLS prohlížeč zablokuje mikrofon i WSS. Klíčová je spodní zelená cesta: zvuk teče P2P mimo Kamailio. Google STUN zjišťuje veřejné adresy a náš `coturn` na portu 3478 slouží jako záloha pro přísný NAT — k tomu se vrátíme za chvíli.“

### Co vypíchnout
1. **Ukaž na zelenou čáru dole:** audio nejde přes Kamailio (škáluje líp než Asterisk/B2BUA).
2. **Proč HTTPS + Let's Encrypt:** tvrdý požadavek prohlížečů pro mikrofon a WSS.
3. **`coturn :3478` jen 1 větou:** nevysvětluj do hloubky, to patří až na Slide 5.

---

## Slide 4 — Signalizace: SIP přes WebSockets (~75–90 s)

### Co řešíme + princip
- Jak se z běžného HTTPS požadavku stane SIP hovor (`kamailio/kamailio.cfg`).
- Princip (3 fáze):
  1. **HTTP Upgrade:** klient pošle HTTP `GET` s `Upgrade: websocket`. Kamailio ho chytí v `event_route[xhttp:request]` a `ws_handle_handshake()` přepne TCP/TLS spojení na obousměrný WebSocket tunel.
  2. **Registrace:** uvnitř tunelu pošle klient `REGISTER` → Kamailio ověří uživatele přes **Digest auth** (`auth_db`, hash `ha1` v MariaDB, heslo nejde v plaintextu) a uloží kontakt (`location`).
  3. **Hovor + SDP:** `INVITE` nese **SDP** (kodek Opus + ICE kandidáti). Bob odpoví `200 OK` se svým SDP → `ACK` → prohlížeče samy spustí DTLS-SRTP audio → konec přes `BYE`.

### Co říct
> „Tady je jádro konfigurace Kamailia. Prohlížeč začne běžným HTTP GET požadavkem s hlavičkou Upgrade na WebSocket. Kamailio ho zachytí v `event_route[xhttp:request]` a funkcí `ws_handle_handshake()` přepne kanál na obousměrný SIP transport. Pak už tečou klasické SIP zprávy: klient pošle `REGISTER`, projde Digest autentizací proti MariaDB a je online. Při volání pošle Alice `INVITE` s tělem SDP — v něm jsou kodeky a ICE kandidáti pro síťovou cestu. Kamailio to přepošle Bobovi, Bob přijme `200 OK` se svým SDP, Alice potvrdí `ACK` a od té chvíle běží zvuk napřímo přes WebRTC až do `BYE`.“

### Co vypíchnout
1. **Ukázka kódu (`ws_handle_handshake()`)** — přímo plní zadání *Configuration of the WebSockets in Kamailio*.
2. **Digest auth (`auth_db`)** — nejdřív výzva `401`, ověřuje se hash (`ha1`), ne holé heslo.
3. **Co je v SDP** — SIP jen vymění „vizitky“ (kodek Opus + ICE adresy), pak z hovoru ustoupí.

---

## Rychlý tahák v odrážkách (~3,5 min)

### Slide 2 — Motivace a cíle (~45 s)
- **Problém:** Klasický SIP jede přes UDP/TCP port `5060` — prohlížeč to kvůli sandboxu blokuje.
- **Řešení:** SIP signalizace přes šifrovaný WebSocket (**WSS**, standard **RFC 7118**).
- **Zvuk:** Hlas teče napřímo přes **WebRTC** (kodek **Opus**, povinné šifrování **DTLS-SRTP**).
- **Cíle (3 věci):** Kamailio v cloudu, webový klient v Reactu bez instalace, funkční obousměrný hovor přes NAT.

### Slide 3 — Architektura systému (~75 s)
- **Backend (Oracle Cloud VM, Ubuntu):** v **Docker Compose** běží **Kamailio** (`WSS :4443`, Let's Encrypt) + **MariaDB 10.11** (účty `subscriber`, online lokace `location`).
- **Mimo Docker na stejné VM:** běží **coturn** jako `systemd` služba na portu `3478` — záloha pro přísný NAT (detail na Slidu 5).
- **Frontend (Vercel HTTPS):** **React 18 + Vite + JsSIP** — HTTPS a platný TLS cert jsou nutné, jinak prohlížeč zakáže mikrofon i `wss://`.
- **Hlavní pointa (ukaž na zelenou čáru dole):** Kamailio dělá jen signalizaci, samotný hlas teče **P2P mimo Kamailio**.

### Slide 4 — Signalizace: SIP přes WebSockets (~75 s)
- **Krok 1 — HTTP Upgrade (ukaž na kód):** Prohlížeč pošle HTTP `GET` s `Upgrade: websocket`; Kamailio ho chytí v `event_route[xhttp:request]` a funkcí `ws_handle_handshake()` přepne kanál na SIP.
- **Krok 2 — Registrace:** Uživatel pošle `REGISTER` → Digest autentizace přes `auth_db` proti MariaDB (ověřuje se hash `ha1`, ne holé heslo) → `200 OK`, uživatel je online.
- **Krok 3 — Sestavení hovoru:** Alice pošle `INVITE` se **SDP** (kodek Opus + ICE adresy) → Kamailio přepošle Bobovi → Bob přijme `200 OK` se svým SDP → Alice potvrdí `ACK`.
- **Výsledek:** Signalizace hotová, zvuk jede napřímo přes WebRTC (DTLS-SRTP), konec hovoru přes `BYE`.
