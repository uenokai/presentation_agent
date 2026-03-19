"""Marp出力のバリデーション関数。

生成されたMarkdownがMarp形式として有効かを検証する。
"""


def validate_marp_markdown(markdown: str) -> tuple[bool, list[str]]:
    """MarpスライドMarkdownの基本的な構造を検証する。

    Args:
        markdown: 検証対象のMarkdown文字列。

    Returns:
        (is_valid, errors) のタプル。
        is_valid: バリデーション成功時は True。
        errors: 検出されたエラーメッセージのリスト。
    """
    errors: list[str] = []

    if not markdown or not markdown.strip():
        return False, ["Markdownが空です"]

    # フロントマター検証: "marp: true" が含まれているか
    if "marp: true" not in markdown:
        errors.append("フロントマターに 'marp: true' が含まれていません")

    # フロントマターの開始・終了検証
    stripped = markdown.strip()
    if not stripped.startswith("---"):
        errors.append("フロントマターの開始 '---' が見つかりません")

    # スライド区切り検証: フロントマター終了後に少なくとも1つの --- があるか
    # フロントマターは最初の --- と次の --- で囲まれる
    parts = stripped.split("---")
    # parts[0] は空文字、parts[1] はフロントマター内容、parts[2:] はスライド内容
    slide_count = len(parts) - 2  # フロントマターの開始・終了を除く
    if slide_count < 1:
        errors.append("スライドが1枚も検出されませんでした")

    is_valid = len(errors) == 0
    return is_valid, errors


def count_slides(markdown: str) -> int:
    """Markdownからスライド枚数をカウントする。

    Args:
        markdown: Marp形式のMarkdown文字列。

    Returns:
        スライド枚数。フロントマターは除外する。
    """
    if not markdown or not markdown.strip():
        return 0

    stripped = markdown.strip()
    # フロントマターの終了位置を見つける
    # 最初の --- の後の --- がフロントマター終了
    first_separator = stripped.find("---")
    if first_separator == -1:
        return 0

    second_separator = stripped.find("---", first_separator + 3)
    if second_separator == -1:
        return 0

    # フロントマター以降の内容
    content_after_frontmatter = stripped[second_separator + 3:]

    # スライドは --- で区切られる。最初のスライドは区切りなしで始まる
    if not content_after_frontmatter.strip():
        return 0

    slides = content_after_frontmatter.split("---")
    # 空でないスライドをカウント
    return sum(1 for s in slides if s.strip())
