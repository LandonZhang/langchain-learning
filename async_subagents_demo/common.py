from langchain.chat_models import init_chat_model

model = init_chat_model(
    "deepseek:deepseek-flash",
    temperature=0,
    max_tokens=2000,
    timeout=120,
    max_retries=2,
    extra_body={"thinking": {"type": "disabled"}},
)
