"""LLMクライアントファクトリ。

Azure OpenAI のチャットモデルインスタンスを生成する。
テスト時はこのモジュールのファクトリ関数をモックすることで差し替え可能。
"""

from langchain_openai import AzureChatOpenAI

from src.utils.config import get_azure_openai_config


def create_chat_llm(temperature: float | None = None) -> AzureChatOpenAI:
    """Azure OpenAI チャットモデルのインスタンスを生成する。

    Args:
        temperature: サンプリング温度。Noneの場合はモデルのデフォルト値を使用。
            一部のモデル（GPT-5系等）では temperature 未サポートのため、
            None指定でモデル側のデフォルトに委ねる。

    Returns:
        AzureChatOpenAI インスタンス。
    """
    config = get_azure_openai_config()

    kwargs: dict[str, str | float] = {
        "api_key": config["api_key"],
        "azure_endpoint": config["azure_endpoint"],
        "azure_deployment": config["azure_deployment"],
        "api_version": config["api_version"],
    }

    if temperature is not None:
        kwargs["temperature"] = temperature

    return AzureChatOpenAI(**kwargs)
