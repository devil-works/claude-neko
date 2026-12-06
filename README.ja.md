# claude-neko

[English](README.md) | 日本語

Claude Code を tmux で飼うための 2 つのプラグイン。

- **neko** — コンテキスト残量で表情が変わる猫。`claude` を起動すると下ペインに自動で現れ、作業中は動き、サブエージェントが走ると子猫が並ぶ
- **tree** — 左ペインのディレクトリツリー。`Enter` / 右クリックで選んだパスを Claude のプロンプトへ挿入、`y` で tmux バッファへコピー、`u` / Backspace で親ディレクトリへ移動

依存は tmux と python3（標準ライブラリのみ）。Linux / macOS / WSL で動く。tmux の中で `claude` を起動することが前提で、tmux が無い環境ではペインは開かない。

このプラグインは hook としてあなたの端末でスクリプトを実行する。何をして何をしないかは [SECURITY.ja.md](SECURITY.ja.md) にまとめてある。

## インストール

Claude Code 内で:

```
/plugin marketplace add devil-works/claude-neko
/plugin install neko@claude-neko
/plugin install tree@claude-neko
```

### バージョンを固定する

`main` の最新を追いたくない場合は、`~/.claude/settings.json` でタグを指定して登録する。以後の更新は自分でタグを上げるまで取り込まれない。

```json
{
  "extraKnownMarketplaces": {
    "claude-neko": {
      "source": {"source": "github", "repo": "devil-works/claude-neko", "ref": "v0.2.0"}
    }
  }
}
```

タグとコミットは作者の SSH 鍵で署名してある。`git verify-tag v0.2.0` で検証できる。

### statusLine の設定（neko に必要）

猫はステータスライン用スクリプト `cat.py` が書き出す状態ファイルを読む。statusLine はプラグインから登録できないため、`~/.claude/settings.json` に追加する。

```json
{
  "statusLine": {
    "type": "command",
    "command": "python3 ~/.claude/plugins/marketplaces/claude-neko/plugins/neko/cat.py",
    "padding": 0
  }
}
```

`cat.py` 自体はモデル名とカレントディレクトリを控えめに表示するだけ。

### tmux の外から起動する場合

`bin/claude-neko` を PATH に置くと、tmux セッションを作って `claude` を起動する。引数はそのまま `claude` に渡る。

```
ln -s ~/.claude/plugins/marketplaces/claude-neko/bin/claude-neko ~/.local/bin/claude-neko
claude-neko --resume
```

すでに tmux の中なら何もいらない。`claude` と打つだけでペインが揃う。

## 表示言語

猫とツリーの文言は日本語・英語・韓国語・中国語（簡体字）に対応している。次の順で最初に決まったものを使う。

1. 環境変数 `NEKO_LANG`（`ja` / `en` / `ko` / `zh`）
2. Claude Code の `~/.claude/settings.json` の `language`（`日本語`・`English`・`한국어`・`中文` など）
3. ロケール（`LC_ALL` / `LC_MESSAGES` / `LANG`）
4. どれにも当てはまらなければ英語

言語はペインを開いたときに決まる。変えたら Claude を再起動するか、ペインを開き直す。見出しの `context neko` と `token` は訳さない。

## 状態ファイル

`~/.claude/statusline/` に `state-<pane>.json` / `busy-<pane>.json` / `agents-<pane>.json` を書く。`<pane>` は Claude が動いている tmux ペインの id（`%5` なら `5`）で、同時に複数のセッションを開いても猫どうしが混ざらない。ペインごとのファイルはセッション終了時に消える。Claude が強制終了されて残ったファイルも、どれかのセッションが終わるときに、1 日以上更新のないものを消す。tmux の外では `state.json` などの共通の名前になる。環境変数 `NEKO_DIR` で場所を変えられる。

バーの `▒` は起動時点（システムプロンプトなど）で埋まっていた分、`█` はそれ以降の会話で増えた分。

その下の 2 本は Claude.ai サブスクの利用枠（5 時間枠と週枠）で、リセット時刻も出す。statusLine に渡される `rate_limits` をそのまま使うので、API キーで使っている場合や最初の応答の前は「未取得」、リセット時刻を過ぎて値が古くなったら「リセット済み」と出る。`/usage` にあるモデル別の週枠は statusLine に渡されないため表示できない。

## 開発

ローカルのクローンをマーケットプレイスとして登録すると、編集がそのまま反映される。

```
/plugin marketplace add ~/src/claude-neko
```

変更後は `/reload-plugins` か Claude を再起動する。

## ライセンス

MIT
