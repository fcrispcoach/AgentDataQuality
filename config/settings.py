import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # AWS Configuration
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    
    # Bedrock Models
    BEDROCK_MODEL_ANTHROPIC = "anthropic.claude-3-5-sonnet-20240620-v1:0"
    BEDROCK_MODEL_LLAMA = "meta.llama3-70b-instruct-v1:0"
    BEDROCK_MODEL_TITAN = "amazon.titan-text-express-v1"
    
    # Rate Limiting Configuration
    MIN_REQUEST_INTERVAL = 2.0  # 2 segundos entre requisições
    RETRY_DELAY = 5.0  # 5 segundos entre retries
    MAX_RETRIES = 3
    
    # Agent Configuration
    MAX_ITERATIONS = 10
    TIMEOUT = 300
    AUTONOMY_LEVEL = os.getenv("AUTONOMY_LEVEL", "high")
    
    # API Configuration
    DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "30"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
    
    # Data Quality Thresholds
    QUALITY_THRESHOLD_HIGH = int(os.getenv("QUALITY_THRESHOLD_HIGH", "90"))
    QUALITY_THRESHOLD_MEDIUM = int(os.getenv("QUALITY_THRESHOLD_MEDIUM", "70"))
    QUALITY_THRESHOLD_LOW = int(os.getenv("QUALITY_THRESHOLD_LOW", "50"))
    
    # Paths
    DATA_DIR = "data"
    SCHEMAS_DIR = os.path.join(DATA_DIR, "schemas")
    CACHE_DIR = os.path.join(DATA_DIR, "cache")
    HISTORY_DIR = os.path.join(DATA_DIR, "history")
    LOGS_DIR = "logs"
    
    # Autonomy Settings
    ENABLE_SELF_HEALING = True
    ENABLE_AUTO_DECISION_MAKING = True
    MAX_AUTONOMOUS_ACTIONS = 5

settings = Settings()
