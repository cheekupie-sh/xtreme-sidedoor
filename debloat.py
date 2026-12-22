"""
Credit: https://github.com/cheekupie-sh
UIW4078ATL (Airtel Xstream IPTV1-VT) ADB debloat script
"""

import argparse
import subprocess

CREDIT = "Credit: github.com/cheekupie-sh"

DISABLE_PKGS = [
    "com.airtel.tv",
    "com.airtel.fti",
    "tv.airtel.xstream.tvapp",
    "com.glance.tv.screensaver",
    "com.tataelxsi.icx",
    "com.technicolor.android.BootupTraceQR",
    "android.autoinstalls.config.technicolor",
    "com.technicolor.oba",
    "com.firmware.update",
    "com.apps.updater",
    "com.droidlogic.updater",
    "com.google.android.katniss",
    "com.google.android.tvrecommendations",
    "com.google.android.apps.mediashell",
    "com.google.android.backdrop",
    "com.android.dreams.basic",
    "com.android.marvin.talkback",
    "com.android.feedback",
    "com.android.tv.feedbackconsent",
    "com.android.syncadapters.calendar",
    "com.android.providers.calendar",
    "com.android.printspooler",
    "com.android.federatedcompute.services",
    "com.droidlogic.exoplayer2.demo",
    "com.droidlogic.streaming.inputsourcetest",
]

OTT_UNINSTALL_PKGS = [
    "com.spotify.tv.android",
    "com.netflix.ninja",
    "com.netflix.tokenmanager",
    "com.amazon.amazonvideo.livingroom",
    "com.apple.atve.androidtv.appletv",
    "in.startv.hotstar",
    "com.google.android.youtube.tv",
    "com.google.android.youtube.tvmusic",
    "com.google.android.play.games",
    "com.gameloft.android.ANMP.GloftA8HM",
    "com.tcl.browser",
    "com.internet.tvbrowser",
]


def adb(args):
    subprocess.run(["adb", "shell", *args], check=False)


def main():
    print(f"[{CREDIT}] Airtel Xstream IPTV Debloat")
    parser = argparse.ArgumentParser(description=f"Debloat UIW4078ATL ({CREDIT})")
    parser.add_argument("--uninstall-ott", action="store_true", help="Uninstall preloaded OTT apps for user 0")
    parser.add_argument("--launcher", default="com.spocky.projengmenu/.ui.home.MainActivity")
    args = parser.parse_args()

    print("Setting default launcher...")
    adb(["cmd", "package", "set-home-activity", args.launcher])

    print("Disabling Airtel/ICX/bloat packages...")
    for pkg in DISABLE_PKGS:
        adb(["pm", "disable-user", "--user", "0", pkg])
        adb(["am", "force-stop", pkg])

    if args.uninstall_ott:
        print("Uninstalling preloaded OTT apps for user 0...")
        for pkg in OTT_UNINSTALL_PKGS:
            adb(["pm", "uninstall", "--user", "0", pkg])

    print("Keeping com.technicolor.enableUpdates enabled (required by Developer Options) and restricting background...")
    adb(["pm", "enable", "com.technicolor.enableUpdates"])
    for op in ["RUN_IN_BACKGROUND", "RUN_ANY_IN_BACKGROUND", "WAKE_LOCK"]:
        adb(["cmd", "appops", "set", "com.technicolor.enableUpdates", op, "ignore"])
    adb(["am", "set-standby-bucket", "com.technicolor.enableUpdates", "restricted"])

    print("Disabling animations...")
    for key in ["window_animation_scale", "transition_animation_scale", "animator_duration_scale"]:
        adb(["settings", "put", "global", key, "0"])

    adb(["input", "keyevent", "KEYCODE_HOME"])
    print(f"Done. ({CREDIT})")


if __name__ == "__main__":
    main()