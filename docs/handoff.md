# 引き継ぎ資料: 読み上げ音声生成＆自動プレゼン実行エージェント

> **最終更新**: 2026-03-17
> **状況**: 日本語版(JA)・英語版(EN)の並行管理に対応。ディレクトリ構成を分離し、CLI引数による動的な出力先指定・ボイス選択を実装済み。

---

## 1. プロジェクト概要

ユーザーが入力した台本ファイル（`docs/draft.md`）を解析し、スライド単位の音声ファイル（MP3）を自動生成する。
さらに、手元のPowerPointファイル（`.pptx`）と音声を同期させ、自動でプレゼンテーションを実行する。

### 🚨 開発時の厳格なルール (タスク同期)
AIエージェントがタスクを進行・完了する際は、必ず **実ファイルである `docs/task.md` を直接編集して状態を同期すること** を義務付ける。内部のアーティファクトのみを更新し、実ファイルを放置することは重大な違反とする。

## 2. システム構成・動作フロー

### 2.1 音声合成エンジン（デュアル対応）

`tts_client.py` 内で `voice` パラメータの値に応じて自動的にエンジンが選択される。

| エンジン | 条件 | 特徴 | 代表的な声 |
|---|---|---|---|
| **Azure AI Speech** (推奨) | `ja-JP-*` を指定 | ネイティブ日本語、声質安定、ブレなし | `ja-JP-KeitaNeural` (男), `ja-JP-NanamiNeural` (女) |
| **Azure OpenAI TTS** | `onyx` 等を指定 | 英語ベースで感情豊か、文脈で声がブレる | `onyx`, `alloy`, `nova` 等 |

### 2.2 ディレクトリ構成

```
project-root/
├── src/
│   ├── audio_agent/             # 音声・プレゼンエージェントのコアロジック
│   │   ├── nodes/               # 解析ノード, TTS生成ノード
│   │   ├── tools/               # PPTX連携 (auto_presentation.py)
│   │   ├── models/              # ステート定義
│   │   ├── graph.py             # LangGraph ワークフロー
│   │   └── cli.py               # CLIエントリー
│   ├── utils/                   # 共通ユーティリティ
│   │   ├── config.py            # 環境変数ロード・バリデーション
│   │   └── tts_client.py        # 音声合成クライアント（デュアルエンジン）
│   └── main.py                  # アプリケーション起動口
├── README.md                    # 実運用向けユーザーマニュアル
├── docs/
│   ├── ja/                      # 日本語用データ (draft.md, presentation.pptx)
│   ├── en/                      # 英語用データ (draft_en.md, presentation_en.pptx)
│   ├── task.md                  # タスクリスト
│   └── handoff.md               # 本ファイル
├── tests/                       # テストコード
├── output/audio/
│   ├── ja/                      # 日本語音声ファイル
│   └── en/                      # 英語音声ファイル
└── requirements.txt             # 依存パッケージ
```

### 2.3 現在の決定事項
- **音声生成エンジン**: Azure AI Speech（`ja-JP-KeitaNeural`）をデフォルト使用。OpenAI TTS（`gpt-4o-mini-tts`）も `voice` パラメータの変更のみで切替可能。
- **音声ファイル出力**: `draft.md` の見出し単位（スライド単位）で分割し、`1.mp3`, `2.mp3`… として生成。
- **自動プレゼン**: `pywin32` でPowerPointを制御し、`pygame` で音声を再生。発表者ビューは無効化し、全画面スライドショーで表示。

### 2.4 環境変数（`.env`）

| 変数名 | 用途 |
|---|---|
| `AZURE_OPENAI_API_KEY` | Azure OpenAI 認証キー |
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI エンドポイント |
| `AZURE_OPENAI_CHAT_DEPLOYMENT` | チャットモデルのデプロイ名 |
| `AZURE_OPENAI_TTS_DEPLOYMENT` | OpenAI TTS モデルのデプロイ名 |
| `AZURE_OPENAI_API_VERSION` | APIバージョン |
| `AZURE_SPEECH_KEY` | Azure AI Speech 認証キー |
| `AZURE_SPEECH_REGION` | Azure AI Speech リージョン（例: `japaneast`） |
