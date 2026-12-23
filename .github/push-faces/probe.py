"""probe.py <out> <apk> [<apk> ...]: each app gets the same pushes, as Firebase hands them to a phone, and what the
system shows is photographed: the shade in both themes, the banner over the home screen, and the notification's dump."""
import json, shlex, subprocess, sys, time, os

OUT, APKS = sys.argv[1], sys.argv[2:]
PKG = "chat.agentes.app.preview"
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

def adb(*a, **k):
    return subprocess.run(["adb", *a], capture_output=True, text=True, timeout=k.get("timeout", 180))

def sh(cmd, **k):
    r = adb("shell", cmd, **k)
    return r.stdout + r.stderr

def shot(name):
    raw = subprocess.run(["adb", "exec-out", "screencap", "-p"], capture_output=True, timeout=90).stdout
    open(f"{OUT}/{name}.png", "wb").write(raw)

seq = 0
def push(data):
    global seq
    seq += 1
    extras = {"google.message_id": f"0:{int(time.time()*1000)}%{seq}", "from": "1234567890", "google.delivered_priority": "high",
              "google.original_priority": "high", "sound": "default", "channelId": "default", **data}
    args = " ".join(f"--es {shlex.quote(k)} {shlex.quote(v)}" for k, v in extras.items())
    print(sh(f"am broadcast --include-stopped-packages -a com.google.android.c2dm.intent.RECEIVE -n {PKG}/com.google.firebase.iid.FirebaseInstanceIdReceiver {args}").strip()[-160:], flush=True)

def msg(title, text, org="org-aurora", sender=None, workspace=None, kind="dm"):
    d = {"title": title, "message": text, "body": json.dumps({"orgId": org, "kind": kind, "notificationId": f"n{seq}"})}
    if sender: d["sender"] = json.dumps(sender, ensure_ascii=False)
    if workspace: d["subtitle"] = workspace
    return d

LUMA = {"id": "agent-luma", "kind": "agent", "name": "Luma"}
ANA = {"id": "user-ana", "kind": "person", "name": "Ana Prado"}
CADU = {"id": "agent-new", "kind": "agent", "name": "Cadu"}
LONG = {"id": "user-long", "kind": "person", "name": "Maria Fernanda de Souza Albuquerque"}
SETS = {
  "1-one": [
    msg("Rotina falhou", "Resumo da manhã", kind="routine_failed"),
    msg("Cadu", "Terminei o relatório de vendas.", sender=CADU),
    msg("Luma precisa da sua aprovação", "Enviar o e-mail para 42 clientes", sender={**LUMA, "line": "Precisa da sua aprovação"}, kind="approval"),
    msg("Ana Prado", "Consegue olhar a proposta antes das 15h?", sender=ANA),
  ],
  "2-two": [
    msg("Rotina falhou", "Resumo da manhã", kind="routine_failed", workspace="Estúdio Aurora"),
    msg("Cadu", "Terminei o relatório de vendas.", sender=CADU, workspace="Estúdio Aurora"),
    msg("Luma precisa da sua aprovação", "Enviar o e-mail para 42 clientes", sender={**LUMA, "line": "Precisa da sua aprovação"}, kind="approval", workspace="Estúdio Aurora"),
    msg("Ana Prado", "Consegue olhar a proposta antes das 15h?", sender=ANA, workspace="Padaria do Zé", org="org-ze"),
  ],
  "3-same": [
    msg("Maria Fernanda de Souza Albuquerque", "Fechei com o cliente, começamos na segunda.", sender=LONG, workspace="Associação Brasileira de Produtores de Queijo", org="org-queijo"),
    msg("Ana Prado", "A reunião passou para as 10h.", sender=ANA, workspace="Estúdio Aurora"),
    msg("Ana Prado", "O forno novo chegou!", sender=ANA, workspace="Padaria do Zé", org="org-ze"),
  ],
}

def ready():
    adb("wait-for-device")
    while sh("getprop sys.boot_completed").strip() != "1": time.sleep(2)
    time.sleep(25)
    print(adb("root").stdout, flush=True); time.sleep(4); adb("wait-for-device")
    sh("settings put global hide_error_dialogs 1; settings put system screen_off_timeout 2147483647; svc power stayon true; wm dismiss-keyguard")
    sh("cmd uimode night no")

def faces():
    where = f"/data/data/{PKG}/files/push-faces"
    owner = sh(f"stat -c %u:%g /data/data/{PKG}/files").strip()
    sh(f"mkdir -p {where}")
    for who, name in (("agent-luma", "luma"), ("user-ana", "ana"), ("user-long", "maria")):
        adb("push", f"{HERE}/{name}.png", f"{where}/{who}.png")
    print(sh(f"chown -R {owner} {where}; restorecon -R {where}; ls -la {where}"), flush=True)

ready()
for i, apk in enumerate(APKS):
    label = os.path.basename(apk).replace(".apk", "")
    adb("uninstall", PKG)
    print(label, adb("install", "-r", "-g", apk, timeout=400).stdout.strip(), flush=True)
    sh(f"am start -W -n $(cmd package resolve-activity --brief {PKG} | tail -n 1)")
    time.sleep(22)
    if i == 0: shot(f"{label}-0-app")
    sh("input keyevent HOME"); time.sleep(3)
    faces()
    for name, pushes in SETS.items():
        sh(f"am force-stop {PKG}"); time.sleep(3)
        adb("logcat", "-c")
        for n, p in enumerate(pushes):
            push(p); time.sleep(5 if n == 0 else 3)
            if n == len(pushes) - 1: shot(f"{label}-{name}-banner")
        time.sleep(4)
        for look in ("light", "dark"):
            sh(f"cmd uimode night {'yes' if look == 'dark' else 'no'}"); time.sleep(3)
            sh("cmd statusbar expand-notifications"); time.sleep(4)
            shot(f"{label}-{name}-shade-{look}")
            sh("cmd statusbar collapse"); time.sleep(2)
        open(f"{OUT}/{label}-{name}-dump.txt", "w").write(sh("dumpsys notification --noredact"))
        open(f"{OUT}/{label}-{name}-log.txt", "w").write(adb("logcat", "-d", "-v", "brief").stdout[-400000:])
    open(f"{OUT}/{label}-shortcuts.txt", "w").write(sh(f"dumpsys shortcut | grep -A400 {PKG} | head -300"))
