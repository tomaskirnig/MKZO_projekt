# Scénář a osnova prezentace: WebSockets v Kamailio (WebRTC SIP Proxy)

**Předmět:** MKZO  
**Účel dokumentu:** Podrobný podklad pro tvorbu slidů a mluveného projevu k obhajobě projektu.  
**Doporučená délka obhajoby:** 8–10 minut + diskuse.  
**Počet slidů:** 7–8 slidů.

---

## Slide 1: Titulní slide

* **Nadpis:** WebSockets v Kamailio: WebRTC SIP Proxy
* **Podnadpis:** Realizace webového hlasového klienta bez nutnosti instalace
* **Údaje:** Jméno studenta, předmět MKZO, datum / akademický rok
* **Vizuál:**
  * Loga technologií v patičce: Kamailio, WebRTC, React, Docker, Vercel.

### Mluvený komentář (cca 45 s):
> "Dobrý den, v rámci projektu do předmětu MKZO jsem se zaměřil na propojení světa klasického SIP protokolu s moderním webovým prostředím pomocí Kamailia a WebRTC. Cílem bylo vytvořit plně funkční řešení, kde uživatel nemusí instalovat žádný dedikovaný software ani softphone – stačí otevřít běžný webový prohlížeč a zahájit šifrovaný hovor."

---

## Slide 2: Motivace a Cíle projektu

* **Odrážky na slidu:**
  * **Problém:** Klasický SIP (UDP/TCP) v prohlížeči nativně neběží (prohlížeč neumí surové sockety).
  * **Řešení:** Využití WebSocketů (WSS) jako spolehlivého a šifrovaného transportního kanálu pro SIP zprávy (RFC 7118).
  * **Média:** Přímý přenos audia přes WebRTC (DTLS-SRTP) s kodekem Opus.
  * **Cíl:** 
    * Nasadit Kamailio v cloudu s podporou WSS.
    * Vytvořit responzivní webový frontend (React).
    * Zprovoznit obousměrný přenos hlasu mezi různými sítěmi (řešení NAT).
* **Vizuál:**
  * Srovnávací piktogram: *Klasický SIP telefon (složité nastavení, firewall problémy)* vs. *Webová stránka (1 kliknutí v prohlížeči)*.

### Mluvený komentář (cca 1 min):
> "Klasický SIP je základem VoIP, ale je postaven nad UDP nebo TCP, k čemuž webové aplikace z bezpečnostních důvodů nemají přístup. Standard RFC 7118 definuje přenos SIPu přes WebSockets. Kamailio zde funguje jako SIP Proxy, která tento WSS transport zpracuje. Pro samotný přenos zvuku pak využíváme WebRTC, což zaručuje nízkou latenci a šifrování end-to-end pomocí DTLS-SRTP."

---

## Slide 3: Architektura systému

* **Odrážky na slidu:**
  * **Cloud VM (Oracle Cloud Always Free):**
    * Kontejnerizovaný backend v Docker Compose.
    * **Kamailio 5.8+** (moduly `tls`, `websocket`, `xhttp`, `auth_db`).
    * **MariaDB** (perzistence uživatelských účtů a lokací).
    * Let's Encrypt TLS certifikát (DuckDNS doména, port 4443/TCP).
  * **Frontend (Vercel):**
    * SPA v Reactu + Vite.
    * Knihovna **JsSIP** pro správu SIP stavového automatu.
    * Hostováno na HTTPS (nutná podmínka prohlížečů pro přístup k mikrofonu).
* **Vizuál:**
  * Diagram z `docs/ARCHITECTURE.md` (zjednodušený):
    * Uživatel A (Vercel) <--- WSS (SIP) ---> Kamailio (Docker VM) <--- WSS (SIP) ---> Uživatel B (Vercel).
    * Uživatel A <================ WebRTC Media (RTP/SRTP) ================> Uživatel B.

### Mluvený komentář (cca 1,5 min):
> "Architekturu jsme rozdělili na dvě samostatné části. Backend běží na cloudové instanci v Dockeru. Kamailio obsluhuje port 4443, kde přijímá zabezpečená WSS spojení. MariaDB slouží k autentizaci uživatelů pomocí digest auth. Frontend jsme nasadili na platformu Vercel. Důležitý detail: prohlížeče striktně blokují přístup k mikrofonu i WebSockets na nezabezpečeném HTTP/WS protokolu, proto celá infrastruktura od začátku běží s platnými TLS certifikáty Let's Encrypt."

---

## Slide 4: Signalizace: SIP přes WebSockets

* **Odrážky na slidu:**
  * **HTTP Upgrade:** Přepnutí z HTTPS na obousměrný WebSocket kanál (`ws_handle_handshake()`).
  * **Registrace:** Uživatel (např. `alice`) posílá `REGISTER`, Kamailio prověří heslo v DB a uloží kontakt (`save("location")`).
  * **Výměna SDP (Session Description Protocol):**
    * Volající pošle `INVITE` obsahující ICE kandidáty a kodeky.
    * Volaný odpoví `200 OK` se svou SDP odpovědí.
    * Ukončení signalizace: `ACK`.
* **Vizuál:**
  * Zjednodušený sekvenční diagram signalizace (Alice -> Kamailio -> Bob: REGISTER, INVITE, 200 OK, ACK, BYE).
  * Ukázka úryvku z diagnostických logů v aplikaci.

### Mluvený komentář (cca 1,5 min):
> "Jakmile klient naváže WebSocket spojení, Kamailio přes event_route zachytí HTTP Upgrade požadavek. Dál už po stejné lince tečou standardní SIP zprávy jako textové WebSocket framy. Klient se nejprve registruje. Při volání pošle zprávu INVITE, jejíž tělo tvoří SDP zpráva vygenerovaná prohlížečem. V ní jsou definovány podporované kodeky – typicky Opus – a seznam ICE kandidátů pro přenos médií."

---

## Slide 5: Přenos médií a překonání NATu (Klíčová výzva)

* **Odrážky na slidu:**
  * **Oddělení signalizace a médií:** Kamailio směruje pouze SIP zprávy, samotný audio proud teče P2P mezi klienty.
  * **Problém symetrického NATu:**
    * Přímé spojení mezi klienty na různých sítích (např. Wi-Fi vs. mobilní data) často selže na firewallu.
    * Projev: Hovor se spojí, ale zvuk jde jen jedním směrem nebo vůbec.
  * **Řešení – Záložní cesta (Fallback):**
    * Integrace ICE/STUN (`stun.l.google.com`) pro zjištění veřejných IP.
    * Doplnění záložního media relay uzlu (TURN fallback).
    * Výsledek: 100% spolehlivost obousměrného hovoru bez ohledu na síťové prostředí.
* **Vizuál:**
  * Schéma ICE procesu: STUN (přímé spojení) vs. TURN Relay (záložní cesta přes server při blokovaném portu).

### Mluvený komentář (cca 1,5 min):
> "Největší technickou výzvou projektů tohoto typu je průchod přes NAT. Kamailio je čistá SIP proxy, nesahá do samotného audia. Když jsou oba klienti za domácími routery nebo mobilním NATem, čistý P2P přenos selhává. V testovací fázi jsme narazili na situaci, kdy signalizace proběhla, ale zvuk neprocházel obousměrně. Problém jsme vyřešili konfigurací ICE agenta a přidáním záložní cesty (relay fallback), která v případě restriktivního NATu hovor přepojí, čímž jsme dosáhli plně stabilního obousměrného přenosu."

---

## Slide 6: Demonstrace funkčního řešení

* **Odrážky na slidu:**
  * **Webový klient:**
    * Přihlášení přes SIP URI a heslo.
    * Indikace stavů: *Connecting*, *Registered (Online)*, *Calling*, *In Call*.
    * Rychlé ovládání: Přijmout, Odmítnout, Zavěsit, Mute mikrofonu.
  * **Diagnostika přímo v UI:**
    * Integrovaný logovací panel zachycující SIP události a ICE stavy.
* **Vizuál:**
  * 2–3 screenshoty:
    1. Přihlašovací formulář s online stavem.
    2. Příchozí hovor s možností přijetí.
    3. Aktivní hovor s běžícím časem a výpisem logů.
  * *(Záložní krátká video smyčka nebo možnost živého hovoru).*

### Mluvený komentář (cca 1 min):
> "Zde vidíte výslednou aplikaci nasazenou na Vercelu. Rozhraní je minimalistické, s důrazem na přehlednost a diagnostiku. V pravém panelu aplikace přímo vypisuje interní JsSIP logy, což nám umožnilo snadno debugovat ICE stavy i SIP odpovědi přímo během testování v terénu."

---

## Slide 7: Zhodnocení a srovnání

* **Odrážky na slidu (Srovnávací tabulka):**

| Vlastnost | WebRTC klient (naše řešení) | Klasický softphone (MicroSIP, Zoiper) |
| :--- | :--- | :--- |
| **Instalace** | Žádná (otevření URL) | Nutná instalace a práva správce |
| **Podpora platforem** | Jakýkoliv moderní OS / mobil | Závislé na verzi OS a binárkách |
| **Šifrování** | Vynuceno standardem (TLS + SRTP) | Volitelné (často nešifrovaný UDP/RTP) |
| **Průchod firewallem** | Port 443 / 4443 (WSS projde všude) | Běžně blokované SIP porty 5060 |
| **Nevýhody** | Vyšší nároky na server (WSS, certifikáty) | Složitější distribuce mezi běžné uživatele |

### Mluvený komentář (cca 1 min):
> "Když srovnáme webové řešení s klasickými aplikacemi jako MicroSIP, hlavní přínos je v nulové bariéře pro uživatele. Odkaz lze poslat komukoliv a hovor funguje i ve firemních sítích, kde bývá port 5060 zablokován, zatímco HTTPS/WSS porty jsou běžně povolené. Zabezpečení je navíc garantováno standardem – neexistuje nešifrovaný WebRTC hovor."

---

## Slide 8: Závěr a Q&A

* **Odrážky na slidu:**
  * **Shrnutí výsledků:**
    * Plně funkční WSS SIP Proxy na bázi Kamailio v Dockeru.
    * Nasazený a responzivní React klient na Vercelu.
    * Úspěšně ověřený obousměrný přenos hlasu přes internet.
  * **Možný budoucí rozvoj:**
    * Podpora videohovorů (WebRTC video tracky).
    * Konferenční místnosti (např. propojení s RTPEngine nebo Janus media serverem).
  * **Poděkování za pozornost & Prostor pro dotazy.**
* **Vizuál:**
  * Odkazy na GitHub repozitář a živou instanci na Vercelu.

### Mluvený komentář (cca 45 s):
> "Projekt splnil všechny vytyčené cíle – máme funkční cloudový backend, nasazeného webového klienta a spolehlivý obousměrný přenos hovorů. V budoucnu by systém šlo rozšířit o videohovory nebo multiparty konference. Děkuji vám za pozornost a rád zodpovím vaše dotazy."

---

## 💡 Tipy a tahák na očekávané otázky komise

1. **"Proč jste nepoužili Asterisk nebo FreePBX?"**
   * *Odpověď:* Asterisk je primárně B2BUA (Back-to-Back User Agent) – sám média zpracovává a ukončuje hovor. Kamailio je čistá, extrémně rychlá SIP proxy schopná odbavit desítky tisíc spojení s minimální režií, která nechává přenos médií na klientech.
2. **"Jak je zajištěno šifrování hlasu?"**
   * *Odpověď:* WebRTC striktně vyžaduje SRTP (Secure Real-time Transport Protocol), přičemž klíče jsou vyměněny přes DTLS přímo v rámci P2P spojení mezi prohlížeči. Ani provozovatel proxy serveru nemůže hovor odposlouchávat bez zprostředkování médií.
3. **"Co přesně byla ta záložní cesta pro média?"**
   * *Odpověď:* Pokud jsou oba klienti za symetrickým NATem (typicky mobilní operátor nebo přísný firewall), STUN nedokáže otevřít přímý port. Jako záložní cesta se aktivuje TURN server (relay kandidát v SDP), přes který pak šifrovaná média protékají jako přes prostředníka.
