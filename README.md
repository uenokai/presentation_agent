# Presentation Agent (読み上げ音声＆自動プレゼン)

ユーザーが用意した原稿テキスト（Markdown）からスライドごとの読み上げ音声を自動生成し、PowerPointスライドショーと同期して自動再生を行うシステムです。

## 主な機能

1. **音声自動生成**: `docs/{ja,en}/draft.md` を解析し、スライドごとに分割された音声ファイル（MP3）を `output/audio/{ja,en}/` 配下に生成します。
2. **自動プレゼンテーション**: 生成した音声と指定のPowerPointファイル（`.pptx`）を連携させ、全画面スライドショーとして自動再生します。日本語・英語の両方に対応しています。

---

## 1. セットアップ（初回のみ）

### 1.1 仮想環境と依存ライブラリのインストール
本システムは Python 3.10 以上と、Windows環境(PowerPointインストール済)を前提としています。

```powershell
# 仮想環境の作成と有効化
python -m venv .venv
.venv\Scripts\activate

# 依存パッケージのインストール
pip install -r requirements.txt
```

### 1.2 環境変数の設定
プロジェクトルートの `.env` ファイルに、以下の接続情報を設定してください（`.env.example` を参考）。

```env
# Azure OpenAI（チャットモデル・OpenAI TTS使用時に必要）
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o-mini
AZURE_OPENAI_TTS_DEPLOYMENT=gpt-4o-mini-tts
AZURE_OPENAI_API_VERSION=2025-01-01-preview

# Azure AI Speech（高品質ネイティブ日本語TTS用・推奨）
AZURE_SPEECH_KEY=your_speech_key
AZURE_SPEECH_REGION=japaneast
```

---

## 2. 実行手順（運用フロー）

本システムは、**「音声生成は Docker」「プレゼン実行はホスト（Windows）」**で行うハイブリッド構成を推奨しています。

> [!NOTE]
> **環境の表記について**
> *   `[Host]`: ユーザー様の PC 上にある **「手順 1.1 で作成した仮想環境（`.venv`）」** を指します。
> *   `[Docker]`: **Docker コンテナ内** の環境を指します。

### ステップ 1：入力ファイルの準備 [Host]
言語ごとにフォルダを分けて管理します。
*   **日本語版**: `docs/ja/presentation.pptx`, `docs/ja/draft.md`
*   **英語版**: `docs/en/presentation_en.pptx`, `docs/en/draft_en.md`

> [!IMPORTANT]
> `draft.md` の見出し数と PowerPoint のスライド数は必ず一致させてください。

### ステップ 2：音声の生成 [Docker 推奨]
[Docker Desktop](https://www.docker.com/products/docker-desktop/) を起動した状態で実行してください。

```powershell
# 日本語版
docker compose run --rm audio-agent --draft docs/ja/draft.md --output-dir output/audio/ja

# 英語版
docker compose run --rm audio-agent --draft docs/en/draft_en.md --voice en-US-AvaMultilingualNeural --output-dir output/audio/en
```

### ステップ 3：プレゼンテーションの自動再生 [Host]
ホスト側の仮想環境（`.venv`）を有効化した状態で実行してください。

```powershell
# 日本語版
python src/audio_agent/tools/auto_presentation.py --pptx docs/ja/presentation.pptx --audio-dir output/audio/ja

# 英語版
python src/audio_agent/tools/auto_presentation.py --pptx docs/en/presentation_en.pptx --audio-dir output/audio/en
```

---

## 3. 代替手段：Docker を使用しない場合

Docker を使用せず、すべてホスト側の仮想環境で実行することも可能です。

### 音声の生成 (Host)
```powershell
# 日本語版
python src/main.py --draft docs/ja/draft.md --output-dir output/audio/ja

# 英語版
python src/main.py --draft docs/en/draft_en.md --voice en-US-AvaMultilingualNeural --output-dir output/audio/en
```

---

## 4. カスタマイズと設定変更

### 声質を変更したい場合
音声の設定は `src/utils/tts_client.py` 内の `synthesize_speech` 関数のデフォルト引数で定義されています。

```python
def synthesize_speech(
    text: str,
    output_path: Path,
    voice: str = "ja-JP-KeitaNeural",  # 声質（下記参照）
    speed: float = 1.1,                # 再生速度（OpenAI TTSのみ有効）
    ...
) -> Path:
```

#### 利用可能な声質
| 声質名 | エンジン | 特徴 |
|---|---|---|
| `ja-JP-KeitaNeural` | Azure AI Speech | 標準的で聞きやすい日本語男性声（推奨） |
| `ja-JP-DaichiNeural` | Azure AI Speech | 低めで落ち着いた日本語男性声 |
| `ja-JP-NanamiNeural` | Azure AI Speech | 明るくハキハキした日本語女性声 |
| `ja-JP-AoiNeural` | Azure AI Speech | 落ち着いたニュースキャスター風の日本語女性声 |
| `onyx` | OpenAI TTS | 低めの英語ベース男性声 |
| `alloy` | OpenAI TTS | 中性的な英語ベース声 |

変更後、以下のコマンドで音声を再生成してください。
```powershell
$env:PYTHONPATH="src"; python src/audio_agent/cli.py --draft docs/draft.md
```

### PowerPointファイルを更新した場合の再同期手順
1. `presentation.pptx` を修正・保存する。
2. `draft.md` の見出しの数と順番を修正する。
3. 音声を再生成する。
   ```powershell
   $env:PYTHONPATH="src"; python src/audio_agent/cli.py --draft docs/draft.md
   ```
4. 自動プレゼンを実行して確認する。
   ```powershell
   $env:PYTHONPATH="src"; python src/audio_agent/tools/auto_presentation.py
   ```

---

## 5. トラブルシューティング

- **Q: `ModuleNotFoundError: No module named 'pygame'` と出る**
  - A: 仮想環境を有効化した状態で `pip install -r requirements.txt` を実行してください。フォルダ名を変更した場合は `.venv` を削除して再作成が必要です。

- **Q: `pip install` 時に `UnicodeDecodeError` が出る**
  - A: `requirements.txt` 内に日本語コメントが含まれている場合に発生します。英語コメントのみのファイルに置き換えてください。

- **Q: 読み間違いが発生する（例: NICを「ニック」と読む）**
  - A: `draft.md` の原稿側で「エヌアイシー」とカタカナで記述してください。

- **Q: Docker 実行時にエラーが出る**
  - A: `.env` ファイルがルートディレクトリに存在することを確認してください。また、`docker compose build` で最新の状態に更新して再試行してください。
