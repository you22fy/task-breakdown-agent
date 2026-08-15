

# Task Breakdown Agent

:::warning
このプロジェクトのソースコードは全てClaudeCodeにより作成しました。
:::

AIを活用してタスクを実行可能な単位に自動細分化するCLIツール。

抽象度の高いタスクを登録すると、Gemini APIが不足情報を質問で確認した上で、具体的なサブタスクに分解し、Markdownレポートを生成します。

## 必要環境

- Python 3.12以上
- [uv](https://docs.astral.sh/uv/) パッケージマネージャ
- Google Gemini API キー

## セットアップ

### 1. リポジトリのクローンと依存インストール

```bash
git clone <repository-url>
cd task-breakdown-agent
uv sync
```

### 2. API キーの設定

プロジェクトルートに `.env` ファイルを作成し、Gemini API キーを記述します。

```
GEMINI_API_KEY=your_api_key_here
```

API キーは [Google AI Studio](https://aistudio.google.com/apikey) から取得できます。

### 3. 動作確認

```bash
uv run task-breakdown --help
```

## コマンド一覧

| コマンド | 説明 |
|---------|------|
| `task-breakdown add` | タスクを登録し、対話型の細分化を実行する |
| `task-breakdown list` | 登録済みタスクの一覧を表示する |
| `task-breakdown show <ID>` | タスクの詳細とサブタスクを表示する |
| `task-breakdown breakdown <ID>` | タスクの細分化を実行（または再実行）する |
| `task-breakdown report <ID>` | Markdownレポートをターミナルに表示する |
| `task-breakdown delete <ID>` | タスクを削除する |

各コマンドの `<ID>` にはタスクIDの先頭数文字（プレフィクス）を指定できます。一意に特定できれば完全なIDを入力する必要はありません。

## 使い方

### タスクを登録する

```bash
uv run task-breakdown add
```

対話形式で以下の情報を入力します。

| 項目 | 説明 | 必須 |
|-----|------|------|
| タスク名 | タスクの名前 | 必須 |
| 説明 | 何をする必要があるかの説明 | 必須 |
| 期日 | 期限（自由形式。「2026-03-15」「来週金曜」など） | 任意 |
| ゴール | 何が達成されれば完了とするか | 任意 |

入力後、以下の処理が自動で実行されます。

1. **情報確認フェーズ** --- AIがタスクの内容を分析し、不足情報があれば質問します。各質問は2〜5択の選択肢として提示され、番号を選ぶか「その他」を選んで自由入力できます。最大3ラウンドまで質問が続きます。
2. **細分化フェーズ** --- 十分な情報が集まった時点で、タスクを実行可能なサブタスクに分解します。各サブタスクには見積時間と依存関係が付きます。
3. **レポート生成** --- 細分化結果をもとにMarkdownレポートを自動生成し、保存します。

### 実行例

```
$ uv run task-breakdown add
タスク名: Webアプリにユーザ認証機能を追加する
説明 (何をする必要があるか): ログインとサインアップ機能の実装
期日 (任意): 2026-03-01
ゴール (何が達成されれば完了か): ユーザが安全に登録・ログインできる

タスクを作成しました: 01KH3Z8BMX53KAX5E3W094GVWW

タスク 'Webアプリにユーザ認証機能を追加する' の細分化を開始します

追加情報が必要です (認証方式や技術スタックを明確にする必要があります)

質問 1: どの認証方式を採用しますか？
  1. メール/パスワード認証
  2. OAuth (Google/GitHub)
  3. 両方
  4. その他（自由入力）
選択 (1-4): 3
  → 両方

質問 2: バックエンドのフレームワークは何ですか？
  1. FastAPI
  2. Django
  3. Flask
  4. Express.js
  5. その他（自由入力）
選択 (1-6): 1
  → FastAPI

分析完了: 十分な情報が集まりました

概要: ユーザ認証システムをFastAPIで構築し、メール/パスワードとOAuthの両方に対応する

┌────┬──────────────────────────┬──────────────────────┬──────────┬──────┐
│ #  │ タイトル                 │ 説明                 │ 見積時間 │ 依存 │
├────┼──────────────────────────┼──────────────────────┼──────────┼──────┤
│ 1  │ DB スキーマ設計          │ usersテーブルの作成   │ 60分     │ -    │
│ 2  │ パスワードハッシュ実装    │ bcryptの導入と設定    │ 30分     │ #1   │
│ ...│ ...                      │ ...                  │ ...      │ ...  │
└────┴──────────────────────────┴──────────────────────┴──────────┴──────┘

合計見積時間: 12時間30分 (8サブタスク)

レポートを保存しました: /Users/you/.task_breakdown/reports/01KH3Z8BMX53KAX5E3W094GVWW.md
```

### タスク一覧を確認する

```bash
uv run task-breakdown list
```

登録済みタスクがテーブル形式で表示されます。IDは先頭8文字が表示されます。

### タスクの詳細を見る

```bash
uv run task-breakdown show 01KH3Z8B
```

タスクの全情報と、細分化済みの場合はサブタスク一覧が表示されます。

### 細分化を再実行する

```bash
uv run task-breakdown breakdown 01KH3Z8B
```

既に細分化済みのタスクでも、再度質問→細分化→レポート生成のフローを実行できます。

### レポートを表示する

```bash
uv run task-breakdown report 01KH3Z8B
```

生成済みのMarkdownレポートをターミナル上にレンダリング表示します。レポートファイルのパスも表示されるため、エディタで開くこともできます。

### タスクを削除する

```bash
uv run task-breakdown delete 01KH3Z8B
```

確認プロンプトの後、タスクと関連するレポートファイルが削除されます。

## データの保存場所

全データは `~/.task_breakdown/` ディレクトリに保存されます。

```
~/.task_breakdown/
├── tasks/          # タスクごとのJSONファイル（タスク情報・Q&A・サブタスク）
│   └── <ULID>.json
└── reports/        # 生成されたMarkdownレポート
    └── <ULID>.md
```

環境変数 `TASK_DATA_DIR` を設定すると、保存先ディレクトリを変更できます。

```bash
TASK_DATA_DIR=/path/to/data uv run task-breakdown list
```

## プロジェクト構成

```
src/task_breakdown_agent/
├── main.py                  # エントリーポイント
├── cli/
│   ├── app.py               # Typerアプリとコマンド登録
│   ├── task_commands.py      # 各コマンドの実装
│   └── interactive.py        # 対話型の質問表示・回答収集
├── models/
│   ├── task.py               # Task, SubTask モデル
│   ├── clarification.py      # 質問・回答セッション モデル
│   └── breakdown.py          # タスク細分化結果 モデル
├── services/
│   ├── task_service.py       # タスクのCRUD操作
│   ├── breakdown_service.py  # 質問→細分化→レポートのオーケストレーション
│   └── report_service.py     # Markdownレポート生成
├── llm/
│   ├── client.py             # Gemini API クライアント
│   ├── prompts.py            # プロンプトテンプレート
│   └── schemas.py            # LLM応答のスキーマ定義
└── storage/
    └── json_store.py          # JSONファイル永続化
```

## 技術スタック

| ライブラリ | 用途 |
|-----------|------|
| [Typer](https://typer.tiangolo.com/) | CLIフレームワーク |
| [Rich](https://rich.readthedocs.io/) | ターミナル出力の装飾 |
| [google-genai](https://github.com/googleapis/python-genai) | Gemini API クライアント (gemini-2.5-flash) |
| [Pydantic](https://docs.pydantic.dev/) | データモデルとバリデーション |
| [python-ulid](https://github.com/mdomke/python-ulid) | 主キー生成 (ULID) |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | .env ファイルの読み込み |
