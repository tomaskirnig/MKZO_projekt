---
marp: true
theme: default
paginate: true
size: 16:9
lang: cs
footer: "MKZO 2026 // WEBSOCKETS V KAMAILIO"
---

<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
  --sheet: #F6F7F9;
  --surface: #ECEFF3;
  --ink: #111318;
  --muted: #5A6270;
  --hairline: #D4DAE3;
  --cobalt: #0052CC;
  --cobalt-bright: #3B82F6;
  --teal: #0F766E;
  --emerald: #22C55E;
  --amber: #F59E0B;
  --carbon: #0E1116;
  --carbon-ink: #ECEFF4;
  --carbon-muted: #8B949E;
  --carbon-line: #232A35;
  --display: "Space Grotesk", "IBM Plex Sans", sans-serif;
  --sans: "IBM Plex Sans", "Segoe UI", sans-serif;
  --mono: "JetBrains Mono", Consolas, monospace;
}

section {
  font-family: var(--sans);
  background: var(--sheet);
  color: var(--ink);
  padding: 46px 64px 56px;
  font-size: 18px;
  line-height: 1.5;
  justify-content: flex-start;
}

.slug {
  font-family: var(--mono);
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--muted);
  margin: 0 0 8px 0;
}

.slug-accent {
  color: var(--cobalt);
  font-weight: 600;
}

section.dark .slug-accent {
  color: var(--cobalt-bright);
}

h1 {
  font-family: var(--display);
  font-size: 36px;
  font-weight: 700;
  line-height: 1.1;
  letter-spacing: -0.025em;
  color: var(--ink);
  margin: 0 0 24px 0;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--hairline);
}

h2 {
  font-family: var(--mono);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  margin: 0 0 8px 0;
}

p {
  margin: 0 0 12px 0;
}

code {
  font-family: var(--mono);
  font-size: 0.84em;
  background: var(--surface);
  color: var(--ink);
  border: 1px solid var(--hairline);
  padding: 1px 6px;
  border-radius: 2px;
}

pre {
  background: var(--carbon);
  color: var(--carbon-ink);
  border-radius: 2px;
  padding: 14px 18px;
  font-family: var(--mono);
  font-size: 13px;
  line-height: 1.45;
  margin: 18px 0 0 0;
  border: 1px solid var(--carbon-line);
  border-left: 3px solid var(--cobalt);
}

pre code {
  background: transparent;
  border: none;
  color: inherit;
  padding: 0;
  font-size: inherit;
}

/* Slide 1: Cover */
section.cover {
  background-color: var(--sheet);
  background-image: radial-gradient(#CBD2DC 1px, transparent 1px);
  background-size: 24px 24px;
  justify-content: space-between;
  padding: 52px 64px 48px;
}

.cover-hero {
  margin-top: 28px;
}

.cover-title {
  font-family: var(--display);
  font-size: 62px;
  font-weight: 700;
  line-height: 1.04;
  letter-spacing: -0.03em;
  color: var(--ink);
  margin: 14px 0 18px 0;
}

.cover-title span.hi {
  color: var(--cobalt);
}

.cover-sub {
  font-size: 21px;
  font-weight: 400;
  color: var(--muted);
  max-width: 720px;
  margin: 0;
}

.cover-grid {
  display: grid;
  grid-template-columns: 1fr 1.4fr 1fr;
  gap: 28px;
  padding-top: 18px;
  border-top: 1.5px solid var(--ink);
  background: rgba(246, 247, 249, 0.92);
}

.meta-label {
  font-family: var(--mono);
  font-size: 10.5px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 4px;
}

.meta-val {
  font-size: 15px;
  font-weight: 600;
  color: var(--ink);
}

.status-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--emerald);
  margin-right: 6px;
  vertical-align: middle;
}

/* Slide 2: Manifesto Split */
.manifesto-grid {
  display: grid;
  grid-template-columns: 0.95fr 1.05fr;
  gap: 0;
  margin-top: 12px;
}

.manifesto-left {
  padding-right: 44px;
  border-right: 1px solid var(--hairline);
}

.manifesto-quote {
  font-family: var(--display);
  font-size: 46px;
  font-weight: 700;
  line-height: 1.06;
  letter-spacing: -0.03em;
  color: var(--ink);
  margin: 0 0 24px 0;
}

.manifesto-quote span.hi {
  color: var(--cobalt);
}

.manifesto-right {
  padding-left: 44px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.goal-row {
  display: grid;
  grid-template-columns: 48px 1fr;
  align-items: baseline;
  padding: 18px 0;
  border-bottom: 1px solid var(--hairline);
  font-size: 18.5px;
}

.goal-row:first-of-type {
  border-top: 1px solid var(--hairline);
}

.goal-num {
  font-family: var(--mono);
  font-size: 13.5px;
  font-weight: 600;
  color: var(--cobalt);
}

/* Slide 3: Blueprint */
.spec-strip {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 24px;
  padding-bottom: 16px;
  margin-bottom: 14px;
  border-bottom: 1px solid var(--hairline);
}

.spec-col {
  border-right: 1px solid var(--hairline);
  padding-right: 18px;
}

.spec-col:last-child {
  border-right: none;
  padding-right: 0;
}

.spec-col p {
  font-size: 15px;
  color: var(--ink);
  margin: 0;
  line-height: 1.4;
}

.blueprint-wrap {
  width: 100%;
  height: 375px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* Slide 4: Code + Sequence */
.seq-grid {
  display: grid;
  grid-template-columns: 0.92fr 1.08fr;
  gap: 40px;
  align-items: start;
}

.step-row {
  display: grid;
  grid-template-columns: 38px 1fr;
  padding: 13px 0;
  border-bottom: 1px solid var(--hairline);
  font-size: 16px;
}

.step-num {
  font-family: var(--mono);
  font-size: 13px;
  font-weight: 600;
  color: var(--cobalt);
  padding-top: 2px;
}

/* Dark Carbon Slides (5 & 9) */
section.dark {
  background: var(--carbon);
  color: var(--carbon-ink);
}

section.dark .slug {
  color: var(--carbon-muted);
}

section.dark h1 {
  color: var(--carbon-ink);
  border-bottom-color: var(--carbon-line);
}

section.dark h2 {
  color: var(--carbon-muted);
}

section.dark code {
  background: #171B22;
  border-color: var(--carbon-line);
  color: var(--carbon-ink);
}

.dark-nat-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0;
  margin-top: 6px;
}

.dark-nat-col-left {
  padding-right: 34px;
  border-right: 1px solid var(--carbon-line);
}

.dark-nat-col-right {
  padding-left: 34px;
}

.dark-takeaway {
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid var(--carbon-line);
  font-size: 16px;
  color: var(--carbon-muted);
}

.dark-takeaway strong {
  color: var(--carbon-ink);
}

/* Slide 6: Full-Bleed Asymmetric Showcase */
section.showcase {
  padding: 0;
  display: grid;
  grid-template-columns: 0.92fr 1.08fr;
}

.showcase-left {
  padding: 46px 40px 52px 64px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
}

.showcase-left h1 {
  font-size: 34px;
  margin-bottom: 18px;
}

.endpoint-line {
  font-family: var(--mono);
  font-size: 12.5px;
  color: var(--ink);
  padding: 9px 0;
  border-bottom: 1px solid var(--hairline);
}

.endpoint-line span {
  color: var(--cobalt);
  font-weight: 600;
  margin-right: 10px;
}

.ui-feature-row {
  padding: 14px 0;
  border-bottom: 1px solid var(--hairline);
  font-size: 16px;
}

.ui-feature-row:last-child {
  border-bottom: none;
}

.showcase-right {
  background-color: var(--surface);
  background-image: radial-gradient(#C7D0DC 1px, transparent 1px);
  background-size: 20px 20px;
  border-left: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 28px 36px 42px;
}

.showcase-right img {
  height: 555px;
  width: auto;
  border-radius: 3px;
  border: 1px solid var(--hairline);
  box-shadow: 0 20px 44px rgba(17, 19, 24, 0.14);
}

.showcase-caption {
  font-family: var(--mono);
  font-size: 11px;
  color: var(--muted);
  margin-top: 14px;
  letter-spacing: 0.05em;
  background: rgba(236, 239, 243, 0.9);
  padding: 2px 8px;
}

/* Slide 7: Borderless Swiss Technical Matrix */
table {
  display: table !important;
  width: 100% !important;
  border-collapse: collapse;
  margin-top: 6px;
  border-top: 2px solid var(--ink);
  border-bottom: 2px solid var(--ink);
}

th {
  background: transparent;
  color: var(--muted);
  font-family: var(--mono);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  text-align: left;
  padding: 14px 16px 12px 0;
  border-bottom: 1px solid var(--ink);
}

th.col-win {
  color: var(--cobalt);
}

td {
  padding: 15px 16px 15px 0;
  border-bottom: 1px solid var(--hairline);
  font-size: 17px;
  vertical-align: top;
}

tr:last-child td {
  border-bottom: none;
}

td.col-key {
  font-family: var(--mono);
  font-size: 14px;
  font-weight: 600;
  color: var(--ink);
}

td.col-win {
  font-weight: 600;
  color: var(--ink);
}

td.col-other {
  color: var(--muted);
}

.tech-note {
  margin-top: 26px;
  padding-left: 18px;
  border-left: 3px solid var(--cobalt);
  font-family: var(--display);
  font-size: 20px;
  font-weight: 500;
  color: var(--ink);
}

/* Slide 8: Light Summary */
.summary-grid {
  display: grid;
  grid-template-columns: 1.18fr 0.82fr;
  gap: 54px;
  margin-top: 12px;
  align-items: start;
}

.summary-statement {
  font-family: var(--display);
  font-size: 40px;
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.025em;
  color: var(--ink);
  margin: 0 0 24px 0;
}

.summary-statement span.hi {
  color: var(--cobalt);
}

.summary-row {
  display: grid;
  grid-template-columns: 44px 1fr;
  padding: 15px 0;
  border-top: 1px solid var(--hairline);
  font-size: 17.5px;
}

.summary-row:last-child {
  border-bottom: 1px solid var(--hairline);
}

.summary-side {
  padding-top: 8px;
  border-left: 1px solid var(--hairline);
  padding-left: 38px;
}

.summary-side ul {
  margin: 10px 0 0 0;
  padding-left: 18px;
  color: var(--muted);
  font-size: 17px;
}

.summary-side li {
  margin-bottom: 12px;
}

/* Slide 9: Dedicated Thank You / Q&A */
section.dark-closing {
  background-color: var(--carbon);
  background-image: radial-gradient(#232A35 1px, transparent 1px);
  background-size: 24px 24px;
  color: var(--carbon-ink);
  justify-content: space-between;
  padding: 56px 64px 52px;
}

.thanks-hero {
  margin-top: 44px;
}

.thanks-title {
  font-family: var(--display);
  font-size: 64px;
  font-weight: 700;
  line-height: 1.04;
  letter-spacing: -0.03em;
  color: var(--carbon-ink);
  margin: 14px 0 14px 0;
}

.thanks-sub {
  font-family: var(--display);
  font-size: 28px;
  font-weight: 600;
  color: var(--cobalt-bright);
  margin: 0;
}

.thanks-grid {
  display: grid;
  grid-template-columns: 1fr 1.15fr 1.15fr;
  gap: 28px;
  padding-top: 20px;
  border-top: 1px solid var(--carbon-line);
  background: rgba(14, 17, 22, 0.9);
}

.thanks-label {
  font-family: var(--mono);
  font-size: 10.5px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--carbon-muted);
  margin-bottom: 6px;
}

.thanks-val {
  font-family: var(--mono);
  font-size: 13.5px;
  color: var(--carbon-ink);
}

/* Running Footer & Pagination */
footer {
  font-family: var(--mono);
  font-size: 10.5px;
  letter-spacing: 0.12em;
  color: var(--muted);
  left: 64px;
  bottom: 20px;
}

section::after {
  font-family: var(--mono);
  font-size: 10.5px;
  color: var(--muted);
  right: 64px;
  bottom: 20px;
}

section.dark footer,
section.dark::after {
  color: var(--carbon-muted);
}

section.showcase::after {
  right: 36px;
}
</style>

<!-- _class: cover -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div class="cover-hero">
  <div class="slug"><span class="slug-accent">MKZO</span> // RFC 7118 &middot; WSS &middot; DTLS-SRTP &middot; ICE/TURN // 2026</div>
  <div class="cover-title">WebSockets v Kamailio:<br><span class="hi">WebRTC SIP Proxy</span></div>
  <p class="cover-sub">Webový hlasový klient bez nutnosti instalace</p>
</div>

<div class="cover-grid">
  <div>
    <div class="meta-label">Autoři</div>
    <div class="meta-val">Tomáš Kirnig, Martin Kalus</div>
  </div>
  <div>
    <div class="meta-label">Technologie</div>
    <div class="meta-val">Kamailio 5.8 &middot; MariaDB &middot; React + JsSIP &middot; coturn</div>
  </div>
  <div>
    <div class="meta-label">Živá Instance</div>
    <div class="meta-val"><span class="status-dot"></span>mkzo-projekt.vercel.app</div>
  </div>
</div>

<!--
Dobrý den, v rámci projektu do předmětu MKZO jsme se zaměřili na propojení klasického SIP protokolu s moderním webovým prostředím pomocí Kamailia a WebRTC. Cílem bylo vytvořit plně funkční řešení, kde uživatel nemusí instalovat žádný software – stačí otevřít webový prohlížeč a zahájit šifrovaný hovor.
-->

---

<div class="slug"><span class="slug-accent">01</span> // Motivace a cíle</div>

# Motivace a cíle projektu

<div class="manifesto-grid">
  <div class="manifesto-left">
    <div class="manifesto-quote">Prohlížeč neumí <span class="hi">port 5060</span>.</div>
    <p>Klasický SIP používá surové sockety UDP/TCP, ke kterým webová aplikace nemá přístup.</p>
    <p style="color:var(--muted);">Řešení: signalizace přes <strong>WSS</strong> (RFC 7118) a přenos hlasu napřímo přes <strong>WebRTC (DTLS-SRTP)</strong> s kodekem Opus.</p>
  </div>
  <div class="manifesto-right">
    <h2>Technické cíle</h2>
    <div class="goal-row">
      <span class="goal-num">01</span>
      <span>Nasadit <strong>Kamailio SIP Proxy</strong> s WSS a TLS v cloudu</span>
    </div>
    <div class="goal-row">
      <span class="goal-num">02</span>
      <span>Vytvořit responzivní webový klient (<strong>React + JsSIP</strong>)</span>
    </div>
    <div class="goal-row">
      <span class="goal-num">03</span>
      <span>Zprovoznit obousměrný přenos hlasu přes různé sítě a NAT</span>
    </div>
  </div>
</div>

<!--
Klasický SIP je základem VoIP, ale běží nad UDP nebo TCP, k čemuž prohlížeč z bezpečnostních důvodů nemá přístup. Standard RFC 7118 definuje přenos SIPu přes WebSockets. Kamailio zde funguje jako SIP Proxy pro WSS transport, zatímco samotný zvuk přenáší WebRTC s nízkou latencí a povinným šifrováním DTLS-SRTP.
-->

---

<div class="slug"><span class="slug-accent">02</span> // Architektura</div>

# Architektura systému

<div class="spec-strip">
  <div class="spec-col">
    <h2>Backend &bull; Oracle Cloud VM</h2>
    <p>Docker Compose: <strong>Kamailio 5.8</strong> + <strong>MariaDB 10.11</strong></p>
  </div>
  <div class="spec-col">
    <h2>Transport &bull; TLS &amp; NAT</h2>
    <p>Let's Encrypt WSS <code>:4443</code> + vlastní <strong>coturn</strong> <code>:3478</code></p>
  </div>
  <div class="spec-col">
    <h2>Frontend &bull; Vercel HTTPS</h2>
    <p><strong>React 18 + Vite + JsSIP</strong> (vyžaduje HTTPS)</p>
  </div>
</div>

<div class="blueprint-wrap">
  <svg viewBox="0 0 1120 350" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <pattern id="bpGrid" width="24" height="24" patternUnits="userSpaceOnUse">
        <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#E2E7EE" stroke-width="0.8"/>
      </pattern>
      <marker id="tCob" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,1 L7,4 L0,7 Z" fill="#0052CC"/>
      </marker>
      <marker id="tCob2" markerWidth="8" markerHeight="8" refX="1" refY="4" orient="auto">
        <path d="M7,1 L0,4 L7,7 Z" fill="#0052CC"/>
      </marker>
      <marker id="tTeal" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
        <path d="M0,1 L7,4 L0,7 Z" fill="#0F766E"/>
      </marker>
      <marker id="tTeal2" markerWidth="8" markerHeight="8" refX="1" refY="4" orient="auto">
        <path d="M7,1 L0,4 L7,7 Z" fill="#0F766E"/>
      </marker>
    </defs>
    <rect x="0" y="0" width="1120" height="350" rx="2" fill="url(#bpGrid)" stroke="#D4DAE3" stroke-width="1"/>
    <rect x="20" y="95" width="250" height="175" rx="2" fill="#FFFFFF" stroke="#111318" stroke-width="1.8"/>
    <text x="40" y="126" font-family="JetBrains Mono, monospace" font-size="11" font-weight="600" fill="#5A6270">KLIENT A &bull; VERCEL HTTPS</text>
    <text x="40" y="154" font-family="Space Grotesk, sans-serif" font-size="21" font-weight="700" fill="#111318">Alice (Prohlížeč)</text>
    <line x1="40" y1="172" x2="250" y2="172" stroke="#D4DAE3" stroke-width="1"/>
    <text x="40" y="198" font-family="JetBrains Mono, monospace" font-size="12.5" fill="#0052CC">JsSIP &rarr; SIP over WSS</text>
    <text x="40" y="224" font-family="JetBrains Mono, monospace" font-size="12.5" fill="#0F766E">WebRTC &rarr; Mic / Audio</text>
    <text x="40" y="250" font-family="JetBrains Mono, monospace" font-size="11" fill="#5A6270">Opus &bull; ICE Agent</text>
    <rect x="370" y="18" width="380" height="205" rx="2" fill="#ECEFF3" stroke="#111318" stroke-width="1.8"/>
    <text x="390" y="44" font-family="JetBrains Mono, monospace" font-size="11" font-weight="600" fill="#111318">ORACLE CLOUD VM &bull; DOCKER COMPOSE</text>
    <rect x="390" y="60" width="340" height="72" rx="2" fill="#FFFFFF" stroke="#0052CC" stroke-width="1.8"/>
    <text x="408" y="88" font-family="Space Grotesk, sans-serif" font-size="18" font-weight="700" fill="#111318">Kamailio 5.8 SIP Proxy</text>
    <text x="408" y="112" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#5A6270">WSS :4443 (Let's Encrypt) &bull; SIP :5060</text>
    <rect x="390" y="148" width="164" height="58" rx="2" fill="#FFFFFF" stroke="#5A6270" stroke-width="1.3"/>
    <text x="405" y="173" font-family="Space Grotesk, sans-serif" font-size="14.5" font-weight="700" fill="#111318">MariaDB 10.11</text>
    <text x="405" y="193" font-family="JetBrains Mono, monospace" font-size="11" fill="#5A6270">subscriber, location</text>
    <rect x="566" y="148" width="164" height="58" rx="2" fill="#FFFFFF" stroke="#5A6270" stroke-width="1.3"/>
    <text x="581" y="173" font-family="Space Grotesk, sans-serif" font-size="14.5" font-weight="700" fill="#111318">coturn TURN</text>
    <text x="581" y="193" font-family="JetBrains Mono, monospace" font-size="11" fill="#5A6270">Relay :3478 UDP/TCP</text>
    <line x1="472" y1="132" x2="472" y2="148" stroke="#111318" stroke-width="1.5"/>
    <rect x="455" y="242" width="210" height="32" rx="2" fill="#FFFFFF" stroke="#5A6270" stroke-width="1.2"/>
    <text x="560" y="263" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#5A6270">Google STUN :19302</text>
    <rect x="850" y="95" width="250" height="175" rx="2" fill="#FFFFFF" stroke="#111318" stroke-width="1.8"/>
    <text x="870" y="126" font-family="JetBrains Mono, monospace" font-size="11" font-weight="600" fill="#5A6270">KLIENT B &bull; VERCEL HTTPS</text>
    <text x="870" y="154" font-family="Space Grotesk, sans-serif" font-size="21" font-weight="700" fill="#111318">Bob (Prohlížeč)</text>
    <line x1="870" y1="172" x2="1080" y2="172" stroke="#D4DAE3" stroke-width="1"/>
    <text x="870" y="198" font-family="JetBrains Mono, monospace" font-size="12.5" fill="#0052CC">JsSIP &rarr; SIP over WSS</text>
    <text x="870" y="224" font-family="JetBrains Mono, monospace" font-size="12.5" fill="#0F766E">WebRTC &rarr; Mic / Audio</text>
    <text x="870" y="250" font-family="JetBrains Mono, monospace" font-size="11" fill="#5A6270">Opus &bull; ICE Agent</text>
    <path d="M 274 115 L 328 115 L 328 96 L 386 96" fill="none" stroke="#0052CC" stroke-width="2.2" marker-start="url(#tCob2)" marker-end="url(#tCob)"/>
    <text x="318" y="82" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="600" fill="#0052CC">WSS SIGNALIZACE</text>
    <path d="M 846 115 L 792 115 L 792 96 L 734 96" fill="none" stroke="#0052CC" stroke-width="2.2" marker-start="url(#tCob2)" marker-end="url(#tCob)"/>
    <text x="808" y="82" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10.5" font-weight="600" fill="#0052CC">WSS SIGNALIZACE</text>
    <line x1="270" y1="228" x2="453" y2="258" stroke="#5A6270" stroke-width="1.2" stroke-dasharray="4,4"/>
    <line x1="850" y1="228" x2="667" y2="258" stroke="#5A6270" stroke-width="1.2" stroke-dasharray="4,4"/>
    <path d="M 145 274 L 145 316 L 975 316 L 975 274" fill="none" stroke="#0F766E" stroke-width="3" marker-start="url(#tTeal2)" marker-end="url(#tTeal)"/>
    <rect x="370" y="300" width="380" height="30" rx="2" fill="#F6F7F9" stroke="#D4DAE3" stroke-width="1"/>
    <text x="560" y="320" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12.5" font-weight="600" fill="#0F766E">P2P WEBRTC AUDIO (DTLS-SRTP) &bull; MIMO KAMAILIO</text>
  </svg>
</div>

<!--
Architektura je rozdělená na dvě části. Backend běží na Oracle Cloud VM v Dockeru: Kamailio poslouchá na portu 4443 s certifikátem Let's Encrypt a MariaDB ukládá SIP účty (tabulka subscriber) a aktivní registrace (location). Frontend v Reactu s JsSIP běží na Vercelu pod HTTPS, protože prohlížeče bez šifrovaného kontextu blokují mikrofon i WSS.
-->

---

<div class="slug"><span class="slug-accent">03</span> // Signalizace</div>

# Signalizace: SIP přes WebSockets

<div class="seq-grid">
  <div>
    <div class="step-row">
      <span class="step-num">01</span>
      <span><strong>HTTP Upgrade</strong> &rarr; přepnutí na obousměrný WebSocket kanál</span>
    </div>
    <div class="step-row">
      <span class="step-num">02</span>
      <span><strong><code>REGISTER</code></strong> &rarr; Digest auth (<code>auth_db</code>) + uložení lokace</span>
    </div>
    <div class="step-row" style="border-bottom:none;">
      <span class="step-num">03</span>
      <span><strong><code>INVITE</code> + SDP</strong> &rarr; <code>200 OK</code> &rarr; <code>ACK</code></span>
    </div>

```c
// kamailio/kamailio.cfg
event_route[xhttp:request] {
    if ($hdr(Upgrade) =~ "websocket"
        && $hdr(Connection) =~ "Upgrade"
        && $rm =~ "GET") {
        if (ws_handle_handshake()) {
            exit;
        }
    }
}
```
  </div>

  <div style="height:455px; display:flex; align-items:center;">
    <svg viewBox="0 0 540 430" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="sBlk" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,1 L7,4 L0,7 Z" fill="#111318"/>
        </marker>
        <marker id="sCob" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,1 L7,4 L0,7 Z" fill="#0052CC"/>
        </marker>
        <marker id="sTeal" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
          <path d="M0,1 L7,4 L0,7 Z" fill="#0F766E"/>
        </marker>
      </defs>
      <rect x="20" y="10" width="120" height="34" rx="2" fill="#FFFFFF" stroke="#111318" stroke-width="1.5"/>
      <text x="80" y="32" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="13.5" font-weight="700" fill="#111318">Alice (JsSIP)</text>
      <rect x="210" y="10" width="120" height="34" rx="2" fill="#0E1116"/>
      <text x="270" y="32" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="13.5" font-weight="700" fill="#ECEFF4">Kamailio</text>
      <rect x="400" y="10" width="120" height="34" rx="2" fill="#FFFFFF" stroke="#111318" stroke-width="1.5"/>
      <text x="460" y="32" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="13.5" font-weight="700" fill="#111318">Bob (JsSIP)</text>
      <line x1="80" y1="44" x2="80" y2="412" stroke="#D4DAE3" stroke-width="1.5"/>
      <line x1="270" y1="44" x2="270" y2="412" stroke="#D4DAE3" stroke-width="1.5"/>
      <line x1="460" y1="44" x2="460" y2="412" stroke="#D4DAE3" stroke-width="1.5"/>
      <line x1="84" y1="82" x2="265" y2="82" stroke="#0052CC" stroke-width="1.8" marker-end="url(#sCob)"/>
      <text x="175" y="73" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#0052CC">1. WSS Upgrade</text>
      <line x1="84" y1="126" x2="265" y2="126" stroke="#111318" stroke-width="1.6" marker-end="url(#sBlk)"/>
      <text x="175" y="117" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#111318">2. REGISTER</text>
      <line x1="266" y1="164" x2="85" y2="164" stroke="#0F766E" stroke-width="1.6" stroke-dasharray="4,3" marker-end="url(#sTeal)"/>
      <text x="175" y="155" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" font-weight="600" fill="#0F766E">200 OK (Online)</text>
      <line x1="84" y1="210" x2="265" y2="210" stroke="#0052CC" stroke-width="1.8" marker-end="url(#sCob)"/>
      <text x="175" y="201" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#0052CC">3. INVITE + SDP</text>
      <line x1="274" y1="226" x2="455" y2="226" stroke="#0052CC" stroke-width="1.8" marker-end="url(#sCob)"/>
      <text x="365" y="217" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#0052CC">INVITE + SDP</text>
      <line x1="456" y1="268" x2="275" y2="268" stroke="#0F766E" stroke-width="1.8" marker-end="url(#sTeal)"/>
      <line x1="266" y1="282" x2="85" y2="282" stroke="#0F766E" stroke-width="1.8" marker-end="url(#sTeal)"/>
      <text x="365" y="259" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" font-weight="600" fill="#0F766E">4. 200 OK + SDP</text>
      <line x1="84" y1="316" x2="265" y2="316" stroke="#111318" stroke-width="1.6" marker-end="url(#sBlk)"/>
      <line x1="274" y1="324" x2="455" y2="324" stroke="#111318" stroke-width="1.6" marker-end="url(#sBlk)"/>
      <text x="175" y="307" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#111318">5. ACK</text>
      <rect x="65" y="346" width="410" height="30" rx="2" fill="#ECEFF3" stroke="#0F766E" stroke-width="1.6"/>
      <text x="270" y="366" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#0F766E">6. WebRTC Audio (DTLS-SRTP)</text>
      <line x1="84" y1="402" x2="455" y2="402" stroke="#5A6270" stroke-width="1.5" stroke-dasharray="4,3"/>
      <text x="270" y="394" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#5A6270">7. BYE</text>
    </svg>
  </div>
</div>

<!--
Jakmile klient naváže WebSocket spojení, Kamailio v event_route[xhttp:request] zachytí HTTP Upgrade a přepne kanál na SIP. Uživatel se registruje metodou REGISTER s Digest autentizací proti MariaDB. Při volání odešle INVITE se zprávou SDP obsahující kodek Opus a ICE kandidáty, druhá strana odpoví 200 OK a po ACK běží audio napřímo.
-->

---

<!-- _class: dark -->

<div class="slug"><span class="slug-accent">04</span> // Klíčová výzva: Průchod NATem</div>

# Přenos médií a překonání NATu

<div class="dark-nat-grid">
  <div class="dark-nat-col-left">
    <h2>01 // Přímá cesta &bull; STUN</h2>
    <p style="font-size:15.5px; color:var(--carbon-muted); margin-bottom:16px;">Google STUN (<code>:19302</code>) zjistí veřejnou IP, audio teče P2P.</p>
    <svg viewBox="0 0 480 230" width="100%" height="230" xmlns="http://www.w3.org/2000/svg">
      <rect x="10" y="75" width="120" height="74" rx="2" fill="#151921" stroke="#ECEFF4" stroke-width="1.5"/>
      <text x="70" y="108" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#ECEFF4">Alice</text>
      <text x="70" y="129" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#8B949E">NAT (Wi-Fi)</text>
      <rect x="350" y="75" width="120" height="74" rx="2" fill="#151921" stroke="#ECEFF4" stroke-width="1.5"/>
      <text x="410" y="108" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#ECEFF4">Bob</text>
      <text x="410" y="129" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#8B949E">NAT (Domácí)</text>
      <line x1="135" y1="112" x2="345" y2="112" stroke="#22C55E" stroke-width="3"/>
      <text x="240" y="96" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#22C55E">Přímé UDP (DTLS-SRTP)</text>
      <text x="240" y="136" text-anchor="middle" font-family="IBM Plex Sans, sans-serif" font-size="12.5" fill="#8B949E">Nízká latence, mimo server</text>
    </svg>
  </div>

  <div class="dark-nat-col-right">
    <h2>02 // Záložní cesta &bull; coturn TURN</h2>
    <p style="font-size:15.5px; color:var(--carbon-muted); margin-bottom:16px;">Při symetrickém NATu přeposílá šifrovaný tok náš <code>coturn :3478</code>.</p>
    <svg viewBox="0 0 480 230" width="100%" height="230" xmlns="http://www.w3.org/2000/svg">
      <rect x="165" y="14" width="150" height="58" rx="2" fill="#1B1812" stroke="#F59E0B" stroke-width="1.8"/>
      <text x="240" y="40" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="14.5" font-weight="700" fill="#ECEFF4">coturn Relay</text>
      <text x="240" y="59" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#FBBF24">Oracle VM :3478</text>
      <rect x="10" y="122" width="120" height="74" rx="2" fill="#151921" stroke="#ECEFF4" stroke-width="1.5"/>
      <text x="70" y="155" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#ECEFF4">Alice</text>
      <text x="70" y="176" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#8B949E">Symetrický NAT</text>
      <rect x="350" y="122" width="120" height="74" rx="2" fill="#151921" stroke="#ECEFF4" stroke-width="1.5"/>
      <text x="410" y="155" text-anchor="middle" font-family="Space Grotesk, sans-serif" font-size="15" font-weight="700" fill="#ECEFF4">Bob</text>
      <text x="410" y="176" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#8B949E">Mobilní síť / FW</text>
      <path d="M 90 120 L 165 50" stroke="#F59E0B" stroke-width="2.5" fill="none"/>
      <path d="M 390 120 L 315 50" stroke="#F59E0B" stroke-width="2.5" fill="none"/>
      <line x1="135" y1="164" x2="345" y2="164" stroke="#EF4444" stroke-width="1.5" stroke-dasharray="5,4"/>
      <text x="240" y="185" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11.5" fill="#F87171">&times; Přímé P2P blokováno</text>
    </svg>
  </div>
</div>

<div class="dark-takeaway">
  <strong>Výsledek:</strong> 100% průchodnost i mezi Wi-Fi a mobilní sítí &mdash; média zůstávají koncově šifrovaná (DTLS-SRTP).
</div>

<!--
Největší výzvou je průchod přes NAT. Kamailio do zvuku nesahá, a pokud jsou oba klienti za restriktivním nebo mobilním NATem (např. Wi-Fi vs. mobilní data), čisté P2P selže a ICE skončí stavem failed. Vyřešili jsme to vlastním TURN serverem coturn na Oracle VM, který v případě potřeby přeposílá stále šifrovaný audio tok.
-->

---

<!-- _class: showcase -->

<div class="showcase-left">
  <div class="slug"><span class="slug-accent">05</span> // Živá demonstrace</div>
  <h1>Nasazený klient na Vercelu</h1>
  <div class="endpoint-line"><span>WEB</span> https://mkzo-projekt.vercel.app</div>
  <div class="endpoint-line" style="margin-bottom:16px;"><span>WSS</span> wss://mkzo-kamailio.duckdns.org:4443</div>
  <div class="ui-feature-row">SIP registrace přes WSS a živý stav spojení</div>
  <div class="ui-feature-row">Ovládání: <code>Call</code>, <code>Hangup</code>, <code>Přijmout</code>, <code>Odmítnout</code></div>
  <div class="ui-feature-row">Rozbalitelná sekce <strong>TURN</strong> pro různé sítě</div>
  <div class="ui-feature-row">Spodní <strong>Log událostí</strong> (JsSIP + ICE stavy)</div>
</div>

<div class="showcase-right">
  <img src="./assets/vercel_desktop.png" alt="Živá aplikace na Vercelu" />
  <div class="showcase-caption">PROD_INSTANCE // mkzo-projekt.vercel.app</div>
</div>

<!--
Zde je reálný screenshot výsledné aplikace nasazené na Vercelu. Rozhraní je minimalistické a přehledné: nahoře se přihlašujeme k produkčnímu Kamailiu přes WSS, uprostřed ovládáme hovor a v případě různých sítí můžeme rozbalit nastavení TURN serveru. Spodní panel vypisuje interní logy JsSIP v reálném čase.
-->

---

<div class="slug"><span class="slug-accent">06</span> // Zhodnocení</div>

# Srovnání s klasickým softphonem

<table>
  <thead>
    <tr>
      <th style="width:22%;">Kritérium</th>
      <th class="col-win" style="width:40%;">WebRTC klient (naše řešení)</th>
      <th style="width:38%;">Klasický softphone (MicroSIP, PhonerLite)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="col-key">INSTALACE</td>
      <td class="col-win">Žádná (stačí otevřít URL)</td>
      <td class="col-other">Nutná instalace a práva správce</td>
    </tr>
    <tr>
      <td class="col-key">PLATFORMY</td>
      <td class="col-win">Jakýkoliv OS i mobilní prohlížeč</td>
      <td class="col-other">Závislé na konkrétním OS</td>
    </tr>
    <tr>
      <td class="col-key">ŠIFROVÁNÍ</td>
      <td class="col-win">Vynuceno standardem (TLS + SRTP)</td>
      <td class="col-other">Volitelné (často nešifrovaný RTP)</td>
    </tr>
    <tr>
      <td class="col-key">FIREWALL</td>
      <td class="col-win">WSS (:4443) + TURN projde všude</td>
      <td class="col-other">Port 5060 bývá blokován</td>
    </tr>
    <tr>
      <td class="col-key">NEVÝHODY</td>
      <td class="col-win">Vyšší nároky na server (TLS, TURN)</td>
      <td class="col-other">Horší distribuce mezi uživatele</td>
    </tr>
  </tbody>
</table>

<div class="tech-note">
  Nulová instalace, povinné šifrování a spolehlivý průchod firewallem.
</div>

<!--
Když srovnáme naše webové řešení s klasickými aplikacemi jako MicroSIP nebo PhonerLite, hlavní přínos je v nulové bariéře pro uživatele: stačí poslat odkaz a hovor funguje bez instalace. Navíc WebRTC vynucuje šifrování přenosu a WSS spolu s TURN serverem spolehlivě projdou i přes firemní firewally.
-->

---

<div class="slug"><span class="slug-accent">07</span> // Závěr</div>

# Závěr projektu

<div class="summary-grid">
  <div>
    <div class="summary-statement">Projekt splnil <span class="hi">všechny cíle</span>.</div>
    <div class="summary-row">
      <span class="goal-num">01</span>
      <span>Cloudové <strong>Kamailio WSS + MariaDB</strong> v Dockeru</span>
    </div>
    <div class="summary-row">
      <span class="goal-num">02</span>
      <span>Nasazený <strong>React + JsSIP</strong> klient na Vercelu</span>
    </div>
    <div class="summary-row">
      <span class="goal-num">03</span>
      <span>Ověřený obousměrný hovor přes internet a NAT</span>
    </div>
  </div>

  <div class="summary-side">
    <h2>Možný budoucí rozvoj</h2>
    <ul>
      <li>Podpora videohovorů (WebRTC video tracky)</li>
      <li>Konferenční místnosti (RTPEngine / Janus)</li>
    </ul>
  </div>
</div>

<!--
Projekt splnil všechny vytyčené cíle – máme funkční cloudový backend s Kamailiem a TURN fallbackem, nasazeného webového klienta na Vercelu a ověřený obousměrný přenos hlasu přes internet. V budoucnu lze systém snadno rozšířit o videohovory nebo konference.
-->

---

<!-- _class: dark-closing -->
<!-- _paginate: false -->
<!-- _footer: "" -->

<div class="thanks-hero">
  <div class="slug"><span class="slug-accent">MKZO 2026</span> // Q&amp;A</div>
  <div class="thanks-title">Děkujeme za pozornost.</div>
  <p class="thanks-sub">Prostor pro dotazy</p>
</div>

<div class="thanks-grid">
  <div>
    <div class="thanks-label">Autoři</div>
    <div class="thanks-val">Tomáš Kirnig, Martin Kalus</div>
  </div>
  <div>
    <div class="thanks-label">Živá aplikace</div>
    <div class="thanks-val">https://mkzo-projekt.vercel.app</div>
  </div>
  <div>
    <div class="thanks-label">Repozitář</div>
    <div class="thanks-val">github.com/tomaskirnig/MKZO_projekt</div>
  </div>
</div>

<!--
Děkujeme za pozornost a rádi zodpovíme vaše dotazy.
-->
