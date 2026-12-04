# Configuration of the Websockets in Kamailio

**Závěrečná zpráva projektu MKZO**

**Autoři:** Martin Kalus (KAL0326), Tomáš Kirnig (KIR0041)

**Škola:** VŠB - Technická univerzita Ostrava

**Datum zpracování zprávy:** 4. 12. 2026

**Datum doložených funkčních testů:** 13. 11. 2026

## a. Title

**WebRTC a SIP přes zabezpečené WebSockets v Kamailiu**

## b. Description

Cílem zadání „Configuration of the Websockets in Kamailio“ bylo nakonfigurovat
Kamailio pro komunikaci webových SIP klientů přes WebSocket. Výsledkem je
veřejně nasazený WSS endpoint, databáze SIP účtů a webový klient, kterým lze
ověřit registraci, sestavení hovoru a přenos hlasu.

Běžná webová aplikace nemá k dispozici obecné TCP a UDP sockety pro SIP klienta.
Používá proto WebSocket subprotokol SIP podle [RFC 7118](https://www.rfc-editor.org/rfc/rfc7118.html).
JsSIP vytváří SIP zprávy; Kamailio je přijímá přes WSS a směruje k registrovanému
účastníkovi. WebRTC zajišťuje mikrofon a šifrovaná média.

| Oblast | Klasický SIP klient | Webový klient v projektu |
|---|---|---|
| Prostředí | Samostatná aplikace nebo IP telefon | Prohlížeč, React a JsSIP |
| Signalizace | Například SIP přes UDP, TCP či TLS | SIP přes WebSocket chráněný TLS |
| Média | Například RTP nebo SRTP dle nastavení | WebRTC, DTLS-SRTP |
| Průchod NAT | Závisí na klientovi a síti | ICE se STUN a volitelným TURN |

SIP a přenos médií jsou oddělené. Zprávy o přijetí hovoru mohou projít i tehdy,
když ještě neexistuje funkční cesta pro zvuk. Tato situace nastala při testování
a vedla k doplnění TURN serveru.

Rozsah projektu nezahrnuje napojení do veřejné telefonní sítě, konferenční
mixér, nahrávání ani hlasovou schránku. Kamailio zde působí jako SIP proxy
a registrar, nikoli jako kompletní pobočková ústředna.

<!-- pagebreak -->

## c. Task solution

### 1. Architektura a nasazení

Backend běží na Oracle Cloud VM v regionu Zurich s Ubuntu 24.04. Docker Compose
spouští Kamailio a MariaDB 10.11 v privátní síti. coturn je samostatná systémová
služba stejné VM. Frontend React/Vite s JsSIP je nasazen na Vercelu.

<!-- architecture -->

Schéma zobrazuje záložní mediální cestu přes coturn. Pokud ICE vybere přímou
cestu, teče audio mezi prohlížeči bez tohoto relay.

| Služba | Konkrétní nastavení |
|---|---|
| Frontend | https://mkzo-projekt.vercel.app/ |
| SIP doména | mkzo-kamailio.duckdns.org |
| WSS | wss://mkzo-kamailio.duckdns.org:4443 |
| TURN | turn:mkzo-kamailio.duckdns.org:3478?transport=udp |
| Veřejná IP při nasazení | 144.24.252.200 |
| TLS | Let's Encrypt; TLS končí přímo v Kamailiu |

Kamailio používá konzistentní balíčky serveru, modulů a SQL schématu z Debian
Bookworm. Dockerfile nepřipíná přesnou verzi Kamailia, proto zpráva netvrdí
neověřené číslo verze běžící instance.

Veřejný port Compose je pouze 4443/tcp. Listenery 5060 a 8080 zůstávají uvnitř
kontejneru a MariaDB nemá hostitelský port. Pro ACME HTTP-01 je povolen 80/tcp.
Coturn používá 3478/udp a 3478/tcp pro klienty a rozsah 49160-49200/udp pro relay
alokace. Pravidla jsou potřeba v Oracle i na hostiteli.

Certbot vystavil serverový certifikát. Kopie fullchain.pem a privkey.pem
v /etc/mkzo/tls jsou read-only mountem dostupné Kamailiu. Podrobná schémata
jsou v [architektuře projektu](ARCHITECTURE.md).

<!-- pagebreak -->

### 2. Konfigurace WebSockets a SIP

Konfigurace přebírá DB_URL a SIP_DOMAIN z prostředí. Pro WSS je vytvořen TLS
listener a veřejná doména je uvedena jako alias serveru. Zkrácený výřez
odpovídá konfiguraci v repozitáři:

```text
#!defenvs DBURL=DB_URL
#!defenvs SIP_DOMAIN

listen=tls:0.0.0.0:WSS_PORT advertise SIP_DOMAIN:WSS_PORT
alias=SIP_DOMAIN

modparam("tls", "config", "/etc/kamailio/tls.cfg")
modparam("auth_db", "db_url", DBURL)
modparam("auth_db", "use_domain", 1)
modparam("auth_db", "calculate_ha1", 0)
modparam("auth_db", "password_column", "ha1")
```

WSS_PORT je v souboru definován jako 4443. Moduly tls, xhttp a websocket obsluhují
TLS a HTTP Upgrade. Blok event_route[xhttp:request] kontroluje port a hlavičky
Upgrade/Connection a u platného požadavku zavolá ws_handle_handshake().
Obyčejný HTTPS GET vrací 404; nejde o chybu webového hostingu, protože endpoint
je určen pro WebSocket komunikaci.

Registrace používá SIP Digest. První REGISTER vyvolá 401 s výzvou, klient poté
pošle Digest odpověď. auth_db ověřuje předpočítané HA1 z tabulky subscriber.
Heslo není v SIP zprávě posíláno jako čitelný text. Parametr use_domain=1 je
zásadní při souběhu účtů alice@localhost a alice@mkzo-kamailio.duckdns.org.

Po úspěšném ověření registrar uloží kontakt; usrloc jej najde při směrování.
Nathelper uchovává informaci o skutečném zdroji WebSocket spojení. INVITE nese
SDP nabídku, po přijetí následuje SDP odpověď v 200 OK a potvrzení ACK.
BYE a 200 OK ukončují navázaný dialog.

### 3. Webový klient a média

Klient vytváří JsSIP.WebSocketInterface a JsSIP.UA se SIP URI a heslem z formuláře.
Reaguje na registered, registrationFailed a newRTCSession. Příchozí hovor se
přijímá tlačítkem, nikoli blokujícím dialogem prohlížeče. Vzdálená audio stopa
je připojena do HTML prvku audio; obsloužena je již existující odchozí
RTCPeerConnection i později vytvořené spojení při příjmu.

Pro volání i přijetí se používá stejná ICE konfigurace. Obsahuje Google STUN
a po vyplnění údajů také TURN. SIP hesla a TURN heslo nejsou v proměnných
veřejného buildu; zadávají se za běhu v prohlížeči.

<!-- pagebreak -->

### 4. Testování a vyřešené problémy

Funkční ověření proběhlo 13. 11. 2026. Výsledky vycházejí z průběžně zaznamenaných
logů, screenshotů diagnostiky a potvrzení účastníků testu. Při zpracování zprávy
4. 12. 2026 nebyl proveden nový vzdálený test.

| Ověření | Výsledek a podklad |
|---|---|
| Čistý start backendu | MariaDB healthy; Kamailio běží |
| Vytvoření SIP účtů | Výpis subscriber obsahoval Alice i Boba |
| DNS a TLS veřejného WSS | Doména odpovídala VM; HTTPS vrátilo 404 bez chyby certifikátu |
| Registrace přes veřejné WSS | Oba klienti zobrazili Online |
| Sestavení hovoru | Logy potvrdily vyzvánění a spojení |
| Přímá ICE cesta bez TURN | V neúspěšném testu connection state skončil failed |
| Hovor po nastavení coturnu | Účastníci potvrdili hlas oběma směry |

Výřez skutečného klientského logu při přechodu na veřejnou SIP doménu:

```text
[12:50:49] WebSocket spojení navázáno.
[12:50:50] SIP účet úspěšně zaregistrován jako
           sip:alice@mkzo-kamailio.duckdns.org
[12:51:14] Volám na sip:bob@mkzo-kamailio.duckdns.org...
[12:51:16] Vzdálená strana vyzvání...
[12:51:25] Přiřazuji vzdálený audio stream...
[12:51:25] Hovor úspěšně spojen!
```

Tento výřez prokazuje signalizační průběh, nikoli slyšitelný zvuk. V tomto
konkrétním pokusu se účastníci ještě neslyšeli. Diagnostika dalšího pokusu
ukázala ICE checking/disconnected a celkový stav failed, přestože SIP dialog
již byl sestaven.

Doplněn byl autentizovaný coturn na Oracle VM a TURN konfigurace u obou klientů.
Po jeho nastavení účastníci oznámili „funguje a slyšíme se“. To dokládá výsledek
funkčního testu; archivovaný výpis použitého ICE páru relay není součástí
repozitáře. Z pouhého selhání ICE nelze určit konkrétní typ NAT.

Další opravy zahrnovaly sjednocení DB přístupů kamctl, zohlednění SIP domény
při autentizaci, nahrazení dialogu příjmu tlačítky a včasné připojení obsluhy
vzdáleného audia. Tyto problémy byly oddělené od samotného WSS transportu.

<!-- pagebreak -->

### 5. Rozhraní a postup demonstrace

![Rozhraní webového SIP klienta](../presentation/assets/vercel_desktop.png)

Obrázek 1: Skutečný screenshot webového klienta převzatý z projektových podkladů.
Zachycuje odpojený stav a formulář; nepředstavuje doklad aktivního hovoru.

Pro demonstraci se dva klienti přihlásí jako Alice a Bob k veřejné doméně.
Před hovorem vyplní TURN údaje, povolí mikrofon a zkontrolují stav Online.
Alice zavolá na bob, Bob klikne na Přijmout. Úspěch se hodnotí slyšitelným
hlasem v obou směrech a ukončením hovoru na obou stranách.

<!-- pagebreak -->

## d. Conclusion

Konfigurace WebSockets v Kamailiu byla ověřena veřejným WSS připojením,
SIP registrací a signalizací hovoru dvou webových klientů. Doplňková integrace
WebRTC a coturnu umožnila úspěšný přenos hlasu i po selhání přímé ICE cesty.
Tím řešení naplňuje uvedené zadání a poskytuje jeho funkční demonstraci.

Hlavním přínosem je použití prohlížeče bez instalace softphonu. Rozdělení
signalizace a médií zároveň umožnilo samostatně diagnostikovat přihlášení,
směrování a zvuk. TURN není náhradou Kamailia: poskytuje cestu pro média,
zatímco Kamailio dál zajišťuje SIP signalizaci.

Výsledky nejsou zárukou dostupnosti v libovolné síti. Nebyla měřena latence,
ztrátovost ani dlouhodobá stabilita pod zátěží. Testovací coturn má dlouhodobý
účet a omezený relay rozsah; pro trvalou službu by bylo vhodné přidělovat
krátkodobé přístupy a doplnit monitoring.

Certbot obnovuje originály certifikátů, ale automatické nasazení obnovené
kopie do Kamailia zůstává provozním úkolem. Před obhajobou je třeba ověřit
aktuální certifikát a zopakovat funkční test. Tyto limity nemění výsledek
ověření WSS, oddělují však demonstrátor od dlouhodobé produkční služby.

## e. References

1. [RFC 7118: The WebSocket Protocol as a Transport for SIP](https://www.rfc-editor.org/rfc/rfc7118.html).
2. [Kamailio: WebSocket module](https://www.kamailio.org/docs/modules/5.6.x/modules/websocket.html).
3. [Kamailio: auth_db module](https://www.kamailio.org/docs/modules/5.6.x/modules/auth_db.html).
4. [JsSIP: dokumentace](https://jssip.net/documentation/3.13.x/).
5. [WebRTC: TURN server](https://webrtc.org/getting-started/turn-server).
6. [coturn: vzor konfigurace](https://github.com/coturn/coturn/blob/master/examples/etc/turnserver.conf).
7. [RFC 8827: WebRTC Security Architecture](https://www.rfc-editor.org/rfc/rfc8827.html).

Implementace a reprodukční příkazy: [repozitář projektu](https://github.com/tomaskirnig/MKZO_projekt),
[provozní dokumentace](../DOKUMENTACE.md) a [návod TURN](TURN_ORACLE.md).
Technické parametry této zprávy vycházejí primárně ze zdrojových souborů
projektu a doloženého průběhu nasazení; citované dokumenty vysvětlují použité protokoly.
