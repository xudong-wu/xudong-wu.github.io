---
title: "Enabling 5G SA on a Foxconn T99W175 Modem in Linux"
date: 2026-12-25
draft: false
---

I recently picked up a secondhand ThinkPad X1 Carbon Gen 9 ($500) and installed Omarchy on it. Overall I've been really happy with it — it even came with a built-in LTE modem, so with a China Broadnet data SIM I rarely have to worry about getting online anywhere.

I had always assumed a five-year-old laptop from New Zealand like this only supported LTE. After using it for a while, I started wishing it had 5G so my Restic backups over Tailscale would run faster. A quick search showed that Lenovo actually has an official 5G module (Foxconn T99W175) that fits, so I grabbed a salvaged one for ~$45.

Once installed, it worked with almost no setup, except it stayed stuck on LTE. At first I had Kimi 3.1 Pro dig into it, and the conclusion was that I needed to update the modem firmware. Since the laptop is already running Omarchy, reinstalling Windows just for a firmware update felt like way too much trouble. I asked Codex to search again, and it turned out this module just needs an AT command to turn on 5G SA mode.

Here are the concise details summarized by Codex and AGY:

- **Setup:** ThinkPad X1 Carbon Gen 9 running Omarchy, Foxconn T99W175 (Snapdragon X55, PCI ID `105b:e0ab`), firmware `T99W175.F0.1.0.0.9.GC.004.091` (`GCF`), China Broadnet SIM. (If the modem starts FCC-locked on first install, symlink `/usr/share/ModemManager/fcc-unlock.available.d/105b:e0ab` into `/etc/ModemManager/fcc-unlock.d/` and restart ModemManager.)
- **Cause:** Even though `mmcli -m any` reports `3g, 4g, 5g` allowed with `n28/n41/n78/n79` enabled, the T99W175 has a separate switch that ModemManager does not expose: `AT^NR5G_MODE` (QMI TLV `0x2b`). It defaults to `1` (NSA only), which forces SA-first carriers like China Broadnet back to LTE. Values: `0` (SA + NSA), `1` (NSA only), `2` (SA only).
- **Read-only check:**

```bash
sudo qmicli -d /dev/wwan0mbim0 --device-open-mbim --device-open-proxy \
  --nas-get-system-selection-preference --verbose 2>&1 | grep -i -A2 'type .*0x2b'
```

If it returns `01:00:00:00`, the modem is locked to NSA only.

- **Enable 5G SA:** Send `AT^NR5G_MODE=0` on the dedicated AT port `/dev/wwan0at0` (not the MBIM port `/dev/wwan0mbim0`):

```bash
sudo python3 - <<'PY'
import os, re, select, time

fd = os.open("/dev/wwan0at0", os.O_RDWR | os.O_NONBLOCK | os.O_NOCTTY)

def at(cmd):
    os.write(fd, (cmd + "\r").encode())
    buf, end = b"", time.monotonic() + 3
    while time.monotonic() < end:
        if select.select([fd], [], [], 0.2)[0]:
            buf += os.read(fd, 4096)
            if re.search(rb"(?m)^(?:OK|ERROR|\+CME ERROR:.*)\r?$", buf):
                break
    print(buf.decode(errors="replace").strip())

at("AT^NR5G_MODE?")
at("AT^NR5G_MODE=0")
at("AT^NR5G_MODE?")
os.close(fd)
PY
```

- **Result & rollback:** No firmware update or reset needed — within seconds the modem switched to `5gnr` (5G SA) with LTE fallback intact, and it survived reboot. Verify with `mmcli -m any` (`access tech: 5gnr`), or revert with `AT^NR5G_MODE=1`.
- **Reference:** [ddimension/wwand#75](https://github.com/ddimension/wwand/issues/75).
