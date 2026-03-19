"""音声生成ノード。

読み上げ原稿リストからTTS APIでスライドごとの音声ファイルを生成する。
"""

from pathlib import Path

from src.models.schema import SlideScript
from src.models.state import AgentState
from src.utils.tts_client import synthesize_speech


def generate_audio(
    state: AgentState,
) -> dict[str, list[str]]:
    """読み上げ原稿から音声ファイルを生成する。

    Args:
        state: narration_script と output_directory を含むエージェントステート。

    Returns:
        audio_file_paths と errors を含む辞書。
    """
    narration_script: list[SlideScript] = state.get("narration_script", [])
    output_directory = state.get("output_directory", "")
    errors: list[str] = list(state.get("errors", []))

    if not narration_script:
        errors.append("音声生成エラー: 読み上げ原稿が空です")
        return {"audio_file_paths": [], "errors": errors}

    if not output_directory:
        errors.append("音声生成エラー: 出力ディレクトリが未設定です")
        return {"audio_file_paths": [], "errors": errors}

    audio_dir = Path(output_directory) / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)

    audio_file_paths: list[str] = []

    for script in narration_script:
        filename = f"slide_{script.slide_number:02d}.mp3"
        output_path = audio_dir / filename

        try:
            saved_path = synthesize_speech(
                text=script.narration,
                output_path=output_path,
            )
            audio_file_paths.append(str(saved_path))
        except RuntimeError as e:
            errors.append(
                f"音声生成エラー (スライド{script.slide_number}): {e}"
            )

    return {"audio_file_paths": audio_file_paths, "errors": errors}
