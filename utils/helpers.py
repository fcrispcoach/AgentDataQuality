import json
import logging
from typing import Any, Dict
from datetime import datetime

def setup_logging():
    """Configura logging para o projeto"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('logs/autonomous_system.log'),
            logging.StreamHandler()
        ]
    )

def safe_json_parse(text: str) -> Dict[str, Any]:
    """Parse seguro de JSON com fallback"""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Tenta extrair JSON do texto
        import re
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group())
            except:
                pass
        return {"error": "Could not parse JSON", "raw_text": text[:500]}

def get_timestamp() -> str:
    """Retorna timestamp formatado"""
    return datetime.now().isoformat()

def format_duration(seconds: float) -> str:
    """Formata duração em segundos para string legível"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"