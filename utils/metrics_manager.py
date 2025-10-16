import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class MetricsManager:
    def __init__(self, use_demo_data=False):
        self.metrics = {
            'missions': [],
            'agent_performance': {},
            'quality_metrics': [],
            'self_healing': []
        }
        self.use_demo_data = use_demo_data
    
    def add_mission(self, mission_data: Dict[str, Any]):
        """Adiciona uma nova missão ao histórico"""
        self.metrics['missions'].append({
            'timestamp': datetime.now(),
            'data': mission_data
        })
    
    def update_agent_performance(self, agent_id: str, performance_data: Dict[str, Any]):
        """Atualiza métricas de performance de um agente"""
        if agent_id not in self.metrics['agent_performance']:
            self.metrics['agent_performance'][agent_id] = []
        
        self.metrics['agent_performance'][agent_id].append({
            'timestamp': datetime.now(),
            'data': performance_data
        })
    
    def add_quality_metric(self, metric_data: Dict[str, Any]):
        """Adiciona uma nova métrica de qualidade"""
        self.metrics['quality_metrics'].append({
            'timestamp': datetime.now(),
            'data': metric_data
        })
    
    def add_self_healing_event(self, healing_data: Dict[str, Any]):
        """Registra um evento de auto-cura"""
        self.metrics['self_healing'].append({
            'timestamp': datetime.now(),
            'data': healing_data
        })
    
    def get_recent_metrics(self, days: int = 7) -> Dict[str, Any]:
        """Retorna métricas dos últimos X dias"""
        cutoff = datetime.now() - timedelta(days=days)
        
        recent_missions = [m for m in self.metrics['missions'] 
                         if m['timestamp'] > cutoff]
        
        agent_stats = {}
        for agent_id, performances in self.metrics['agent_performance'].items():
            recent_perf = [p for p in performances if p['timestamp'] > cutoff]
            if recent_perf:
                agent_stats[agent_id] = {
                    'total_tasks': len(recent_perf),
                    'success_rate': sum(1 for p in recent_perf if p['data'].get('success', False)) / len(recent_perf) * 100,
                    'avg_efficiency': sum(p['data'].get('efficiency', 0) for p in recent_perf) / len(recent_perf)
                }
        
        recent_healing = [h for h in self.metrics['self_healing']
                         if h['timestamp'] > cutoff]
        
        return {
            'missions': {
                'total': len(recent_missions),
                'success_rate': sum(1 for m in recent_missions if m['data']['final_result'].get('success', False)) / max(len(recent_missions), 1) * 100,
                'avg_quality': sum(m['data']['final_result'].get('quality_score', 0) for m in recent_missions) / max(len(recent_missions), 1)
            },
            'agents': agent_stats,
            'self_healing': {
                'total_events': len(recent_healing),
                'success_rate': sum(1 for h in recent_healing if h['data'].get('success', False)) / max(len(recent_healing), 1) * 100
            }
        }
    
    def get_quality_trends(self, days: int = 30) -> Dict[str, List[float]]:
        """Retorna tendências de qualidade dos últimos X dias"""
        cutoff = datetime.now() - timedelta(days=days)
        recent_metrics = [m for m in self.metrics['quality_metrics'] 
                         if m['timestamp'] > cutoff]
        
        if not recent_metrics:
            return {}
        
        trends = {}
        for metric in recent_metrics[0]['data'].keys():
            trends[metric] = [m['data'][metric] for m in recent_metrics]
        
        return trends
        
    def _initialize_demo_data(self):
        """Inicializa dados de exemplo para visualização inicial"""
        from datetime import datetime, timedelta
        import random
        
        # Dados de missões de exemplo
        for i in range(10):
            mission_time = datetime.now() - timedelta(days=i)
            self.metrics['missions'].append({
                'timestamp': mission_time,
                'data': {
                    'final_result': {
                        'success': random.random() > 0.1,
                        'quality_score': random.uniform(80, 98),
                        'critical_issues': random.randint(0, 3)
                    }
                }
            })
        
        # Performance inicial dos agentes
        agent_roles = ['orchestrator', 'data_detective', 'api_specialist', 
                      'quality_scientist', 'executive_reporter']
        
        for agent in agent_roles:
            self.metrics['agent_performance'][agent] = []
            for _ in range(5):
                self.metrics['agent_performance'][agent].append({
                    'timestamp': datetime.now() - timedelta(hours=random.randint(1, 24)),
                    'data': {
                        'success': True,
                        'efficiency': random.uniform(0.85, 0.98),
                        'task': 'task_example',
                        'quality_score': random.uniform(85, 98)
                    }
                })
        
        # Métricas de qualidade iniciais
        for i in range(30):
            self.metrics['quality_metrics'].append({
                'timestamp': datetime.now() - timedelta(days=i),
                'data': {
                    'completude': random.uniform(85, 98),
                    'precisao': random.uniform(88, 99),
                    'consistencia': random.uniform(82, 96),
                    'validade': random.uniform(90, 99),
                    'atualidade': random.uniform(85, 97)
                }
            })
        
        # Eventos de auto-cura
        for i in range(8):
            self.metrics['self_healing'].append({
                'timestamp': datetime.now() - timedelta(hours=random.randint(1, 72)),
                'data': {
                    'success': random.random() > 0.1,
                    'problem_type': random.choice(['connectivity', 'data_quality', 'performance',
                                                'authentication', 'schema']),
                    'resolution_time': random.uniform(0.5, 5.0)
                }
            })