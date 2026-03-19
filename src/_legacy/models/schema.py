"""Pydanticデータモデル定義。

ユーザー入力のパース結果とスライドごとの読み上げ原稿を型安全に扱う。
"""

from pydantic import BaseModel, Field


class ParsedInput(BaseModel):
    """ユーザーの一括テキスト入力をパースした構造化データ。"""

    theme: str = Field(..., description="プレゼンテーションのテーマ")
    target_audience: str = Field(
        default="一般", description="対象者（例: 社内管理職、新入社員）"
    )
    slide_count: int = Field(
        default=5, ge=1, le=30, description="生成するスライドの目標枚数"
    )
    key_points: list[str] = Field(
        default_factory=list,
        description="スライドに含める要点のリスト",
    )


class SlideScript(BaseModel):
    """1枚のスライドに対応する読み上げ原稿。"""

    slide_number: int = Field(..., ge=1, description="スライド番号（1始まり）")
    slide_title: str = Field(..., description="スライドのタイトル")
    narration: str = Field(
        ..., description="読み上げ原稿テキスト（100〜300文字目安）"
    )


class NarrationScript(BaseModel):
    """全スライドの読み上げ原稿をまとめたモデル。"""

    slides: list[SlideScript] = Field(
        ..., description="スライドごとの読み上げ原稿リスト"
    )
