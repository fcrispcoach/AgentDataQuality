import boto3
import json
import logging
import time
import random
from typing import Dict, Any, Optional
from botocore.config import Config
from botocore.exceptions import ClientError
from config.settings import settings

logger = logging.getLogger(__name__)

class BedrockClient:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(BedrockClient, cls).__new__(cls)
            cls._instance.initialized = False
        return cls._instance

    def __init__(self):
        if self.initialized:
            return
        self.initialized = True
        try:
            # Configuração otimizada para o Bedrock conforme docs AWS
            config = Config(
                retries = dict(
                    max_attempts = 5,        # Aumentado para 5 tentativas
                    mode = 'adaptive',       # Modo adaptativo
                ),
                connect_timeout = 5,         # Timeout de conexão reduzido
                read_timeout = 300,          # Timeout de leitura aumentado para modelos grandes
                max_pool_connections = 10,   # Limita conexões simultâneas
            )
            
            self.client = boto3.client(
                'bedrock-runtime',
                aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
                region_name=settings.AWS_REGION,
                config=config
            )
            # Controle de rate limit
            self.last_request_time = 0
            self.request_history = []
            self.min_request_interval = 2.0  # Intervalo mínimo entre requisições (2 segundos)
            self.requests_per_minute = 30    # Reduzido para 30 req/min para ser mais conservador
            self.sliding_window = 60         # Janela de 60 segundos para controle
            self.throttle_history = []       # Histórico de throttling para adaptação
            
            # Parâmetros de retry
            self.base_delay = 1.0    # Delay base de 1 segundo
            self.max_delay = 60.0    # Máximo de 1 minuto
            self.max_retries = 5     # Máximo de 5 tentativas
            self.jitter_factor = 0.1 # 10% de jitter
            
            # Configuração padrão
            self.model_id = settings.BEDROCK_MODEL_ANTHROPIC
            BedrockClient._instance = self
            logger.info("✅ AWS Bedrock client initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize AWS Bedrock client: {e}")
            raise
    
    def _calculate_retry_delay(self, attempt: int) -> float:
        """
        Calcula o delay com backoff exponencial e jitter, conforme recomendação AWS
        """
        # Backoff exponencial base
        delay = min(self.max_delay, self.base_delay * (2 ** attempt))
        
        # Adiciona jitter aleatório
        jitter = random.uniform(-delay * self.jitter_factor, delay * self.jitter_factor)
        final_delay = delay + jitter
        
        return max(0, final_delay)  # Garante que não seja negativo
    
    def invoke_model(self, prompt: str, model_id: str = None, temperature: float = 0.1) -> str:
        """
        Invoca um modelo do AWS Bedrock com retry pattern recomendado pela AWS
        """
        if model_id is None:
            model_id = self.model_id
            
        for attempt in range(self.max_retries):
            try:
                # Aplica delay com backoff exponencial e jitter (exceto primeira tentativa)
                if attempt > 0:
                    delay = self._calculate_retry_delay(attempt - 1)
                    logger.info(f"⏳ Retry {attempt}/{self.max_retries}: waiting {delay:.2f} seconds")
                    time.sleep(delay)

                # Seleciona o modelo apropriado
                if "claude" in model_id.lower():
                    return self._invoke_claude(prompt, model_id, temperature)
                elif "llama" in model_id.lower():
                    return self._invoke_llama(prompt, model_id, temperature)
                else:
                    raise ValueError(f"Modelo não suportado: {model_id}")

            except Exception as e:
                error_msg = str(e)
                
                # Se for última tentativa, propaga o erro
                if attempt == self.max_retries - 1:
                    logger.error("❌ All attempts failed")
                    raise
                
                # Trata throttling
                if "ThrottlingException" in error_msg or "Too many requests" in error_msg:
                    self.throttle_history.append(time.time())
                    logger.warning(f"⚠️ Request throttled (attempt {attempt + 1}/{self.max_retries})")
                    
                    # Aplica um delay adicional progressivo em caso de throttling
                    delay = self._calculate_retry_delay(attempt) * 1.5
                    logger.info(f"⏳ Retry {attempt + 1}/{self.max_retries}: waiting {delay:.2f} seconds")
                    time.sleep(delay)
                    continue
                    
                # Trata erro de acesso
                elif "AccessDeniedException" in error_msg:
                    logger.error(f"❌ Access denied to model {model_id}")
                    raise
                    
                # Outros erros
                else:
                    logger.error(f"❌ Error invoking model: {error_msg}")
                    continue
    
    def _invoke_claude(self, prompt: str, model_id: str, temperature: float) -> str:
        """
        Invoca modelos Claude da Anthropic seguindo a documentação oficial
        """
        # Aplica rate limiting antes da requisição
        self._handle_rate_limiting()
        
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4000,
            "temperature": temperature,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        logger.debug(f"📤 Sending request to Claude model: {model_id}")
        
        response = self.client.invoke_model(
            modelId=model_id,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        result = response_body['content'][0]['text']
        
        logger.debug(f"📥 Received response from Claude (length: {len(result)})")
        return result
    
    def _handle_rate_limiting(self):
        """
        Implementa um mecanismo adaptativo de rate limiting
        """
        current_time = time.time()
        
        # Limpa históricos antigos
        self._cleanup_histories(current_time)
        
        # Adapta intervalo baseado em throttling recente
        adaptive_interval = self._calculate_adaptive_interval()
        
        # Verifica limites da janela deslizante
        requests_in_window = len(self.request_history)
        if requests_in_window >= self.requests_per_minute:
            oldest_request = min(self.request_history)
            wait_time = oldest_request + self.sliding_window - current_time
            logger.info(f"⏳ Rate limiting (window): waiting {wait_time:.2f} seconds")
            time.sleep(wait_time)
            current_time = time.time()
        
        # Aplica intervalo adaptativo entre requisições
        if self.last_request_time > 0:
            time_since_last = current_time - self.last_request_time
            if time_since_last < adaptive_interval:
                wait_time = adaptive_interval - time_since_last
                logger.info(f"⏳ Rate limiting (adaptive): waiting {wait_time:.2f} seconds")
                time.sleep(wait_time)
                current_time = time.time()
        
        # Atualiza controles
        self.last_request_time = current_time
        self.request_history.append(current_time)
    
    def _cleanup_histories(self, current_time: float):
        """
        Limpa registros antigos dos históricos
        """
        window_cutoff = current_time - self.sliding_window
        throttle_cutoff = current_time - 300  # 5 minutos para throttling
        
        self.request_history = [t for t in self.request_history if t > window_cutoff]
        self.throttle_history = [t for t in self.throttle_history if t > throttle_cutoff]
    
    def _calculate_adaptive_interval(self) -> float:
        """
        Calcula intervalo adaptativo baseado no histórico de throttling
        """
        base_interval = self.min_request_interval
        
        # Se houve throttling recente, aumenta o intervalo
        recent_throttles = len(self.throttle_history)
        if recent_throttles > 0:
            # Aumenta o intervalo exponencialmente com o número de throttles
            multiplier = min(4.0, 1.0 + (recent_throttles * 0.5))
            return base_interval * multiplier
            
        return base_interval
    
    def invoke_model_with_fallback(self, prompt: str, primary_model: str = None, fallback_model: str = None) -> str:
        """
        Tenta usar o modelo primário e fallback para outro se falhar
        """
        if primary_model is None:
            primary_model = settings.BEDROCK_MODEL_ANTHROPIC
        
        if fallback_model is None:
            fallback_model = settings.BEDROCK_MODEL_LLAMA
        
        try:
            return self.invoke_model(prompt, primary_model)
        except Exception as e:
            logger.warning(f"⚠️ Primary model {primary_model} failed, trying fallback {fallback_model}: {e}")
            return self.invoke_model(prompt, fallback_model)
    
    def batch_invoke_models(self, prompts: list, model_id: str = None, delay: float = 3.0) -> list:
        """
        Processa múltiplos prompts com delay entre eles
        """
        results = []
        
        for i, prompt in enumerate(prompts):
            logger.info(f"📦 Processing prompt {i+1}/{len(prompts)}")
            
            try:
                result = self.invoke_model(prompt, model_id)
                results.append({"success": True, "result": result})
            except Exception as e:
                results.append({"success": False, "error": str(e)})
            
            # Delay entre requisições para batch
            if i < len(prompts) - 1:  # Não esperar após o último
                time.sleep(delay)
        
        return results

    def autonomous_decision_making(self, context: Dict[str, Any], options: list, decision_type: str) -> Dict[str, Any]:
        """
        Usa Bedrock para tomada de decisão autônoma
        """
        prompt = f"""
        CONTEXTO DA DECISÃO:
        {json.dumps(context, indent=2)}
        
        TIPO DE DECISÃO: {decision_type}
        
        OPÇÕES DISPONÍVEIS:
        {chr(10).join([f'{i+1}. {opt}' for i, opt in enumerate(options)])}
        
        Como agente autônomo, analise o contexto acima e tome a melhor decisão.
        
        Sua resposta deve ser em JSON format:
        {{
            "decision": "número da opção escolhida",
            "reasoning": "explicação detalhada do porquê desta decisão",
            "confidence": 0.95,
            "expected_outcome": "o que se espera alcançar com esta decisão",
            "fallback_plan": "plano alternativo se esta decisão falhar"
        }}
        """
        
        try:
            response = self.invoke_model_with_fallback(prompt, temperature=0.3)
            return self._parse_decision_response(response)
        except Exception as e:
            logger.error(f"❌ Autonomous decision making failed: {e}")
            return {
                "decision": "1",
                "reasoning": "Fallback decision due to error",
                "confidence": 0.5,
                "expected_outcome": "Minimal damage control",
                "fallback_plan": "Retry with basic approach"
            }
    
    def _parse_decision_response(self, response: str) -> Dict[str, Any]:
        """
        Parseia a resposta de decisão autônoma
        """
        try:
            # Tenta extrair JSON da resposta
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception as e:
            logger.warning(f"Could not parse decision response as JSON: {e}")
        
        # Fallback
        return {
            "decision": "1",
            "reasoning": "Auto-selected first option due to parsing issues",
            "confidence": 0.7,
            "expected_outcome": "Basic functionality",
            "fallback_plan": "Manual intervention if needed"
        }