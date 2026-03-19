"""Azure OpenAI TTS クライアント。

gpt-4o-mini-tts APIを使った音声合成を行う。
指数バックオフ付きリトライロジックを含む。
"""

import time
from pathlib import Path

from openai import AzureOpenAI, APIError, APITimeoutError, RateLimitError
import azure.cognitiveservices.speech as speechsdk

from utils.config import get_tts_config, get_azure_speech_config

# リトライ設定
_MAX_RETRIES = 3
_BASE_DELAY_SECONDS = 1.0

# 音声スタイル指示（gpt-4o-mini-tts の instructions パラメータ用）
_DEFAULT_VOICE_INSTRUCTIONS = (
    "落ち着いた、聞き取りやすいプレゼンテーション口調で読み上げてください。"
    "自然な抑揚とペースで、聞き手が理解しやすいように話してください。"
)


def _create_tts_client() -> tuple[AzureOpenAI, str]:
    """TTS用のAzureOpenAIクライアントとデプロイ名を生成する。

    Returns:
        (AzureOpenAIクライアント, デプロイ名) のタプル。
    """
    config = get_tts_config()
    client = AzureOpenAI(
        api_key=config["api_key"],
        azure_endpoint=config["azure_endpoint"],
        api_version=config["api_version"],
    )
    return client, config["tts_deployment"]


def _synthesize_speech_openai(
    text: str,
    output_path: Path,
    voice: str,
    speed: float,
) -> Path:
    """旧来のOpenAI TTS (gpt-4o-mini-tts 等) を使って合成するバックエンド関数"""
    client, deployment = _create_tts_client()
    last_error: Exception | None = None

    for attempt in range(_MAX_RETRIES):
        try:
            response = client.audio.speech.create(
                model=deployment,
                voice=voice,
                input=text,
                speed=speed,
            )
            # レスポンスをファイルに書き込み
            output_path.parent.mkdir(parents=True, exist_ok=True)
            response.write_to_file(output_path)
            return output_path

        except (RateLimitError, APITimeoutError, APIError) as e:
            last_error = e
            if attempt < _MAX_RETRIES - 1:
                delay = _BASE_DELAY_SECONDS * (2 ** attempt)
                time.sleep(delay)
            continue

    raise RuntimeError(f"OpenAI TTS API呼び出しが{_MAX_RETRIES}回失敗しました: {last_error}")


def _synthesize_speech_azure_native(
    text: str,
    output_path: Path,
    voice: str,
) -> Path:
    """Azure AI Speech (Native TTS) を使って高品質な日本語音声を合成するバックエンド関数"""
    config = get_azure_speech_config()
    
    # 接続設定
    speech_config = speechsdk.SpeechConfig(
        subscription=config["speech_key"],
        region=config["speech_region"]
    )
    
    # 出力ファイル設定 (MP3)
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
    )
    
    # 音声キャラクタの設定
    speech_config.speech_synthesis_voice_name = voice
    
    # 出力先ディレクトリの確保
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # オーディオ設定としてファイル出力を指定
    audio_config = speechsdk.audio.AudioOutputConfig(filename=str(output_path))
    
    # シンセサイザーの生成
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config, 
        audio_config=audio_config
    )
    
    # 合成の実行
    result = synthesizer.speak_text_async(text).get()
    
    # 結果の判定
    if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
        return output_path
    elif result.reason == speechsdk.ResultReason.Canceled:
        cancellation_details = result.properties.get(speechsdk.PropertyId.SpeechServiceResponse_JsonErrorDetails)
        raise RuntimeError(f"Azure Speech 読み上げキャンセル: {cancellation_details}")
    else:
        raise RuntimeError(f"Azure Speech 読み上げ失敗: {result.reason}")


def synthesize_speech(
    text: str,
    output_path: Path,
    voice: str = "ja-JP-KeitaNeural",
    speed: float = 1.1,
    instructions: str = _DEFAULT_VOICE_INSTRUCTIONS,
) -> Path:
    """テキストを音声に変換しMP3ファイルとして保存する。

    voiceパラメーターの値（先頭が 'ja-JP-' 等のロケール指定か否か）によって、
    自動的に OpenAI TTS と Azure AI Speech (Native) を切り替えるラッパー関数。

    Args:
        text: 読み上げ対象テキスト。
        output_path: 出力先ファイルパス（.mp3）。
        voice: 使用する音声。'onyx' 等の場合はOpenAI、'ja-JP-KeitaNeural' 等の場合はAzure Speechを使用。
        speed: 音声の再生速度（OpenAI TTSのみ有効）。
        instructions: 音声スタイルの自然言語指示（現在は不使用）。

    Returns:
        保存された音声ファイルのパス。
    """
    if voice.startswith("ja-JP-") or voice.startswith("en-US-"):
        # Azure native speech SDK を使用
        return _synthesize_speech_azure_native(
            text=text,
            output_path=output_path,
            voice=voice
        )
    else:
        # 従来の OpenAI TTS を使用
        return _synthesize_speech_openai(
            text=text,
            output_path=output_path,
            voice=voice,
            speed=speed
        )
