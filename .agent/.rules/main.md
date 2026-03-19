# PROJECT_RULES: Presentation Agent (音声読み上げ＆自動プレゼン)

> グローバルルール（ANTIGRAVITY_CORE_INSTRUCTION_V1）を前提とし、本ファイルは技術的制約に特化する。
> 競合が生じた場合はグローバルルールを優先する。

---

## 1. プロジェクト概要

- **目的**: ユーザーが用意した原稿（`docs/draft.md`）から音声を自動生成し、PowerPointスライドショーと同期して自動プレゼンテーションを行うエージェント

### 処理フロー

```mermaid
graph TD
    A["CLI起動 + draft.md 読み込み"] --> B["Phase 1: テキスト解析"]
    B --> C["Phase 3: 音声生成 (スライドごと)"]
    C --> D["Phase 4: PowerPointの自動同期再生"]
```

- **Phase 1（テキスト解析）**: `docs/draft.md` を読み込み、Markdownの見出しセクションごとにテキストを分割し、スライド別の読み上げ原稿を抽出する
- **Phase 3（音声生成）**: 各スライドの原稿を音声合成APIへ送信し、個別の音声ファイルとして生成する（出力: `output/audio/{ja,en}/N.mp3`。CLI引数 `--output-dir` で指定可能）
- **Phase 4（自動同期再生）**: `win32com` でPowerPointを開きスライドショーを自動開始し、`pygame` で音声を再生、完了後に次のスライドへ自動で進む（CLI引数 `--pptx`, `--audio-dir` で個別指定可能）

### 使用技術

| 技術 | 用途 |
|---|---|
| Python 3.10+ | メイン言語 |
| LangGraph | エージェントのワークフロー制御 |
| Azure AI Speech (`ja-JP-KeitaNeural` 等) | 高品質ネイティブ日本語音声合成 (推奨) |
| Azure OpenAI TTS (`gpt-4o-mini-tts` 等) | 英語ベース音声合成 (代替) |
| `pywin32` | PowerPointスライドショーの自動化 |
| `pygame` | Pythonからの音声ファイル同期再生 |
| `azure-cognitiveservices-speech` | Azure AI Speech SDK |

### 制約事項

- **PowerPoint環境必須**: Phase 4（自動プレゼン）の実行には、Windows + Microsoft PowerPoint が必要
- **入力データの対応**: `draft.md` の見出しの数（スライド数）と `.pptx` のスライド数が一致していることが前提
- **Azure AI Speech の日本語音声選択**: `ja-JP-KeitaNeural`（男性）, `ja-JP-NanamiNeural`（女性）等、多数の日本語ネイティブ音声が利用可能

---

## 2. ディレクトリ構成

```
project-root/
├── .agent/              # エージェント設定・ルール
│   └── .rules/
│       └── main.md      # 本ファイル（プロジェクトルール）
├── src/                 # ソースコード（全実装はここに配置）
│   ├── audio_agent/     # 音声エージェントのコアロジック
│   │   ├── nodes/       # LangGraphノード定義（解析・TTS生成）
│   │   ├── tools/       # PPTX連携（auto_presentation.py）
│   │   ├── models/      # ステート定義（TypedDict）
│   │   ├── graph.py     # LangGraphワークフロー
│   │   └── cli.py       # CLIエントリーポイント
│   ├── utils/           # 共通ユーティリティ
│   │   ├── config.py    # 環境変数の読み込みとバリデーション
│   │   └── tts_client.py # 音声合成クライアント（Azure AI Speech / OpenAI TTS 両対応）
│   └── main.py          # アプリケーション起動口
├── docs/                # タスク計画書・入力データ
│   ├── ja/              # 日本語版原稿・PPTX
│   ├── en/              # 英語版原稿・PPTX
│   ├── task.md          # タスクリスト
│   └── handoff.md       # 引き継ぎ資料
├── tests/               # テストコード
│   ├── audio_agent/     # 音声エージェントのテスト
│   └── utils/           # 共通ユーティリティのテスト
├── output/              # 生成物の出力先（音声ファイル等）
├── .env                 # 環境変数（Git管理外）
├── .env.example         # 環境変数テンプレート（Git管理対象）
├── requirements.txt     # 依存パッケージ
└── README.md            # プロジェクト説明・利用マニュアル
```

### ディレクトリルール

- `src/` 配下にのみ実装コードを配置する。ルート直下へのスクリプト配置は禁止
- `docs/` にはタスク管理ファイル・入力データのみ配置する
- `output/` は生成物の出力先とし、Git管理外とする
- 新規ディレクトリの追加時は、本ルールファイルの構成図も更新すること

---

## 3. Python コーディング規約

### 型ヒント（必須）

- 全ての関数の引数・戻り値に型ヒントを付与する
- `Any` の使用は禁止（グローバルルール準拠）
- コレクション型は `list[str]`, `dict[str, int]` 等のビルトインジェネリクスを使用する（Python 3.9+）
- `Optional[T]` よりも `T | None` を推奨する（Python 3.10+）
- 複雑な型は `TypeAlias` または `TypedDict` で明示的に定義する

### コードスタイル

- フォーマッター: **Ruff** を使用する
- リンター: **Ruff** を使用する
- docstring: Google スタイルを採用する
- インポート順序: 標準ライブラリ → サードパーティ → ローカルモジュール（Ruffで自動整理）

### エラーハンドリング

- LLM API呼び出しには必ずリトライロジックを実装する
- 例外は具体的な型でキャッチし、ログに呼び出しコンテキストを含める
- `except Exception` のような広範なキャッチは原則禁止

---

## 4. LangGraph / LangChain 規約

### LangGraph

- ステートは `TypedDict` で厳密に定義する
- ノード関数は単一責任とし、1ノード = 1処理を徹底する
- 条件分岐は `conditional_edges` で明示的に定義する
- グラフ定義と各ノードの実装ファイルは分離する

### LangChain

- LLMモデル名・パラメータは環境変数または設定ファイルで管理する

### モデル設定

- LLMプロバイダー・モデル名・APIキーは `.env` で管理する
- `.env.example` に必要な環境変数の一覧とコメントを記載する

---

## 5. 音声合成 (TTS) 規約

- **推奨エンジン**: Azure AI Speech（ネイティブ日本語対応、声質安定）
- **フォールバック**: Azure OpenAI TTS（gpt-4o-mini-tts 等、英語向け）
- `tts_client.py` 内で `voice` パラメータにより自動的にエンジンが切り替わる
  - `ja-JP-*` → Azure AI Speech
  - `onyx` 等 → Azure OpenAI TTS
- 音声ファイル出力: `output/audio/{ja,en}/N.mp3`（スライド番号と対応。`AudioAgentState.output_dir` により動的に変更可能）

---

## 6. テスト規約

- テストフレームワーク: **pytest** を使用する
- テストファイル命名: `test_<対象モジュール名>.py`
- テストファイルは `tests/` 配下に配置する

---

## 7. 依存パッケージ管理

- `requirements.txt` で管理する
- 新規パッケージの導入時は以下を確認すること:
  1. **導入理由**: なぜ必要か、標準ライブラリで代替できないか
  2. **メンテナンス状況**: 直近の更新頻度・GitHubスター数
  3. **セキュリティ**: 既知の脆弱性がないか
  4. **ライセンス**: プロジェクトとの互換性
- 提案時は上記を添えてユーザーに確認を取ること

---

## 8. セキュリティ

- APIキー・シークレットは `.env` に格納し、コードにハードコーディングしない
- `.gitignore` に `.env`, `output/`, `__pycache__/` を必ず含める

---

## 9. ドキュメント規約

- `docs/` 内のドキュメントは Markdown で記述する
- 設計変更時は関連ドキュメントも同時に更新する
- README.md にはセットアップ手順・使用方法・アーキテクチャ概要を記載する
