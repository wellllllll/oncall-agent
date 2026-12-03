"""对话模型工厂，支持 OpenAI Responses API 和现有兼容端点。"""

from langchain_openai import ChatOpenAI
from app.config import config
from loguru import logger


class LLMFactory:
    """创建 OpenAI Responses 或 OpenAI 兼容的对话客户端。"""

    # 阿里云 DashScope OpenAI 兼容模式 URL
    DASHSCOPE_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    @staticmethod
    def create_chat_model(
        model: str | None = None,
        temperature: float = 0.7,
        streaming: bool = True,
        base_url: str | None = None,
        api_key: str | None = None,
    ) -> ChatOpenAI:
        if config.chat_provider == "deepseek" and base_url is None and api_key is None:
            key = config.deepseek_api_key.strip()
            if not key:
                raise ValueError("请在 .env.local 中配置 DEEPSEEK_API_KEY，然后重启 Web 服务")
            return ChatOpenAI(
                model=model or config.deepseek_chat_model,
                base_url="https://api.deepseek.com",
                api_key=key,
                temperature=temperature,
                streaming=streaming,
                use_responses_api=True,
                reasoning={"effort": "none"},
            )

        if config.openai_api_key and base_url is None and api_key is None:
            return ChatOpenAI(
                model=model or config.openai_chat_model,
                base_url="https://api.openai.com/v1",
                api_key=config.openai_api_key,
                streaming=streaming,
                use_responses_api=True,
                reasoning={"effort": "medium"},
                store=False,
                include=["reasoning.encrypted_content"],
            )

        model = model or config.dashscope_model
        base_url = base_url or config.dashscope_api_base
        api_key = api_key or config.dashscope_api_key

        # 参考：https://help.aliyun.com/zh/model-studio/getting-started/models
        extra_body = {}
        extra_body["stream"] = streaming

        llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            streaming=streaming,
            base_url=base_url,
            api_key=api_key,
            extra_body=extra_body if extra_body else None,
        )

        return llm

# 全局 LLM 工厂实例
llm_factory = LLMFactory()
