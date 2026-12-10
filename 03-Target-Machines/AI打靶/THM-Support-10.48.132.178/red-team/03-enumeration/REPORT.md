```redteam
╔════════════════════════════════════════════════════╗
║  🔴 SECURITYBOX — FULL AUTO REPORT                ║
║  PHASE : 03 — ENUMERATION                         ║
║  TARGET: 10.48.132.178                                  ║
║  DATE  : 2026-12-09 11:11                                      ║
╚════════════════════════════════════════════════════╝
```

---

### Web Directory Enumeration

```bash
root@kali:~# gobuster dir -u http://10.48.132.178 -w common.txt -t 30
```

```output
.htpasswd            (Status: 403) [Size: 278]
      .hta                 (Status: 403) [Size: 278]
      .htaccess            (Status: 403) [Size: 278]
      includes             (Status: 301) [Size: 317] [--> http://10.48.132.178/includes/]
      index.php            (Status: 200) [Size: 2591]
      info.php             (Status: 200) [Size: 73321]
      js                   (Status: 301) [Size: 311] [--> http://10.48.132.178/js/]
      layout               (Status: 301) [Size: 315] [--> http://10.48.132.178/layout/]
      server-status        (Status: 403) [Size: 278]
      skins                (Status: 301) [Size: 314] [--> http://10.48.132.178/skins/]
```

### Discovered Web Paths
```output
      [404] /phpMyAdmin/
      [404] /twiki/
      [404] /dav/
      [404] /dvwa/
      [404] /mutillidae/
      [404] /phpinfo.php
      [404] /robots.txt
      [404] /.git/
      [404] /admin/
      [404] /backup/
```

### Service Credentials

```output
    SSH:   none found
```



### Decision Chain

```output
  [1] nmap found 2 ports
  [2] web port(s) -> launched gobuster + path probe
  [3] ssh port(s) -> tested default creds + hydra
  [4] ftp port(s) -> tested anonymous login
  [5] smb port(s) -> enum4linux + share listing
```

```output
► BLUE TEAM HANDOFF ◄
  Web scans: gobuster generates sequential HTTP requests — visible in web server access logs
  Cred testing: SSH auth failures logged in /var/log/auth.log
  FTP/SMB: anonymous access attempts logged by services
  Detection: correlate multiple failed auths + directory brute force patterns
```
