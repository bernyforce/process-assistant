"""Client WebSocket minimal (stdlib) : Origin étrangère, sans sous-protocole, tente d'obtenir un shell ttyd.
Usage : python3 outils/test-ttyd-origine.py [chemin]   (défaut /ws). Sortie 0 = shell obtenu, 1 = refusé."""
import base64, json, os, socket, struct, sys, time

HOTE, PORT = "127.0.0.1", int(os.environ.get("RAG_TTYD_PORT", "7681"))
CHEMIN = sys.argv[1] if len(sys.argv) > 1 else "/ws"
ORIGINE = os.environ.get("TEST_ORIGINE", "http://evil.example")  # témoin : origine légitime
HOTE_HTTP = os.environ.get("TEST_HOST", f"{HOTE}:{PORT}")  # rebinding DNS : evil.example:7681
PROTO = os.environ.get("TEST_PROTO", "")  # témoin : "tty"


def trame(op, data):
    m = os.urandom(4)
    n = len(data)
    h = bytes([0x80 | op]) + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack(">H", n))
    return h + m + bytes(b ^ m[i % 4] for i, b in enumerate(data))


def main():
    s = socket.create_connection((HOTE, PORT), 3)
    cle = base64.b64encode(os.urandom(16)).decode()
    req = (f"GET {CHEMIN}?arg=complet&arg=0 HTTP/1.1\r\nHost: {HOTE_HTTP}\r\nUpgrade: websocket\r\n"
           f"Connection: Upgrade\r\nSec-WebSocket-Key: {cle}\r\nSec-WebSocket-Version: 13\r\n"
           f"Origin: {ORIGINE}\r\n" + (f"Sec-WebSocket-Protocol: {PROTO}\r\n" if PROTO else "") + "\r\n")
    s.sendall(req.encode())
    try:
        rep = s.recv(4096)
    except OSError as e:
        rep = b""
        print("erreur reception:", e)
    ligne = rep.split(b"\r\n", 1)[0].decode(errors="replace")
    print("Origin:", ORIGINE, "| Host:", HOTE_HTTP, "| sous-protocole:", PROTO or "(aucun)")
    print("poignee de main:", ligne or "(connexion coupee)")
    if b" 101 " not in rep[:20]:
        print("VERDICT: REFUSE (pas de 101)"); return 1
    s.sendall(trame(2, json.dumps({"AuthToken": "", "columns": 80, "rows": 24}).encode()))
    time.sleep(1.5)
    s.sendall(trame(2, b"0" + b"\x15echo TEST_ORIGINE_$((40+2))\r"))
    fin, recu = time.time() + 5, b""
    s.settimeout(0.5)
    while time.time() < fin:
        try:
            d = s.recv(65536)
            if not d: break
            recu += d
        except socket.timeout:
            pass
        if b"TEST_ORIGINE_42" in recu: break
    s.close()
    print("octets recus:", len(recu), recu[:60])
    if b"TEST_ORIGINE_42" in recu:
        print("VERDICT: SHELL OBTENU (TEST_ORIGINE_42 calcule par le shell)"); return 0
    print("VERDICT: PAS DE SORTIE SHELL"); return 1


if __name__ == "__main__":
    sys.exit(main())
