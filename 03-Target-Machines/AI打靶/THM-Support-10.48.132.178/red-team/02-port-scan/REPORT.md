```redteam
╔════════════════════════════════════════════════════╗
║  🔴 SECURITYBOX — FULL AUTO REPORT                ║
║  PHASE : 02 — PORT SCAN                           ║
║  TARGET: 10.48.132.178                                  ║
║  DATE  : 2026-12-09 11:10                                      ║
╚════════════════════════════════════════════════════╝
```

---

```bash
root@kali:~# nmap -sT -sV -n -Pn -T4 10.48.132.178
```

```output
PORT       STATE    SERVICE      VERSION
│     22/tcp  ssh           OpenSSH 9.6p1 Ubuntu 3ubuntu13.11 (Ubunt
│     80/tcp  http          Apache httpd 2.4.58 ((Ubuntu))
```

```output
► AUTOMATED FINDINGS ◄
  agent source: ssh -> kali -> nmap
  scan type  : tcp connect + version fingerprint
  total open : 2
  mode       : 1-10000 ports
```

```output
► BLUE TEAM HANDOFF ◄
  tcp connect burst to 10.48.132.178
  source ip  : 10.10.10.128 (kali vm)
  signature  : sequential port probes, no stealth
  detection  : zeek conn.log, ids alerts on port sweep
```
