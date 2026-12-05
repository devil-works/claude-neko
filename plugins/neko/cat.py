#!/usr/bin/env python3
# コンテキスト残量で表情が変わる猫ステータスライン
import json, sys, os, time

try:
    d = json.load(sys.stdin)
except Exception:
    d = {}

cw = d.get("context_window") or {}
used = cw.get("used_percentage")
if used is None:
    cu = cw.get("current_usage") or {}
    size = cw.get("context_window_size") or 0
    tot = sum(cu.get(k, 0) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    used = (tot * 100.0 / size) if size else 0.0
used = max(0.0, min(100.0, float(used)))
size = cw.get("context_window_size") or 0

# tmux ペインの猫 (neko.py) 用に状態を書き出す
try:
    D = os.environ.get("NEKO_DIR") or os.path.expanduser("~/.claude/statusline")
    os.makedirs(D, exist_ok=True)
    # 同時に動く複数セッションが混ざらないよう、tmux ペインごとにファイルを分ける
    pane = os.environ.get("TMUX_PANE", "").lstrip("%")
    st = D + ("/state-%s.json" % pane if pane else "/state.json")
    sid = d.get("session_id") or ""
    # 起動時の使用率 (システムプロンプト分) を同一セッションの間だけ保持する。
    # 最初の応答前は used が 0 なので、0 より大きい値が来た最初の時点を起動時とみなす
    try:
        prev = json.load(open(st))
        base = (prev.get("base") or 0) if prev.get("session_id") == sid else 0
    except Exception:
        base = 0
    base = base or used
    tmp = st + ".tmp"
    with open(tmp, "w") as f:
        json.dump({"used": used, "base": min(base, used), "size": size,
                   "model": (d.get("model") or {}).get("display_name") or "",
                   "session_id": sid,
                   # サブスクの利用枠 (5 時間・7 日)。サブスク以外や最初の応答前は無いので空のまま
                   "rate": {k: v for k, v in (d.get("rate_limits") or {}).items()
                            if k in ("five_hour", "seven_day") and isinstance(v, dict)},
                   "ts": time.time()}, f)
    os.replace(tmp, st)
except Exception:
    pass

model = (d.get("model") or {}).get("display_name") or ""
cwd = (d.get("workspace") or {}).get("current_dir") or d.get("cwd") or ""
cwd = cwd.replace(os.path.expanduser("~"), "~")
# 表示は控えめに (猫は neko.py 側)
sys.stdout.write("\033[38;5;245m%s  %s\033[0m" % (model, cwd))
