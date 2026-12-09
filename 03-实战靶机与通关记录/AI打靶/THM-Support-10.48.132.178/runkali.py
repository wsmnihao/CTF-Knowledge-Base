#!/usr/bin/env python3
"""Read a shell command from stdin, run it on the Kali VM, print stdout/stderr."""
import sys
import paramiko

host = "10.10.10.128"
user = "kali"
password = "kali"

cmd = sys.stdin.read()
if not cmd.strip():
    sys.exit(0)

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(host, 22, user, password, timeout=15)
stdin, stdout, stderr = client.exec_command(cmd, timeout=600)
out = stdout.read().decode(errors="replace")
err = stderr.read().decode(errors="replace")
sys.stdout.write(out)
if err.strip():
    sys.stdout.write("\n[stderr]\n" + err)
client.close()
