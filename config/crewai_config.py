import os
from crewai import LLM
from config.settings import settings

# Configurar LLM para usar AWS Bedrock
bedrock_llm = LLM(
    model="anthropic.claude-3-sonnet-20240229-v1:0",
    temperature=0.1,
    max_tokens=4000,
    provider="bedrock",
    config={
        "aws_access_key_id": settings.AWS_ACCESS_KEY_ID,
        "aws_secret_access_key": settings.AWS_SECRET_ACCESS_KEY,
        "aws_region": settings.AWS_REGION,
    }
)

# Configuração alternativa usando environment variables
os.environ["OPENAI_API_KEY"] = "sk-any-key"  # Placeholder para evitar erro
os.environ["OPENAI_API_BASE"] = "http://localhost:11434"  # Forçar uso local