"""tts_client リトライロジックのテスト。"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from openai import RateLimitError, APITimeoutError, APIError


class TestSynthesizeSpeech:
    """synthesize_speech のテストケース。"""

    @patch("src.utils.tts_client._create_tts_client")
    def test_正常な音声生成(
        self, mock_create_client: MagicMock, tmp_path: Path
    ) -> None:
        """正常にAPIが返した場合、ファイルが保存される。"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.write_to_file = MagicMock()
        mock_client.audio.speech.create.return_value = mock_response
        mock_create_client.return_value = (mock_client, "tts-deploy")

        from src.utils.tts_client import synthesize_speech

        output_path = tmp_path / "audio" / "test.mp3"
        result = synthesize_speech("テストテキスト", output_path)

        assert result == output_path
        mock_client.audio.speech.create.assert_called_once()
        mock_response.write_to_file.assert_called_once_with(output_path)

    @patch("src.utils.tts_client.time.sleep")
    @patch("src.utils.tts_client._create_tts_client")
    def test_429エラー後にリトライで成功する(
        self,
        mock_create_client: MagicMock,
        mock_sleep: MagicMock,
        tmp_path: Path,
    ) -> None:
        """RateLimitError 後のリトライで成功するケース。"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.write_to_file = MagicMock()

        # 1回目: 429エラー、2回目: 成功
        rate_limit_error = RateLimitError(
            message="Rate limit exceeded",
            response=MagicMock(status_code=429),
            body=None,
        )
        mock_client.audio.speech.create.side_effect = [
            rate_limit_error,
            mock_response,
        ]
        mock_create_client.return_value = (mock_client, "tts-deploy")

        from src.utils.tts_client import synthesize_speech

        output_path = tmp_path / "audio" / "test.mp3"
        result = synthesize_speech("テストテキスト", output_path)

        assert result == output_path
        assert mock_client.audio.speech.create.call_count == 2
        # 指数バックオフの sleep が呼ばれたことを確認
        mock_sleep.assert_called_once_with(1.0)

    @patch("src.utils.tts_client.time.sleep")
    @patch("src.utils.tts_client._create_tts_client")
    def test_500エラー後にリトライで成功する(
        self,
        mock_create_client: MagicMock,
        mock_sleep: MagicMock,
        tmp_path: Path,
    ) -> None:
        """APIError(500) 後のリトライで成功するケース。"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.write_to_file = MagicMock()

        # 1回目: 500エラー、2回目: 成功
        api_error = APIError(
            message="Internal server error",
            request=MagicMock(),
            body=None,
        )
        mock_client.audio.speech.create.side_effect = [
            api_error,
            mock_response,
        ]
        mock_create_client.return_value = (mock_client, "tts-deploy")

        from src.utils.tts_client import synthesize_speech

        output_path = tmp_path / "audio" / "test.mp3"
        result = synthesize_speech("テストテキスト", output_path)

        assert result == output_path
        assert mock_client.audio.speech.create.call_count == 2

    @patch("src.utils.tts_client.time.sleep")
    @patch("src.utils.tts_client._create_tts_client")
    def test_3回連続失敗でRuntimeErrorが発生する(
        self,
        mock_create_client: MagicMock,
        mock_sleep: MagicMock,
        tmp_path: Path,
    ) -> None:
        """全リトライが失敗した場合、RuntimeErrorが送出される。"""
        mock_client = MagicMock()
        rate_limit_error = RateLimitError(
            message="Rate limit exceeded",
            response=MagicMock(status_code=429),
            body=None,
        )
        mock_client.audio.speech.create.side_effect = rate_limit_error
        mock_create_client.return_value = (mock_client, "tts-deploy")

        from src.utils.tts_client import synthesize_speech

        output_path = tmp_path / "audio" / "test.mp3"
        with pytest.raises(RuntimeError, match="3回失敗"):
            synthesize_speech("テストテキスト", output_path)

        assert mock_client.audio.speech.create.call_count == 3
        # 指数バックオフ: 1秒, 2秒
        assert mock_sleep.call_count == 2

    @patch("src.utils.tts_client.time.sleep")
    @patch("src.utils.tts_client._create_tts_client")
    def test_指数バックオフの待機時間が正しい(
        self,
        mock_create_client: MagicMock,
        mock_sleep: MagicMock,
        tmp_path: Path,
    ) -> None:
        """リトライ時の待機時間が 1秒→2秒 の指数バックオフになっている。"""
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.write_to_file = MagicMock()

        timeout_error = APITimeoutError(request=MagicMock())
        mock_client.audio.speech.create.side_effect = [
            timeout_error,
            timeout_error,
            mock_response,
        ]
        mock_create_client.return_value = (mock_client, "tts-deploy")

        from src.utils.tts_client import synthesize_speech

        output_path = tmp_path / "audio" / "test.mp3"
        result = synthesize_speech("テストテキスト", output_path)

        assert result == output_path
        # 1回目リトライ: 1.0 * 2^0 = 1.0秒
        # 2回目リトライ: 1.0 * 2^1 = 2.0秒
        calls = mock_sleep.call_args_list
        assert calls[0].args[0] == 1.0
        assert calls[1].args[0] == 2.0
