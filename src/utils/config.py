"""環境変数の読み込みと設定管理。

起動時に必須環境変数の存在を検証し、不足時は明確なエラーを通知する。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# プロジェクトルートの .env を読み込み
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(_PROJECT_ROOT / ".env")

# 必須環境変数の定義
_REQUIRED_ENV_VARS = [
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_CHAT_DEPLOYMENT",
    "AZURE_OPENAI_API_VERSION",
]


def _validate_env_vars() -> None:
    """必須環境変数の存在を検証する。

    Raises:
        EnvironmentError: 必須環境変数が未設定の場合。
    """
    missing = [var for var in _REQUIRED_ENV_VARS if not os.getenv(var)]
    if missing:
        raise EnvironmentError(
            f"必須環境変数が未設定です: {', '.join(missing)}\n"
            f".env ファイルを確認してください（参考: .env.example）"
        )


def get_azure_openai_config() -> dict[str, str]:
    """Azure OpenAI の接続設定を取得する。

    Returns:
        APIキー、エンドポイント、デプロイ名、APIバージョンを含む辞書。

    Raises:
        EnvironmentError: 必須環境変数が未設定の場合。
    """
    _validate_env_vars()
    return {
        "api_key": os.environ["AZURE_OPENAI_API_KEY"],
        "azure_endpoint": os.environ["AZURE_OPENAI_ENDPOINT"],
        "azure_deployment": os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT"],
        "api_version": os.environ["AZURE_OPENAI_API_VERSION"],
    }


def get_tts_config() -> dict[str, str]:
    """Azure OpenAI TTS の接続設定を取得する。

    Returns:
        APIキー、エンドポイント、TTSデプロイ名、APIバージョンを含む辞書。

    Raises:
        EnvironmentError: 必須環境変数が未設定の場合。
    """
    _validate_env_vars()
    tts_deployment = os.getenv("AZURE_OPENAI_TTS_DEPLOYMENT", "")
    if not tts_deployment:
        raise EnvironmentError(
            "TTS用環境変数 AZURE_OPENAI_TTS_DEPLOYMENT が未設定です。\n"
            ".env ファイルを確認してください（参考: .env.example）"
        )
    return {
        "api_key": os.getenv("AZURE_OPENAI_TTS_API_KEY") or os.environ["AZURE_OPENAI_API_KEY"],
        "azure_endpoint": os.getenv("AZURE_OPENAI_TTS_ENDPOINT") or os.environ["AZURE_OPENAI_ENDPOINT"],
        "tts_deployment": tts_deployment,
        "api_version": os.environ["AZURE_OPENAI_API_VERSION"],
    }


def get_azure_speech_config() -> dict[str, str]:
    """Azure AI Speech (Native TTS) の接続設定を取得する。

    Returns:
        Speech Serviceのキーとリージョンを含む辞書。

    Raises:
        EnvironmentError: 必須環境変数が未設定の場合。
    """
    _validate_env_vars()  # 基本設定の存在チェック
    
    speech_key = os.getenv("AZURE_SPEECH_KEY", "")
    speech_region = os.getenv("AZURE_SPEECH_REGION", "japaneast")
    
    if not speech_key:
        raise EnvironmentError(
            "Azure AI Speech 用の環境変数 AZURE_SPEECH_KEY が未設定です。\n"
            ".env ファイルを確認してください"
        )
        
    return {
        "speech_key": speech_key,
        "speech_region": speech_region,
    }


def get_presentation_config() -> dict[str, str]:
    """プレゼンテーション全般の設定を取得する。

    Returns:
        デフォルトボイス等を含む辞書。
    """
    return {
        "default_voice": os.getenv("PRESENTATION_VOICE", "ja-JP-KeitaNeural"),
    }
