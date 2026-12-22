# Xtreme Sidedoor for Airtel Xstream IPTV Box (`UIW4078ATL`) — Enable ADB & Debloat Guide

> **Slipping past the greyed door.** On stock firmware, **Install from unknown sources is disabled with no option to turn it on**, and the **USB/ADB debugging toggle is greyed out** in Developer Options. This guide uses an older recovery firmware (`update.zip`), DNS blocking, and two Termux broadcasts to unlock full ADB access and strip out Airtel and icx locks.

### Tested Models
This guide **may work on other Airtel Xstream IPTV models** too (like `IPTV002`), though I've only tested it on 001 box. If you try it on another model and it works, let me know on Telegram so I can update this table.

| Model | Variant | Status | Notes |
| --- | --- | --- | --- |
| `UIW4078ATL` | Airtel Xstream IPTV1-VT (Android 14) | ✅ Verified | Tested personally, may not work on 14.48 (latest fw)|
| `IPTV002` | Airtel Xstream IPTV | ⚠️ Unverified | Likely similar, not tested |
| Other Airtel / Technicolor STBs | — | ❓ Unverified | Report results if you try |

### Files in this repo (**Download from the [Releases](https://github.com/cheekupie-sh/xtreme-sidedoor/releases) section**)
- `update.zip` — Firmware package for `adb sideload` in recovery (**ONLY FOR UIW4078ATL model box**)
- `debloat.py` — One click ADB debloat script
- `block_domains_win.py` — (Optional Windows script for domain blocking)

---

## 1. Recovery & Downgrade (**ONLY FOR UIW4078ATL model box NOTE IF YOUR DEVICE IS UPDATED TO 14.48 SKIP THIS STEP**)
1. Download `update.zip` from the **[Releases](https://github.com/cheekupie-sh/xtreme-sidedoor/releases)** section of this repo.
2. Use a pin to press and hold the **Reset** button on the back of the box to boot into Android Recovery.
3. Select **Apply update from ADB** and flash `update.zip`:
   ```sh
   adb sideload update.zip
   ```
4. Run **Wipe data/factory reset** and reboot the box.

> **⚠️ WARNING:** After wiping, **do NOT connect the box to the internet** until the domains below are blocked. If it connects to their servers during setup, it will check in and push locks and updates.

---

## 2. Block These Domains (Before Connecting the Box to the Internet)

### Domains to Block
```text
airtel.in
airtelxstream.in
xstream.in
airtelbroadband.in
airteldigitaltv.in
wynk.in
airtelxstreamota.com
airtel.tv
conviva.com
icxdc
streamready.in
airtel.com
```

### Option A: OpenWrt (What I Used)
Put this in `/etc/dnsmasq.d/airtel.conf` (or via LuCI → Network → DHCP and DNS → Addresses):

```sh
address=/airtel.in/0.0.0.0
address=/airtelxstream.in/0.0.0.0
address=/xstream.in/0.0.0.0
address=/airtelbroadband.in/0.0.0.0
address=/airteldigitaltv.in/0.0.0.0
address=/wynk.in/0.0.0.0
address=/[airtelxstreamota.com/0.0.0.0](https://airtelxstreamota.com/0.0.0.0)
address=/airtel.tv/0.0.0.0
address=/[conviva.com/0.0.0.0](https://conviva.com/0.0.0.0)
address=/icxdc/0.0.0.0
address=/streamready.in/0.0.0.0
address=/[airtel.com/0.0.0.0](https://airtel.com/0.0.0.0)
```

Restart dnsmasq:
```sh
/etc/init.d/dnsmasq restart
```

### Option B: Without OpenWrt — AdGuard Home / Laptop / Windows Ethernet
Reference guide: [XDA Forums — Soft-mod Airtel Xstream Box](https://xdaforums.com/t/guide-how-to-soft-mod-airtel-xstream-box-latest-version.4797746/)

If you don't have an OpenWrt router, run **AdGuard Home** on a Raspberry Pi or an old laptop and add these rules under **Filters → Custom filtering rules**:

```text
||airtel.in^
||airtelxstream.in^
||xstream.in^
||airtelbroadband.in^
||airteldigitaltv.in^
||wynk.in^
||airtelxstreamota.com^
||airtel.tv^
||conviva.com^
||icxdc^
||streamready.in^
||airtel.com^
```

Ways to route the box through filtered DNS:
- **Normal Wi-Fi router:** Point the router's DHCP DNS server to the IP of the device running AdGuard Home.
- **No router (Laptop Hotspot):** Connect your laptop to phone internet, run AdGuard Home on it, turn on the laptop's Wi-Fi hotspot, and connect the Airtel box to that hotspot.
- **Windows PC + Ethernet (`block_domains_win.py`):**
  1. Connect the Airtel box to your Windows PC with an Ethernet cable.
  2. Open **PowerShell / CMD as Administrator** and run:
     ```sh
     python block_domains_win.py
     ```
     Or set a filtered DNS (e.g., NextDNS / AdGuard DNS) on your adapter at the same time:
     ```sh
     python block_domains_win.py --iface="Wi-Fi" --dns=<your-filtered-dns-ip>
     ```
     Optional local UDP/53 sinkhole (only if port 53 is free):
     ```sh
     python block_domains_win.py --sinkhole
     ```
     To undo the hosts file changes:
     ```sh
     python block_domains_win.py --undo
     ```
  3. Open `ncpa.cpl` → right-click **Wi-Fi** → **Properties → Sharing**, check **Allow other network users to connect through this computer's Internet connection**, and select your **Ethernet** adapter.

> **⚠️ Downside for `block_domains_win.py`:** Windows ICS runs its own DNS/DHCP (`192.168.137.1`), which can conflict with UDP port 53 (breaking `--sinkhole`) or allow DoH/fallback DNS requests to bypass the `hosts` file. For reliable blocking, prefer **OpenWrt**, **AdGuard Home**, or **NextDNS** (and check the Query Log to confirm the box's requests are being blocked).

---

## 3. Initial Setup & Installing Apps (using Play Store)
1. On the setup screen, connect to your filtered Wi-Fi / Ethernet network and sign in with your **Google account**.
2. On the home screen, the Airtel launcher will show **no internet** — that's expected because the domains are blocked.
3. Open the **Google Play Store** (**Settings → Apps → Google Play Store**, or press the Google Assistant button on the remote and say `"Open Play Store"`).
4. **Disable auto-updates first** before installing anything:
   `Play Store → Settings → Network preferences → Auto-update apps → Don't auto-update apps`
5. Install from the Play Store (since **Install from unknown sources is locked off** by default):
   - **Projectivy Launcher** (`com.spocky.projengmenu`)
   - **Termux** (`com.termux`)

*Tip: If Projectivy's accessibility confirmation button appears greyed out on your firmware, try pressing the confirm button quickly right after entering the accessibility screen.*

---

## 4. Enable Developer Options & ADB (via Termux)
1. Open **Settings → System → About** and press **Build** 7 times to unlock Developer Options.
2. Inside Developer Options, the **USB/ADB debugging** toggle will still be greyed out.
3. Open **Termux** and run these two commands to unlock it:
   ```sh
   am broadcast -a oem.intent.action.DEVELOPER_ENABLE --ez toggle_value true
   ```
4. Connect the box to your laptop via USB and run:
   ```sh
   adb devices
   ```
5. An authorization prompt will pop up on the TV screen — tick **Always allow from this computer** and click **Allow**. You now have working USB ADB.

> **⚠️ Important Notes:**
> - Once USB ADB is enabled, **USB keyboards and mouse will stop working** on the box.
> - **Do NOT turn on USB Host Mode** in Settings, otherwise it can disable ADB.
> - **Run `debloat.py` before removing your DNS blocking**, otherwise icx and Airtel services can check in and update the box once unfiltered internet is restored.

---

## 5. Run `debloat.py`
Once ADB is authorized, run:

```sh
# Standard debloat (disables Airtel controllers and icx locks, keeps OTT apps)
python3 debloat.py

# Also uninstall preloaded OTT apps for user 0
python3 debloat.py --uninstall-ott
```

> **Note:** `com.technicolor.enableUpdates` stays **enabled** on purpose because disabling it causes **Developer Options** in Android Settings to crash (`DevelopmentFragment.refreshDbRecord` NPE on `com.technicolor.contentprovider`). The script restricts its background/wake-lock usage via `appops` and puts it in the `restricted` standby bucket instead.

---

## Support / Donate
If this guide helped you out, feel free to support my work — help me buy actual AAA batteries for the remote 😂:

<img src="assets/battery-donate.jpg" alt="Help me buy batteries" width="320" />

If you'd like to support my work and donate or report results from another STB model, reach out on Telegram: **[t.me/Sdk30Target](https://t.me/Sdk30Target)**

---

## License
Feel free to modify, improve, and share these scripts. Released under the **MIT License** — use at your own risk, and keep credits to the respective authors when redistributing.

---

## Credits
- **Guide & scripts:** `cheekupie-sh` ([t.me/Sdk30Target](https://t.me/Sdk30Target))
- **DNS blocking & Play Store app setup:** [XDA Forums — Soft-mod Airtel Xstream Box Guide](https://xdaforums.com/t/guide-how-to-soft-mod-airtel-xstream-box-latest-version.4797746/) *(use the Google Play Store directly to install Projectivy Launcher and Termux — remember to turn off auto-updates first).*
- **README formatting:** Thanks to Gemini for helping write this README.
- **Honourable mention:** No thanks to AI tools like Claude and Gemini that straight-up denied to help :(