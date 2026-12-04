# WebSockets v Kamailio (WebRTC SIP Proxy) - Projekt MKZO

**Cíl:** Zprovoznit server pro směrování hovorů mezi webovými klienty pomocí WebRTC a SIP přes WebSockets.

**Zadání:** Configuration of the Websockets in Kamailio.
**Autoři:** Martin Kalus (KAL0326), Tomáš Kirnig (KIR0041).

Funkční test z 13. 11. 2026 ověřil veřejné WSS, registraci i hovor se zvukem
po doplnění TURN. [Závěrečná zpráva](docs/REPORT.md) popisuje výsledky a limity;
[PDF zprávy](output/pdf/MKZO_report.pdf) je připravené pro odevzdání.

| Služba | Adresa |
|---|---|
| Webový klient | [mkzo-projekt.vercel.app](https://mkzo-projekt.vercel.app/) |
| WSS | `wss://mkzo-kamailio.duckdns.org:4443` |
| SIP doména | `mkzo-kamailio.duckdns.org` |

Provozní stav k dnešnímu dni není touto dokumentací znovu ověřený.

---

## 📁 Struktura repozitáře

```
├── docker-compose.yml          # Konfigurace kontejnerů MariaDB a Kamailio
├── .env.example                # Šablona proměnných prostředí (doména, porty, hesla)
├── roadmapa_projektu.md        # Kompletní plán projektu (Fáze 1 až 5)
├── kamailio/                   # Backend – Kamailio SIP Server
│   ├── Dockerfile              # Sestavení Kamailia s moduly pro MySQL, TLS a WebSockets
│   ├── kamailio.cfg            # Konfigurace směrování, autentizace a WebSocket handshake
│   ├── tls.cfg                 # Konfigurace TLS/SSL certifikátů pro port 4443
│   └── scripts/
│       ├── init-db.sh          # Samostatné spuštění a kontrola databáze
│       └── add-user.sh         # Přidání testovacích SIP účtů (kamctl add)
├── certs/                      # Složka pro certifikáty (privkey.pem, fullchain.pem)
│   └── generate-self-signed.sh # Generátor self-signed certifikátu pro lokální vývoj
├── frontend/                   # Frontend – WebRTC SIP webový klient (React + Vite + JsSIP)
│   ├── src/
│   │   ├── App.jsx             # UI pro přihlášení, stav spojení a tlačítka Call / Hangup
│   │   └── App.css             # Styly rozhraní
│   └── package.json            # Závislosti (jssip, react, lucide-react)
└── docs/                       # Dokumentace k odevzdání
    ├── ARCHITECTURE.md         # Architektonický diagram a popis toku zpráv
    ├── TURN_ORACLE.md          # Instalace coturnu, porty a test
    └── REPORT.md               # Závěrečná zpráva dle zadání
```

---

## 🚀 Rychlý start pro vývoj

### 1. Příprava konfigurace
Při prvním spuštění vytvořte lokální `.env` s vlastními náhodnými hesly:
```bash
(umask 077; sed \
  -e "s/^MYSQL_ROOT_PASSWORD=$/MYSQL_ROOT_PASSWORD=$(openssl rand -hex 24)/" \
  -e "s/^MYSQL_PASSWORD=$/MYSQL_PASSWORD=$(openssl rand -hex 24)/" \
  .env.example > .env)
```
Existující `.env` nepřepisujte; změna hesla v něm sama o sobě nezmění heslo v existující databázi.

### 2. Certifikáty pro TLS / WSS
Pro první test vygenerujte lokální certifikát:
```bash
./certs/generate-self-signed.sh localhost
```
### 3. Spuštění Backend infrastruktury
Spusťte MariaDB a Kamailio (použijte `sudo`, pokud váš uživatel nemá přístup k Dockeru):
```bash
docker compose up -d --build --wait
docker compose ps
```

MariaDB při prvním startu s prázdným svazkem vytvoří tabulky ze stejného balíčku Kamailia, který se používá v SIP kontejneru. Kamailio počká, až jsou tabulky dostupné přes síť. Starší svazky bez tabulek vyžadují samostatnou migraci.

### 4. Testovací uživatelé
Vytvořte účty s vlastními hesly:
```bash
bash ./kamailio/scripts/add-user.sh alice@localhost 'VLASTNI_HESLO_ALICE'
bash ./kamailio/scripts/add-user.sh bob@localhost 'VLASTNI_HESLO_BOB'
```

### 5. Spuštění Frontendu
V samostatném terminálu přejděte do složky `frontend`:
```bash
cd frontend
npm install
npm run dev
```
Otevřete `http://localhost:3000` v prohlížeči.

---

## 🌐 Nasazení na Cloud (Oracle Cloud & Vercel)

Podrobný postup podle fází projektu naleznete v [roadmapa_projektu.md](roadmapa_projektu.md):

1. **Oracle Cloud (Fáze 1):**
   - Pro první start stačí SSH; WSS je ve výchozím stavu dostupné jen z VM.
   - Nasměrujte bezplatnou doménu (např. z DuckDNS.org) na IP serveru.
   - Spusťte `sudo certbot certonly --standalone -d tvoje-domena.duckdns.org`.
   - Pro veřejné WSS povolte `4443/tcp` (pro HTTP ověření certifikátu také `80/tcp`) a nastavte `SIP_DOMAIN` a `WSS_BIND_IP=0.0.0.0`. Do adresáře `SSL_CERTS_DIR` nasaďte skutečné soubory `fullchain.pem` a `privkey.pem`, např. pomocí deploy hooku Certbotu, který je po obnově zkopíruje a restartuje Kamailio. Samotné odkazy z adresáře `live/` uvnitř kontejneru nestačí.

2. **Vercel (Fáze 3):**
   - Propojte GitHub repozitář s [Vercel](https://vercel.com).
   - Nastavte Root Directory na `frontend`.
   - Nastavte `VITE_SIP_DOMAIN=mkzo-kamailio.duckdns.org` a `VITE_SIP_WS_SERVER=wss://mkzo-kamailio.duckdns.org:4443`. Vercel poskytne HTTPS pro přístup k mikrofonu.
   - Pokud přímá ICE cesta neprojde, nastavte [TURN](docs/TURN_ORACLE.md) v obou klientech. TURN běží na VM jako systémová služba mimo Compose.

---

## 📚 Dokumentace a odevzdání

- [Podrobná dokumentace projektu s vysvětlením (DOKUMENTACE.md)](DOKUMENTACE.md)
- [Architektura systému a toky dat](docs/ARCHITECTURE.md)
- [Závěrečná zpráva pro odevzdání](docs/REPORT.md)
- [PDF závěrečné zprávy](output/pdf/MKZO_report.pdf)
- Reprodukce PDF: `python scripts/build_report.py` (Python, ReportLab a Pillow; standardně fonty Arial a Consolas z Windows, případně `MKZO_REPORT_FONT_DIR`).
