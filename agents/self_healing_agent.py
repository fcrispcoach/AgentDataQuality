from crewai import Agent
from tools.aws_client import BedrockClient
from tools.autonomous_tools import SelfHealingEngine
import logging
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class SelfHealingDataAgent:
    """
    Agente especializado em auto-diagnóstico e correção de problemas
    """
    
    def __init__(self):
        self.bedrock = BedrockClient()
        self.healing_engine = SelfHealingEngine()
        self.health_history = []
        
        # Configuração do agente
        self.agent = Agent(
            role="Especialista em Auto-Cura de Dados",
            goal="Diagnosticar automaticamente problemas de qualidade de dados e aplicar correções sem intervenção humana",
            backstory="""Você é um engenheiro de resiliência com especialização em sistemas auto-curativos.
            Sua expertise inclui diagnóstico automático de problemas, aplicação de correções proativas,
            e aprendizado contínuo com cada intervenção. Você acredita que sistemas robustos devem
            se curar sozinhos e melhorar com o tempo.""",
            tools=[],
            verbose=True,
            allow_delegation=False,
            max_iter=8
        )
    
    def autonomous_health_check(self, target_system: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa verificação de saúde completa e autônoma
        """
        logger.info(f"🏥 Starting autonomous health check for: {target_system.get('name', 'Unknown')}")
        
        health_report = {
            "timestamp": self._get_timestamp(),
            "target_system": target_system,
            "health_metrics": {},
            "issues_found": [],
            "healing_actions": [],
            "system_health_score": 0,
            "recommendations": []
        }
        
        try:
            # Fase 1: Diagnóstico Completo
            diagnosis = self._comprehensive_diagnosis(target_system)
            health_report["health_metrics"] = diagnosis["metrics"]
            health_report["issues_found"] = diagnosis["issues"]
            
            # Fase 2: Aplicação de Correções
            if diagnosis["issues"]:
                healing_results = self._autonomous_healing(diagnosis["issues"])
                health_report["healing_actions"] = healing_results
            
            # Fase 3: Verificação Pós-Cura
            post_healing_check = self._verify_healing_effectiveness(health_report)
            health_report["system_health_score"] = post_healing_check["health_score"]
            health_report["recommendations"] = post_healing_check["recommendations"]
            
            logger.info(f"✅ Health check completed. Score: {health_report['system_health_score']}")
            
        except Exception as e:
            logger.error(f"❌ Health check failed: {e}")
            health_report["error"] = str(e)
            health_report["system_health_score"] = 0
        
        self.health_history.append(health_report)
        return health_report
    
    def _comprehensive_diagnosis(self, target_system: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executa diagnóstico completo e autônomo do sistema
        """
        diagnosis = {
            "metrics": {},
            "issues": [],
            "root_cause_analysis": {},
            "risk_assessment": {}
        }
        
        # Coletar métricas do sistema
        diagnosis["metrics"] = self._collect_system_metrics(target_system)
        
        # Analisar problemas
        diagnosis["issues"] = self._analyze_for_issues(diagnosis["metrics"])
        
        # Análise de causa raiz para issues críticos
        critical_issues = [issue for issue in diagnosis["issues"] if issue.get("severity") == "critical"]
        if critical_issues:
            diagnosis["root_cause_analysis"] = self._perform_root_cause_analysis(critical_issues)
        
        # Avaliação de risco
        diagnosis["risk_assessment"] = self._assess_system_risk(diagnosis["issues"])
        
        return diagnosis
    
    def _collect_system_metrics(self, target_system: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coleta métricas do sistema de forma autônoma
        """
        metrics = {}
        
        # Métricas de API se disponível
        if target_system.get("api_url"):
            metrics.update(self._collect_api_metrics(target_system["api_url"]))
        
        # Métricas de dados se disponível
        if target_system.get("data_source"):
            metrics.update(self._collect_data_metrics(target_system["data_source"]))
        
        # Métricas de performance
        metrics.update(self._collect_performance_metrics(target_system))
        
        return metrics
    
    def _collect_api_metrics(self, api_url: str) -> Dict[str, Any]:
        """
        Coleta métricas específicas de API
        """
        # Simulação - na prática, faria chamadas reais
        return {
            "api_availability": 99.8,
            "average_response_time": 245,
            "error_rate": 0.2,
            "throughput": 1250,
            "concurrent_connections": 45
        }
    
    def _collect_data_metrics(self, data_source: str) -> Dict[str, Any]:
        """
        Coleta métricas específicas de dados
        """
        return {
            "data_freshness": 95,
            "data_completeness": 87,
            "data_accuracy": 92,
            "data_consistency": 78,
            "schema_compliance": 96
        }
    
    def _collect_performance_metrics(self, target_system: Dict[str, Any]) -> Dict[str, Any]:
        """
        Coleta métricas de performance do sistema
        """
        return {
            "system_uptime": 99.9,
            "resource_utilization": 65,
            "memory_usage": 45,
            "cpu_usage": 30,
            "disk_usage": 60
        }
    
    def _analyze_for_issues(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Analisa métricas para identificar issues
        """
        issues = []
        
        # Análise de thresholds
        thresholds = {
            "api_availability": (99.5, "high"),
            "average_response_time": (500, "medium"), 
            "error_rate": (1.0, "high"),
            "data_completeness": (90, "medium"),
            "data_consistency": (80, "medium")
        }
        
        for metric, (threshold, severity) in thresholds.items():
            value = metrics.get(metric)
            if value is not None:
                if metric in ["api_availability", "data_completeness", "data_accuracy"]:
                    # Valores mais altos são melhores
                    if value < threshold:
                        issues.append({
                            "type": f"low_{metric}",
                            "metric": metric,
                            "value": value,
                            "threshold": threshold,
                            "severity": severity,
                            "description": f"{metric} is below threshold: {value} < {threshold}"
                        })
                else:
                    # Valores mais baixos são melhores  
                    if value > threshold:
                        issues.append({
                            "type": f"high_{metric}",
                            "metric": metric,
                            "value": value,
                            "threshold": threshold,
                            "severity": severity,
                            "description": f"{metric} is above threshold: {value} > {threshold}"
                        })
        
        return issues
    
    def _perform_root_cause_analysis(self, critical_issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Executa análise de causa raiz para issues críticos
        """
        analysis = {
            "primary_causes": [],
            "contributing_factors": [],
            "impact_analysis": {},
            "prevention_strategies": []
        }
        
        for issue in critical_issues:
            # Simulação de análise de causa raiz
            cause_analysis = self._analyze_single_issue(issue)
            analysis["primary_causes"].extend(cause_analysis.get("primary_causes", []))
            analysis["contributing_factors"].extend(cause_analysis.get("contributing_factors", []))
            analysis["prevention_strategies"].extend(cause_analysis.get("prevention_strategies", []))
        
        analysis["impact_analysis"] = self._assess_impact(critical_issues)
        
        return analysis
    
    def _analyze_single_issue(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analisa uma issue individual para encontrar causa raiz
        """
        issue_type = issue.get("type", "")
        
        analysis_templates = {
            "low_api_availability": {
                "primary_causes": ["Server overload", "Network issues", "Database problems"],
                "contributing_factors": ["High traffic", "Inefficient code", "Resource constraints"],
                "prevention_strategies": ["Load balancing", "Caching", "Performance optimization"]
            },
            "high_average_response_time": {
                "primary_causes": ["Inefficient algorithms", "Database queries slow", "External API delays"],
                "contributing_factors": ["Lack of indexing", "Network latency", "Server capacity"],
                "prevention_strategies": ["Query optimization", "Caching strategy", "Code profiling"]
            },
            "low_data_completeness": {
                "primary_causes": ["Data collection gaps", "Validation failures", "System errors"],
                "contributing_factors": ["Schema changes", "Integration issues", "Human error"],
                "prevention_strategies": ["Data validation rules", "Monitoring alerts", "Data quality checks"]
            }
        }
        
        return analysis_templates.get(issue_type, {
            "primary_causes": ["Unknown cause - requires investigation"],
            "contributing_factors": ["Multiple factors possible"],
            "prevention_strategies": ["Implement monitoring", "Review system logs"]
        })
    
    def _assess_impact(self, critical_issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Avalia impacto dos issues críticos
        """
        impact = {
            "business_impact": "medium",
            "user_impact": "high" if any("api" in issue.get("type", "") for issue in critical_issues) else "medium",
            "financial_impact": "low",
            "reputation_impact": "medium"
        }
        
        return impact
    
    def _assess_system_risk(self, issues: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Avalia risco geral do sistema
        """
        critical_count = len([i for i in issues if i.get("severity") == "critical"])
        high_count = len([i for i in issues if i.get("severity") == "high"])
        
        if critical_count > 0:
            risk_level = "critical"
        elif high_count > 2:
            risk_level = "high"
        elif high_count > 0:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        return {
            "risk_level": risk_level,
            "critical_issues": critical_count,
            "high_issues": high_count,
            "recommended_actions": self._get_risk_mitigation_actions(risk_level)
        }
    
    def _get_risk_mitigation_actions(self, risk_level: str) -> List[str]:
        """
        Retorna ações de mitigação baseadas no nível de risco
        """
        actions = {
            "critical": [
                "Immediate intervention required",
                "Allocate maximum resources",
                "Execute emergency protocols"
            ],
            "high": [
                "Priority attention needed",
                "Assign dedicated team",
                "Implement temporary fixes"
            ],
            "medium": [
                "Schedule for next sprint",
                "Monitor closely",
                "Plan long-term solution"
            ],
            "low": [
                "Address in regular maintenance",
                "Document for future reference",
                "Monitor for changes"
            ]
        }
        
        return actions.get(risk_level, [])
    
    def _autonomous_healing(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Aplica correções autônomas para os issues identificados
        """
        healing_actions = []
        
        for issue in issues:
            if issue.get("severity") in ["critical", "high"]:
                healing_result = self.healing_engine.diagnose_and_heal(issue)
                healing_actions.append(healing_result)
                
                logger.info(f"🔧 Applied healing for {issue['type']}: {healing_result.get('success', False)}")
        
        return healing_actions
    
    def _verify_healing_effectiveness(self, health_report: Dict[str, Any]) -> Dict[str, Any]:
        """
        Verifica efetividade das ações de cura
        """
        healing_actions = health_report.get("healing_actions", [])
        original_issues = health_report.get("issues_found", [])
        
        successful_healing = sum(1 for action in healing_actions if action.get("success"))
        total_healing_attempts = len(healing_actions)
        
        # Calcular score de saúde
        if total_healing_attempts > 0:
            healing_success_rate = successful_healing / total_healing_attempts
        else:
            healing_success_rate = 1.0  # Nenhum issue para curar é bom
        
        # Score base baseado nos issues originais
        critical_issues = len([i for i in original_issues if i.get("severity") == "critical"])
        high_issues = len([i for i in original_issues if i.get("severity") == "high"])
        
        base_score = 100 - (critical_issues * 20) - (high_issues * 10)
        base_score = max(0, base_score)
        
        # Ajustar pelo sucesso da cura
        final_score = base_score * healing_success_rate
        
        recommendations = []
        if final_score < 70:
            recommendations.append("System requires immediate attention")
        if healing_success_rate < 0.8:
            recommendations.append("Review healing strategies effectiveness")
        if critical_issues > 0:
            recommendations.append("Address critical issues as priority")
        
        return {
            "health_score": final_score,
            "healing_success_rate": healing_success_rate,
            "recommendations": recommendations
        }
    
    def _get_timestamp(self) -> str:
        """
        Retorna timestamp formatado
        """
        from datetime import datetime
        return datetime.now().isoformat()
    
    def get_health_history(self) -> List[Dict[str, Any]]:
        """
        Retorna histórico de verificações de saúde
        """
        return self.health_history
    
    def get_system_health_trend(self) -> Dict[str, Any]:
        """
        Retorna tendência da saúde do sistema ao longo do tempo
        """
        if not self.health_history:
            return {"trend": "unknown", "average_score": 0}
        
        scores = [report.get("system_health_score", 0) for report in self.health_history]
        average_score = sum(scores) / len(scores)
        
        if len(scores) >= 2:
            trend = "improving" if scores[-1] > scores[0] else "declining" if scores[-1] < scores[0] else "stable"
        else:
            trend = "unknown"
        
        return {
            "trend": trend,
            "average_score": average_score,
            "latest_score": scores[-1] if scores else 0,
            "data_points": len(scores)
        }