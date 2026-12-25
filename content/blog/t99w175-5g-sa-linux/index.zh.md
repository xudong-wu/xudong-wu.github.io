---
title: "Linux 下开启 Foxconn T99W175 网卡的 5G SA 模式"
date: 2026-12-25
draft: false
---

最近收了一台二手 ThinkPad X1 Carbon Gen 9（3500 RMB），装了 Omarchy 之后整体用起来非常满意。机器自带一个 LTE 模块，插一张广电的流量卡之后，基本去哪里都不用担心上网的问题。

我一直以为这台五年多机龄的新西兰洋垃圾只支持 LTE。用了一段时间之后，觉得要是能支持 5G 就好了，这样通过 Tailscale 用 Restic 备份数据能快很多。随手一搜，结果发现联想其实有官方的 5G 模块（Foxconn T99W175）可以用，最后花了三百多买了个拆机货。

到了之后几乎没怎么配置就能直接用，但一直卡在 LTE 模式。最开始让 Kimi 3.1 Pro 搜了半天，结论是需要升级一下固件；但这台机器已经被我刷成 Omarchy 了，再重新装 Windows 实在太麻烦，就让 Codex 重新搜了一下，发现这个模块其实还需要一条 AT 指令才能打开 5G SA 模式。

下面是 Codex 和 AGY 总结的细节：

- **环境**：ThinkPad X1 Carbon Gen 9 + Omarchy，Foxconn T99W175（高通 X55，PCI ID `105b:e0ab`），固件 `T99W175.F0.1.0.0.9.GC.004.091`（`GCF`），中国广电卡。（如果首次装机遇到 FCC 锁，将 `/usr/share/ModemManager/fcc-unlock.available.d/105b:e0ab` 软链到 `/etc/ModemManager/fcc-unlock.d/` 并重启 ModemManager 即可。）
- **原因**：`mmcli -m any` 虽然显示支持 `3g, 4g, 5g` 且包含 `n28/n41/n78/n79` 频段，但 T99W175 还有一个 ModemManager 不暴露的独立开关 `AT^NR5G_MODE`（对应 QMI TLV `0x2b`）。默认值 `1` 为仅 NSA，而广电优先走 5G SA，因此一直回落 LTE。可选值：`0`（SA + NSA）、`1`（仅 NSA）、`2`（仅 SA）。
- **只读确认**：

```bash
sudo qmicli -d /dev/wwan0mbim0 --device-open-mbim --device-open-proxy \
  --nas-get-system-selection-preference --verbose 2>&1 | grep -i -A2 'type .*0x2b'
```

返回 `01:00:00:00` 即表示被锁在仅 NSA。

- **开启 5G SA**：向专用 AT 口 `/dev/wwan0at0`（不是 MBIM 口 `/dev/wwan0mbim0`）发送 `AT^NR5G_MODE=0`：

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

- **结果与回退**：无需刷固件或重置网卡，几秒内自动切到 `5gnr`（5G SA），保留 LTE 回落，且重启后依然生效。运行 `mmcli -m any` 看到 `access tech: 5gnr` 即可确认；如需改回默认，把上面的 `AT^NR5G_MODE=0` 改为 `AT^NR5G_MODE=1` 重跑即可。
- **参考**：[ddimension/wwand#75](https://github.com/ddimension/wwand/issues/75)。
