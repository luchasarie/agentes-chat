"""lab.py <out> <apk>: the same three messages in each layout, photographed in the shade and as a banner."""
import subprocess, sys, time, os
OUT, APK = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
sh = lambda c: subprocess.run(["adb", "shell", c], capture_output=True, text=True, timeout=120).stdout
def shot(n): open(f"{OUT}/{n}.png", "wb").write(subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True).stdout)
while sh("getprop sys.boot_completed").strip() != "1": time.sleep(2)
time.sleep(25)
sh("settings put global hide_error_dialogs 1; settings put system screen_off_timeout 2147483647; wm dismiss-keyguard; cmd notification set_notification_cooldown false")
print(subprocess.run(["adb", "install", "-r", "-g", APK], capture_output=True, text=True).stdout)
size = sh("wm size").split()[-1].split("x"); W, H = int(size[0]), int(size[1])
for s in ("title", "first", "ws-first", "group"):
    sh("am force-stop lab.push"); time.sleep(2)
    print(s, sh(f"am start -W -n lab.push/lab.Main --es set {s}")); time.sleep(2.5); shot(f"{s}-1-banner"); time.sleep(8)
    sh("cmd statusbar expand-notifications"); time.sleep(4); shot(f"{s}-2-shade")
    # The group opened, where the system folds one app's notifications into it.
    sh(f"input tap {int(W*0.94)} {int(H*0.272)}"); time.sleep(3); shot(f"{s}-3-open")
    sh("cmd statusbar collapse"); time.sleep(2)
