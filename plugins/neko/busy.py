#!/usr/bin/env python3
# Claude Code の hook から呼ばれ、猫ペイン用に稼働状態と並列エージェント数を書き出す
# 使い方: busy.py prompt|busy|idle|wait|end|agent_start|agent_stop  (stdin に hook の JSON)
# 子猫 (agents.json) は agent_stop と end でしか消さない。idle/prompt で消すとバックグラウンド実行中の子猫が消えてしまう
import fcntl, json, os, re, sys, time

cmd = sys.argv[1] if len(sys.argv) > 1 else "idle"
try:
    d = json.load(sys.stdin)
except Exception:
    d = {}
D = os.environ.get("NEKO_DIR") or os.path.expanduser("~/.claude/statusline")
os.makedirs(D, exist_ok=True)
# cat.py と同じく tmux ペインごとにファイルを分ける (tmux 外なら共通の名前)
PANE = os.environ.get("TMUX_PANE", "").lstrip("%")
SUF = "-" + PANE if PANE else ""
BUSY, AGENTS = D + "/busy%s.json" % SUF, D + "/agents%s.json" % SUF

def write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, path)

STALE = 86400   # これより長く更新のない状態ファイルは取り残しとみなす
STALE_RE = re.compile(r"^(state|busy|agents)(-\d+)?\.json(\.tmp)?$")

def sweep():
    """Claude が強制終了されて SessionEnd が来なかったペインのファイルを消す"""
    now = time.time()
    for n in os.listdir(D):
        f = os.path.join(D, n)
        try:
            if STALE_RE.match(n) and now - os.path.getmtime(f) > STALE:
                os.remove(f)
        except OSError:
            pass

def load(path):
    try:
        return json.load(open(path))
    except Exception:
        return {}

with open(D + "/.lock", "w") as lk:
    fcntl.flock(lk, fcntl.LOCK_EX)
    if cmd in ("prompt", "busy", "idle", "wait", "end"):
        state = "busy" if cmd == "prompt" else ("idle" if cmd == "end" else cmd)
        write(BUSY, {"state": state, "ts": time.time(), "session_id": d.get("session_id", "")})
        if cmd == "end":
            write(AGENTS, {"agents": {}})
            # ペインごとのファイルは閉じたら不要なので消す (tmux 外の共通ファイルは残す)
            if SUF:
                for f in (D + "/state%s.json" % SUF, BUSY, AGENTS):
                    try:
                        os.remove(f)
                    except OSError:
                        pass
            sweep()
    elif cmd == "agent_start":
        a = load(AGENTS).get("agents", {})
        aid = str(d.get("agent_id") or d.get("agentId") or ("anon-%d" % int(time.time() * 1000)))
        a[aid] = {"type": d.get("agent_type") or d.get("agentType") or "", "ts": time.time()}
        write(AGENTS, {"agents": a})
    elif cmd == "agent_stop":
        a = load(AGENTS).get("agents", {})
        aid = str(d.get("agent_id") or d.get("agentId") or "")
        # 内部エージェント (SubagentStart なし・agent_type 空) の Stop も届くので、知らない id は無視する
        a.pop(aid, None)
        write(AGENTS, {"agents": a})
