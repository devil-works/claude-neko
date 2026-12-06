# Security

[English](SECURITY.md) | 日本語

このプラグインはあなたの端末で hook としてシェルスクリプトと Python を実行します。
インストール前に何をするかを把握できるよう、挙動をすべて書いておきます。
コードは合計 700 行ほどなので、読んで確かめることを勧めます。

## 何をするか

| 対象 | 内容 |
|---|---|
| 実行するもの | `bash`、`python3`（標準ライブラリのみ）、`tmux` |
| 書き込む場所 | `~/.claude/statusline/` 配下の `state[-<pane>].json` / `busy[-<pane>].json` / `agents[-<pane>].json` / `.lock` のみ（`<pane>` は tmux ペイン id。セッション終了時に自分のペインの分と、1 日以上更新のない取り残しを削除する）（`NEKO_DIR` で変更可） |
| tmux 操作 | 自分のウィンドウへのペイン作成・削除、`send-keys` によるプロンプトへのパス挿入、`set-buffer` |
| 読む場所 | tree は表示しているディレクトリ（起点、または `u` で登った親）のファイル名のみ。ファイル内容は読まない。表示言語を決めるため `~/.claude/settings.json`（`CLAUDE_CONFIG_DIR` があればその下）の `language` の値だけを読む |

## 何をしないか

- ネットワークアクセスをしない（`urllib` / `requests` / `curl` などは一切使わない）
- `sudo` や権限昇格をしない
- hook は標準出力に何も書かない。Claude の文脈にテキストを注入する経路を持たない
- `~/.claude/statusline/` 以外のファイルを書き換えない。設定ファイルには触れない
- 外部パッケージをインストールしない。依存は `tmux` と `python3` だけ

`statusLine` 用の `cat.py` は Claude Code が渡す JSON を読み、モデル名とカレントディレクトリを画面下に表示します。猫ペイン用に、そのうちコンテキスト使用率・モデル名・セッション ID・サブスクの利用枠（使用率とリセット時刻）だけを状態ファイルへ書き出します。

## 改ざん対策

- リリースはタグで行い、タグとコミットは作者の SSH 鍵で署名しています
- `main` ブランチは force-push と削除を禁止し、署名付きコミットのみ受け付けます
- インストール時はタグで固定することを勧めます（[README.ja.md](README.ja.md) の「バージョンを固定する」を参照）

署名の検証:

```
git clone https://github.com/devil-works/claude-neko
cd claude-neko
git verify-tag v0.2.0
```

作者の署名鍵は GitHub アカウント devil-works に SSH signing key として登録しており、GitHub 上のコミットとタグには Verified バッジが付きます。

## 報告

問題を見つけたら GitHub の Issue か Security Advisory で知らせてください。
