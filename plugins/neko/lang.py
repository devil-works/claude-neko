# 表示言語の決定 (ja / en / ko / zh)。neko と tree は別々に入れられるので、同じ内容を両方に置く
# 優先順: 環境変数 NEKO_LANG > Claude Code の settings.json の language > ロケール > en
import json, os

LANGS = ("ja", "en", "ko", "zh")
_WORDS = (
    ("ja", ("日本", "japan")),
    ("ko", ("한국", "韓国", "korean")),
    ("zh", ("中文", "中国", "汉", "漢", "chinese")),
    ("en", ("english", "英語")),
)

def normalize(value):
    """'ja_JP.UTF-8' や '日本語'、'Korean' などを言語コードにする。分からなければ None"""
    s = str(value or "").strip().lower().replace("_", "-")
    if s[:2] in LANGS and (len(s) == 2 or s[2] in "-."):
        return s[:2]
    for code, words in _WORDS:
        if any(w in s for w in words):
            return code
    return None

def _claude_language():
    # settings.json は language の値だけを読み、それ以外には触れない
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    try:
        with open(os.path.join(base, "settings.json")) as f:
            return json.load(f).get("language")
    except Exception:
        return None

def detect():
    for value in (os.environ.get("NEKO_LANG"), _claude_language(),
                  os.environ.get("LC_ALL"), os.environ.get("LC_MESSAGES"), os.environ.get("LANG")):
        code = normalize(value)
        if code:
            return code
    return "en"
