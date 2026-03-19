import os
import re
from typing import Dict, Any

from audio_agent.models.state import AudioAgentState, SlideAudioData

def parse_text_node(state: AudioAgentState) -> Dict[str, Any]:
    """
    入力されたドラフトファイル（Markdown）を読み込み、見出し（# や ## など）を区切りとして
    スライドごとのテキストを抽出するノード。
    
    Args:
        state (AudioAgentState): 現在のステート
        
    Returns:
        Dict[str, Any]: 更新するステートの差分（slidesリスト）
    """
    draft_path = state.draft_file_path
    
    if not os.path.exists(draft_path):
        return {"error": f"入力ファイルが見つかりません: {draft_path}"}
        
    try:
        with open(draft_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Markdownの見出し（# ）でスライド単位に分割
        # 空行やホワイトスペースのみのブロックは無視する
        
        # 正規表現：行頭の1つ以上の#とスペースで始まる行で分割
        # キャプチャグループを使わないことで、テキストブロックのみを取得
        parts = re.split(r'(?m)^#+\s+.*$', content)
        
        slides = []
        slide_idx = 1
        
        for part in parts:
            text = part.strip()
            if text:
                slides.append(
                    SlideAudioData(
                        slide_number=slide_idx,
                        original_text=text
                    )
                )
                slide_idx += 1
                
        if not slides:
             return {"error": "解析可能なテキストが見つかりませんでした。"}
             
        return {"slides": slides}
        
    except Exception as e:
        return {"error": f"テキスト解析中にエラーが発生しました: {str(e)}"}
