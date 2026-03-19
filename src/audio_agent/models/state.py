from typing import List, Dict, Any
from pydantic import BaseModel, Field
from utils.config import get_presentation_config

class SlideAudioData(BaseModel):
    """
    スライド単位の音声データと関連情報を保持するスキーマ
    """
    slide_number: int = Field(..., description="スライド番号（1から始まる）")
    original_text: str = Field(..., description="抽出された元のテキスト（見出し配下の本文）")
    audio_file_path: str | None = Field(default=None, description="生成された音声ファイルのパス")

class AudioAgentState(BaseModel):
    """
    音声エージェントの処理全体で持ち回る状態(State)スキーマ
    """
    draft_file_path: str = Field(default="docs/draft.md", description="入力元となる原稿ファイルパス")
    voice: str = Field(
        default_factory=lambda: get_presentation_config()["default_voice"],
        description="使用する音声（ボイス名）"
    )
    slides: List[SlideAudioData] = Field(default_factory=list, description="抽出・生成されたスライドデータのリスト")
    output_dir: str = Field(default="output/audio", description="音声ファイルの出力先ディレクトリ")
    error: str | None = Field(default=None, description="エラー発生時のメッセージ")
