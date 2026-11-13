# TURN pro test hovoru přes dvě sítě

Pokud se hovor přes WSS spojí, ale ICE skončí ve stavu `failed`, může prohlížeč
přenést zvuk přes autentizovaný TURN server. Následující nastavení používá
[coturn](https://github.com/coturn/coturn/blob/master/examples/etc/turnserver.conf)
na stejné Ubuntu VM jako Kamailio. Pro test používá samostatný TURN účet
a přístup přes UDP nebo TCP. WebRTC média zůstávají šifrovaná pomocí DTLS-SRTP.

## 1. Ubuntu VM

V SSH terminálu spusť následující blok na VM s veřejnou IP `144.24.252.200`.
Soukromá adresa se vezme z výchozího síťového rozhraní. Konfigurace je určená
pro první instalaci coturnu; existující konfiguraci zálohuj a uprav ručně.

```bash
sudo apt update
sudo apt install -y coturn

(
  set -eu
  private_ip=$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<NF;i++) if($i=="src"){print $(i+1); exit}}')
  test -n "$private_ip"
  turn_password=$(openssl rand -hex 24)
  sudo install -m 640 /etc/turnserver.conf /etc/turnserver.conf.before-mkzo
  sudo tee /etc/turnserver.conf >/dev/null <<EOF
listening-port=3478
listening-ip=$private_ip
relay-ip=$private_ip
external-ip=144.24.252.200/$private_ip
min-port=49160
max-port=49200
realm=mkzo-kamailio.duckdns.org
fingerprint
lt-cred-mech
user=mkzo-turn:$turn_password
user-quota=12
total-quota=24
no-cli
no-tls
no-dtls
no-tcp-relay
no-multicast-peers
denied-peer-ip=169.254.0.0-169.254.255.255
denied-peer-ip=10.0.0.0-10.255.255.255
denied-peer-ip=172.16.0.0-172.31.255.255
denied-peer-ip=192.168.0.0-192.168.255.255
EOF
  sudo chown root:turnserver /etc/turnserver.conf
  sudo chmod 640 /etc/turnserver.conf
  sudo systemctl enable coturn
  sudo systemctl restart coturn
  sudo systemctl is-active coturn
  printf 'TURN heslo (ulož si ho, neposílej do chatu): %s\n' "$turn_password"
)
```

Heslo je pro dočasný školní test. Opětovným spuštěním bloku ho změníš;
před testem ho zadej znovu v obou prohlížečích.

## 2. Síť a firewall

V Oracle v seznamu **Default Security List for mkzo-vcn** přidej tři samostatná
stateful ingress pravidla. Pro všechna nastav zdroj `0.0.0.0/0` a zdrojový port **All**:

| Protokol | Cílový port |
|---|---|
| UDP | `3478` |
| TCP | `3478` |
| UDP | `49160-49200` |

Na Ubuntu povol stejné porty ve stávajícím firewallu:

```bash
sudo iptables -C INPUT -p udp --dport 3478 -j ACCEPT 2>/dev/null ||
  sudo iptables -I INPUT 1 -p udp --dport 3478 -j ACCEPT
sudo iptables -C INPUT -p tcp --dport 3478 -j ACCEPT 2>/dev/null ||
  sudo iptables -I INPUT 1 -p tcp --dport 3478 -j ACCEPT
sudo iptables -C INPUT -p udp --dport 49160:49200 -j ACCEPT 2>/dev/null ||
  sudo iptables -I INPUT 1 -p udp --dport 49160:49200 -j ACCEPT
if command -v netfilter-persistent >/dev/null; then
  sudo netfilter-persistent save
fi
```

Bez služby `netfilter-persistent` jsou tato pravidla účinná hned, ale je třeba
je po restartu VM znovu použít nebo uložit pomocí správce firewallu.

## 3. Vercel a test

Pushni aktuální frontend a počkej na nové nasazení na Vercelu. Na obou zařízeních
rozbal **Hovory → TURN pro zvuk mezi různými sítěmi** a před hovorem vyplň:

- **TURN adresa:** `turn:mkzo-kamailio.duckdns.org:3478?transport=udp`
- **TURN uživatel:** `mkzo-turn`
- **TURN heslo:** hodnota ze serveru

SIP přihlášení se nemění. TURN heslo se zadává pouze do formuláře a není
součástí veřejného buildu. Pokud síť blokuje UDP mezi klientem a TURN serverem,
zkus na daném klientovi adresu s `?transport=tcp`.

V `chrome://webrtc-internals` zkontroluj, že ICE přejde na `connected` nebo
`completed`. Kandidát typu `relay` v **použitém** páru potvrzuje, že test běžel
přes TURN. Ověř slyšitelný hlas v obou směrech a ukončení hovoru. Pokud chybí
i samotný kandidát `relay`, zkontroluj údaje, pravidla pro port 3478 a výstup
`sudo journalctl -u coturn -n 50 --no-pager`.
