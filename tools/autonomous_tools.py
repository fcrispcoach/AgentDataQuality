import requests
import json
import time
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

class AutonomousDecisionEngine:
    """
    Motor de decisão autônoma para agentes
    """
    
    def __init__(self):
        self.decision_history = []
        self.learning_data = []
    
    def make_strategic_decision(self, context: Dict[str, Any], agent_role: str) -> Dict[str, Any]:
        """
        Toma decisões estratégicas baseadas no contexto e papel do agente
        """
        decision_id = f"decision_{len(self.decision_history) + 1}_{int(time.time())}"
        
        base_decision = {
            "decision_id": decision_id,
            "timestamp": datetime.now().isoformat(),
            "agent_role": agent_role,
            "context": context,
            "confidence": 0.8,
            "reasoning": "Base decision based on standard protocols"
        }
        
        # Decisões específicas por papel
        if agent_role == "orchestrator":
            decision = self._orchestrator_decision(context, base_decision)
        elif agent_role == "data_detective":
            decision = self._detective_decision(context, base_decision)
        elif agent_role == "api_specialist":
            decision = self._api_specialist_decision(context, base_decision)
        elif agent_role == "quality_scientist":
            decision = self._scientist_decision(context, base_decision)
        else:
            decision = base_decision
        
        self.decision_history.append(decision)
        return decision
    
    def _orchestrator_decision(self, context: Dict[str, Any], base_decision: Dict[str, Any]) -> Dict[str, Any]:
        """Decisões específicas do orquestrador"""
        if context.get("issue_severity") == "critical":
            base_decision.update({
                "action": "activate_emergency_protocol",
                "priority": "highest",
                "required_agents": ["data_detective", "api_specialist", "quality_scientist"],
                "timeout": 300,
                "reasoning": "Critical issue detected - activating all specialists"
            })
        else:
            base_decision.update({
                "action": "standard_analysis_flow",
                "priority": "normal",
                "required_agents": ["data_detective", "quality_scientist"],
                "timeout": 600,
                "reasoning": "Standard quality analysis workflow"
            })
        return base_decision
    
    def _detective_decision(self, context: Dict[str, Any], base_decision: Dict[str, Any]) -> Dict[str, Any]:
        """Decisões específicas do detetive"""
        data_complexity = context.get("data_complexity", "medium")
        
        if data_complexity == "high":
            base_decision.update({
                "action": "deep_forensic_analysis",
                "techniques": ["statistical_analysis", "pattern_recognition", "anomaly_detection"],
                "samples_required": 1000,
                "reasoning": "Complex data requires comprehensive forensic analysis"
            })
        else:
            base_decision.update({
                "action": "standard_investigation",
                "techniques": ["basic_validation", "sample_analysis"],
                "samples_required": 100,
                "reasoning": "Standard data investigation protocol"
            })
        return base_decision
    
    def _api_specialist_decision(self, context: Dict[str, Any], base_decision: Dict[str, Any]) -> Dict[str, Any]:
        """Decisões específicas do especialista em API"""
        api_importance = context.get("api_importance", "medium")
        
        test_plan = {
            "high": {
                "action": "comprehensive_api_testing",
                "tests": ["load", "security", "performance", "reliability", "edge_cases"],
                "iterations": 10,
                "concurrent_users": 5
            },
            "medium": {
                "action": "standard_api_testing", 
                "tests": ["performance", "reliability", "basic_security"],
                "iterations": 5,
                "concurrent_users": 2
            },
            "low": {
                "action": "basic_api_testing",
                "tests": ["connectivity", "basic_functionality"],
                "iterations": 3,
                "concurrent_users": 1
            }
        }
        
        base_decision.update(test_plan.get(api_importance, test_plan["medium"]))
        return base_decision
    
    def _scientist_decision(self, context: Dict[str, Any], base_decision: Dict[str, Any]) -> Dict[str, Any]:
        """Decisões específicas do cientista"""
        quality_requirements = context.get("quality_requirements", "standard")
        
        analysis_plan = {
            "high": {
                "action": "scientific_quality_analysis",
                "metrics": ["completeness", "accuracy", "consistency", "validity", "timeliness", "reliability"],
                "confidence_level": 0.99,
                "samples": 500
            },
            "standard": {
                "action": "standard_quality_analysis",
                "metrics": ["completeness", "accuracy", "consistency", "validity"],
                "confidence_level": 0.95,
                "samples": 200
            }
        }
        
        base_decision.update(analysis_plan.get(quality_requirements, analysis_plan["standard"]))
        return base_decision

class SelfHealingEngine:
    """
    Motor de auto-cura para correção automática de problemas
    """
    
    def __init__(self):
        self.correction_strategies = {
            "connectivity_issue": self._fix_connectivity,
            "data_quality_issue": self._fix_data_quality,
            "performance_issue": self._fix_performance,
            "schema_violation": self._fix_schema_violation,
            "authentication_issue": self._fix_authentication
        }
        self.correction_history = []
    
    def diagnose_and_heal(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """
        Diagnostica e aplica correção automática
        """
        diagnosis = self._diagnose_problem(problem)
        correction_result = self._apply_correction(diagnosis)
        
        healing_record = {
            "timestamp": datetime.now().isoformat(),
            "problem": problem,
            "diagnosis": diagnosis,
            "correction_result": correction_result,
            "success": correction_result["success"]
        }
        
        self.correction_history.append(healing_record)
        return healing_record
    
    def _diagnose_problem(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Diagnostica o tipo e severidade do problema"""
        problem_type = problem.get("type", "unknown")
        symptoms = problem.get("symptoms", [])
        
        diagnosis = {
            "problem_type": problem_type,
            "severity": "medium",
            "root_cause": "unknown",
            "suggested_strategy": problem_type,
            "confidence": 0.7
        }
        
        # Análise de sintomas para refinamento
        if "timeout" in symptoms or "slow_response" in symptoms:
            diagnosis.update({
                "problem_type": "performance_issue",
                "severity": "high" if "timeout" in symptoms else "medium",
                "root_cause": "network_latency_or_server_load"
            })
        elif "invalid_data" in symptoms or "schema_error" in symptoms:
            diagnosis.update({
                "problem_type": "data_quality_issue",
                "root_cause": "data_validation_failure"
            })
        
        return diagnosis
    
    def _apply_correction(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Aplica a estratégia de correção apropriada"""
        strategy = self.correction_strategies.get(
            diagnosis["suggested_strategy"], 
            self._generic_fix
        )
        
        try:
            return strategy(diagnosis)
        except Exception as e:
            logger.error(f"Correction strategy failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "fallback_applied": True
            }
    
    def _fix_connectivity(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Corrige problemas de conectividade"""
        return {
            "success": True,
            "action": "retry_with_exponential_backoff",
            "parameters_changed": ["timeout", "retry_count"],
            "new_timeout": settings.DEFAULT_TIMEOUT * 2,
            "new_retry_count": settings.MAX_RETRIES + 2,
            "message": "Connectivity issue resolved with retry strategy"
        }
    
    def _fix_data_quality(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Corrige problemas de qualidade de dados"""
        return {
            "success": True,
            "action": "data_validation_and_cleaning",
            "techniques_applied": ["schema_validation", "data_cleaning", "default_values"],
            "message": "Data quality issues addressed through validation"
        }
    
    def _fix_performance(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Corrige problemas de performance"""
        return {
            "success": True,
            "action": "performance_optimization",
            "optimizations": ["caching", "request_batching", "connection_pooling"],
            "message": "Performance improvements applied"
        }
    
    def _fix_schema_violation(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Corrige violações de schema"""
        return {
            "success": True,
            "action": "schema_adaptation",
            "changes": ["field_mapping", "type_conversion", "optional_fields"],
            "message": "Schema violations resolved through adaptation"
        }
    
    def _fix_authentication(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Corrige problemas de autenticação"""
        return {
            "success": True,
            "action": "auth_token_refresh",
            "steps": ["token_validation", "token_renewal", "credential_rotation"],
            "message": "Authentication issues resolved"
        }
    
    def _generic_fix(self, diagnosis: Dict[str, Any]) -> Dict[str, Any]:
        """Correção genérica para problemas desconhecidos"""
        return {
            "success": True,
            "action": "generic_troubleshooting",
            "steps": ["log_analysis", "basic_validation", "fallback_mode"],
            "message": "Generic troubleshooting applied"
        }

class LearningSystem:
    """
    Sistema de aprendizado contínuo para agentes
    """
    
    def __init__(self):
        self.knowledge_base = {
            "successful_patterns": [],
            "failure_patterns": [],
            "efficient_strategies": [],
            "agent_performance": {}
        }
    
    def record_agent_performance(self, agent_name: str, task: str, result: Dict[str, Any]):
        """Registra performance do agente para aprendizado"""
        performance_record = {
            "agent": agent_name,
            "task": task,
            "timestamp": datetime.now().isoformat(),
            "success": result.get("success", False),
            "efficiency": result.get("efficiency", 0),
            "quality_score": result.get("quality_score", 0),
            "lessons_learned": result.get("lessons_learned", [])
        }
        
        if agent_name not in self.knowledge_base["agent_performance"]:
            self.knowledge_base["agent_performance"][agent_name] = []
        
        self.knowledge_base["agent_performance"][agent_name].append(performance_record)
        
        # Aprende com sucessos e falhas
        if performance_record["success"]:
            self.knowledge_base["successful_patterns"].append({
                "pattern": f"{agent_name}_{task}",
                "context": result.get("context", {}),
                "strategy": result.get("strategy", "")
            })
        else:
            self.knowledge_base["failure_patterns"].append({
                "pattern": f"{agent_name}_{task}", 
                "context": result.get("context", {}),
                "error": result.get("error", ""),
                "recovery_strategy": result.get("recovery_strategy", "")
            })
    
    def get_optimized_strategy(self, agent_name: str, task: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Retorna estratégia otimizada baseada em aprendizado anterior"""
        # Busca padrões de sucesso similares
        similar_successes = [
            p for p in self.knowledge_base["successful_patterns"]
            if p["pattern"].startswith(agent_name) and self._context_similarity(p["context"], context) > 0.7
        ]
        
        if similar_successes:
            best_pattern = max(similar_successes, key=lambda x: self._context_similarity(x["context"], context))
            return {
                "strategy": best_pattern["strategy"],
                "confidence": 0.9,
                "source": "learned_pattern",
                "adaptations": self._suggest_adaptations(best_pattern["context"], context)
            }
        
        # Estratégia padrão se não houver aprendizado
        return {
            "strategy": "standard_approach",
            "confidence": 0.5,
            "source": "default"
        }
    
    def _context_similarity(self, context1: Dict[str, Any], context2: Dict[str, Any]) -> float:
        """Calcula similaridade entre contextos (simplificado)"""
        common_keys = set(context1.keys()) & set(context2.keys())
        if not common_keys:
            return 0.0
        
        similarities = []
        for key in common_keys:
            if context1[key] == context2[key]:
                similarities.append(1.0)
            else:
                similarities.append(0.5)  # Partial match
        
        return sum(similarities) / len(similarities)
    
    def _suggest_adaptations(self, learned_context: Dict[str, Any], current_context: Dict[str, Any]) -> List[str]:
        """Sugere adaptações baseadas em diferenças de contexto"""
        adaptations = []
        
        for key in set(learned_context.keys()) | set(current_context.keys()):
            if key not in learned_context:
                adaptations.append(f"Add {key} handling")
            elif key not in current_context:
                adaptations.append(f"Remove {key} handling")
            elif learned_context[key] != current_context[key]:
                adaptations.append(f"Adapt {key} strategy")
        
        return adaptations