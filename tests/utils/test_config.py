"""環境変数バリデーションのテスト。"""

import os
from unittest.mock import patch

import pytest

from src.utils.config import get_azure_openai_config, get_tts_config


class TestGetAzureOpenaiConfig:
    """get_azure_openai_config のテストケース。"""

    @patch.dict(os.environ, {
        "AZURE_OPENAI_API_KEY": "test-key",
        "AZURE_OPENAI_ENDPOINT": "https://test.openai.azure.com/",
        "AZURE_OPENAI_CHAT_DEPLOYMENT": "gpt-4o-mini",
        "AZURE_OPENAI_API_VERSION": "2025-01-01-preview",
    })
    def test_全必須変数が設定済みの場合に正常に返る(self) -> None:
        """全必須変数が設定されていれば辞書が正しく返る。"""
        config = get_azure_openai_config()
        assert config["api_key"] == "test-key"
        assert config["azure_endpoint"] == "https://test.openai.azure.com/"
        assert config["azure_deployment"] == "gpt-4o-mini"
        assert config["api_version"] == "2025-01-01-preview"

    @patch.dict(os.environ, {
        "AZURE_OPENAI_ENDPOINT": "https://test.openai.azure.com/",
        "AZURE_OPENAI_CHAT_DEPLOYMENT": "gpt-4o-mini",
        "AZURE_OPENAI_API_VERSION": "2025-01-01-preview",
    }, clear=True)
    def test_APIキーが未設定の場合にエラーが発生する(self) -> None:
        """AZURE_OPENAI_API_KEY が欠落している場合にEnvironmentErrorが発生。"""
        with pytest.raises(EnvironmentError, match="AZURE_OPENAI_API_KEY"):
            get_azure_openai_config()

    @patch.dict(os.environ, {}, clear=True)
    def test_全変数が未設定の場合にエラーメッセージに全変数名が含まれる(
        self,
    ) -> None:
        """全変数が欠落している場合、エラーに全変数名が列挙される。"""
        with pytest.raises(EnvironmentError) as exc_info:
            get_azure_openai_config()
        error_msg = str(exc_info.value)
        assert "AZURE_OPENAI_API_KEY" in error_msg
        assert "AZURE_OPENAI_ENDPOINT" in error_msg
        assert ".env.example" in error_msg


class TestGetTtsConfig:
    """get_tts_config のテストケース。"""

    @patch.dict(os.environ, {
        "AZURE_OPENAI_API_KEY": "test-key",
        "AZURE_OPENAI_ENDPOINT": "https://test.openai.azure.com/",
        "AZURE_OPENAI_CHAT_DEPLOYMENT": "gpt-4o-mini",
        "AZURE_OPENAI_API_VERSION": "2025-01-01-preview",
        "AZURE_OPENAI_TTS_DEPLOYMENT": "gpt-4o-mini-tts",
    })
    def test_TTS設定が正常に返る(self) -> None:
        """TTS用デプロイ名を含む設定が正しく返る。"""
        config = get_tts_config()
        assert config["tts_deployment"] == "gpt-4o-mini-tts"
        assert config["api_key"] == "test-key"

    @patch.dict(os.environ, {
        "AZURE_OPENAI_API_KEY": "test-key",
        "AZURE_OPENAI_ENDPOINT": "https://test.openai.azure.com/",
        "AZURE_OPENAI_CHAT_DEPLOYMENT": "gpt-4o-mini",
        "AZURE_OPENAI_API_VERSION": "2025-01-01-preview",
    }, clear=True)
    def test_TTSデプロイ名が未設定の場合にエラーが発生する(self) -> None:
        """AZURE_OPENAI_TTS_DEPLOYMENT が欠落している場合にEnvironmentError。"""
        with pytest.raises(EnvironmentError, match="TTS"):
            get_tts_config()
