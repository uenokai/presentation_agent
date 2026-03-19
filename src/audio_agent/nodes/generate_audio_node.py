from pathlib import Path
from typing import Dict, Any

from audio_agent.models.state import AudioAgentState
from utils.tts_client import synthesize_speech

def generate_audio_node(state: AudioAgentState) -> Dict[str, Any]:
    """
    抽出されたスライドデータ（テキスト）をもとに、各スライドの音声を生成するノード。
    
    Args:
        state (AudioAgentState): 現在のステート。slidesリストが含まれていること。
        
    Returns:
        Dict[str, Any]: 更新するステートの差分（audio_file_path がセットされた slides）
    """
    slides = state.slides
    if not slides:
        return {"error": "音声生成の対象となるスライドデータがありません。"}

    output_dir = Path(state.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    updated_slides = []
    
    try:
        for slide in slides:
            # 各スライド用の出力ファイルパスを設定
            output_path = output_dir / f"{slide.slide_number}.mp3"
            
            # 今回はそのまま synthesize_speech へ渡す
            synthesize_speech(
                text=slide.original_text,
                output_path=output_path,
                voice=state.voice
            )
            
            # コピーして新しい状態を作成
            updated_slide = slide.model_copy(update={"audio_file_path": str(output_path)})
            updated_slides.append(updated_slide)
            
        return {"slides": updated_slides}
        
    except Exception as e:
        return {"error": f"音声生成中にエラーが発生しました: {str(e)}"}
