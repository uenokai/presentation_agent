# 音声エージェント: 多言語対応およびポータビリティ向上

## 1. 音声生成の多言語対応 [NEW]
- [x] 音声（ボイス）設定の外部化実装
    - [x] `.env` に `PRESENTATION_VOICE` を追加
    - [x] `src/utils/config.py` でボイス設定（`get_presentation_config`）を実装
    - [x] `src/audio_agent/models/state.py` の `AudioAgentState` に `voice` を追加
    - [x] `src/audio_agent/cli.py` に `--voice` 引数を追加
    - [x] `src/audio_agent/nodes/generate_audio_node.py` で `state.voice` を使用
- [x] 動作検証（英語ボイスでの生成確認）

## 2. Docker化およびポータビリティ向上
Docker環境（Linuxベース）でも動作するようにし、開発環境に依存せず実行可能にすることを目的とします。

### ステップ 2.1: 音声生成コンテナの構築
- [x] `Dockerfile` の作成 (Python 3.10-slim等)
- [x] `docker-compose.yml` の作成 (ボリュームマウントの設定)
- [x] `.dockerignore` の作成 (不要なファイルの除外)
- [x] コンテナ内での音声生成動作確認 (`src/main.py` の実行)

### ステップ 2.2: ハイブリッド実行環境の整備
- [x] ホスト(Windows)とコンテナ(Linux)のパス差異の吸収ロジック確認
- [x] ホスト側でのプレゼン実行手順の文書化 (README.md 更新)

| 機能 | 実行環境 | 理由 |
| :--- | :---: | :--- |
| **音声生成 (audio_agent)** | **Docker** | API連携とファイル生成はOS非依存。環境分離のメリット大。 |
| **ファイル管理 (docs/output)** | **共有** | ボリュームマウントによりホストと同期。 |
| **プレゼン実行 (pywin32)** | **Host (Win)**| Windows APIおよびPowerPoint実体が必須のため。 |
| **音声再生 (pygame)** | **Host (Win)**| コンテナ内には音声デバイスがないためホスト側で実行。 |

---

## 3. プレゼンテーションの仕上げ [NEW]
- [x] 音声ファイルの生成
    - [x] `docs/draft.md` を入力として `src/main.py` を実行
    - [x] `output/audio` にスライドごとの音声ファイルが生成されることを確認
- [x] プレゼンテーションの動作確認
    - [x] `src/audio_agent/tools/auto_presentation.py` を実行
    - [x] スライドと音声の同期を確認
- [x] 英語版への対応 [NEW]
    - [x] 音声生成の多言語対応（`--voice`, `--output-dir` 引数の追加）
    - [x] 英語版音声の生成
    - [x] 英語版プレゼンの動作確認
- [x] ファイル整理 (JA/EN 分離) [NEW]
    - [x] `docs/ja`, `docs/en` への移動
    - [x] `output/audio/ja`, `output/audio/en` への移動

## 開発状況
- [x] 音声生成とプレゼン実行の基本動作確認（日本語）
- [x] 多言語対応・英語版仕上げ
- [x] JA/EN のディレクトリ分離・整理
- [x] Docker化の要件定義・タスク詳細化
- [x] Docker基盤（Dockerfile/compose）の作成
- [x] コンテナ内動作検証 (環境用意・手順化完了)
