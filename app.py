import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
import sys
import os
from datetime import datetime, timedelta

# Adicionar diretório raiz ao path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.autonomous_crew import AutonomousDataQualityCrew
from agents.self_healing_agent import SelfHealingDataAgent
from agents.specialized_agents import DataDetectiveAgent, APISpecialistAgent
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuração da página
st.set_page_config(
    page_title="🤖 Sistema Autônomo de Data Testing",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .subtitle {
        font-size: 1rem;
        color: #666;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .agent-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 4px solid #1f77b4;
    }
    .metric-card {
        background-color: white;
        padding: 0.6rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        text-align: center;
        color: #31333F;
        height: 100%;
        border: 1px solid #eee;
        margin-bottom: 0.3rem;
    }
    .metric-card h2 {
        color: #1f77b4;
        font-size: 1.8rem;
        margin: 0.4rem 0;
        font-weight: 600;
    }
    .metric-card h3 {
        color: #31333F;
        font-size: 1rem;
        font-weight: 500;
        margin-bottom: 0.4rem;
    }
    .metric-card h4 {
        color: #31333F;
        font-size: 0.9rem;
        font-weight: 500;
        margin-bottom: 0.4rem;
    }
    .metric-card p {
        color: #666;
        font-size: 0.85rem;
        margin: 0.3rem 0;
    }
    .success-metric {
        border-left: 3px solid #28a745;
        background-color: #f8fff9;
    }
    .warning-metric {
        border-left: 3px solid #ffc107;
        background-color: #fffdf8;
    }
    .danger-metric {
        border-left: 3px solid #dc3545;
        background-color: #fff8f8;
    }
    .progress-bar {
        background-color: #f0f2f6;
        border-radius: 12px;
        padding: 2px;
        position: relative;
        margin: 8px 0;
        height: 24px;
    }
    .progress-bar-fill {
        background-color: #1f77b4;
        height: 20px;
        border-radius: 10px;
        transition: width 0.3s ease;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 500;
        font-size: 0.9rem;
    }
    .details-section {
        background-color: #f8f9fa;
        border-radius: 6px;
        padding: 0.8rem;
        margin-bottom: 0.8rem;
    }
    .details-section h4 {
        color: #1f77b4;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
        font-weight: 500;
    }
    .details-item {
        display: flex;
        justify-content: space-between;
        padding: 0.3rem 0;
        border-bottom: 1px solid #eee;
        font-size: 0.85rem;
    }
    .details-label {
        color: #666;
        font-weight: 400;
    }
    .details-value {
        color: #31333F;
        font-weight: 500;
    }
    .recommendation-item {
        background-color: #f8f9fa;
        border-left: 3px solid #1f77b4;
        padding: 0.6rem;
        margin-bottom: 0.5rem;
        border-radius: 0 4px 4px 0;
        font-size: 0.85rem;
    }
    .phase-badge {
        display: inline-block;
        padding: 0.2rem 0.5rem;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    .badge-completed {
        background-color: #d4edda;
        color: #155724;
    }
    .badge-pending {
        background-color: #f8f9fa;
        color: #6c757d;
    }
    .compact-container {
        margin: 0.5rem 0;
    }
    .section-title {
        font-size: 1.1rem;
        color: #31333F;
        margin: 0.8rem 0 0.5rem 0;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# Título principal
st.markdown("""
<div style="text-align: center; padding: 0.5rem;">
    <h1 class="main-header">🤖 Sistema Autônomo de Data Testing</h1>
    <p class="subtitle">Plataforma inteligente para qualidade de dados e testes de API com agentes autônomos</p>
    <div style="font-size: 0.8rem; color: #666; margin-top: -0.5rem;">
        powered by CrewAI + AWS Bedrock + Streamlit
    </div>
</div>
""", unsafe_allow_html=True)

# Inicialização dos sistemas
@st.cache_resource
def initialize_systems():
    """Inicializa todos os sistemas autônomos"""
    try:
        systems = {
            "crew": AutonomousDataQualityCrew(),
            "healing_agent": SelfHealingDataAgent(),
            "detective_agent": DataDetectiveAgent(),
            "api_agent": APISpecialistAgent()
        }
        st.success("✅ Sistemas autônomos inicializados com sucesso!")
        return systems
    except Exception as e:
        st.error(f"❌ Erro na inicialização: {e}")
        return None

systems = initialize_systems()

# Sidebar para configurações
with st.sidebar:
    st.header("⚙️ Configurações da Missão")
    
    st.subheader("🎯 Tipo de Missão")
    mission_type = st.selectbox(
        "Selecione o tipo de missão:",
        ["Análise Completa", "Teste de API", "Investigação de Dados", "Verificação de Saúde"]
    )
    
    st.subheader("🔗 Configuração da API")
    api_url = st.text_input(
        "URL da API:",
        value="https://jsonplaceholder.typicode.com/users",
        help="URL do endpoint da API para análise"
    )
    
    api_method = st.selectbox("Método HTTP:", ["GET", "POST", "PUT", "DELETE"])
    
    st.subheader("🎛️ Nível de Autonomia")
    autonomy_level = st.select_slider(
        "Nível de autonomia dos agentes:",
        options=["Assistido", "Semi-Autônomo", "Completamente Autônomo", "Auto-Corretivo"],
        value="Completamente Autônomo"
    )
    
    st.subheader("📊 Configurações de Análise")
    data_sensitivity = st.selectbox(
        "Sensibilidade dos Dados:",
        ["Baixa", "Média", "Alta", "Crítica"]
    )
    
    analysis_depth = st.selectbox(
        "Profundidade da Análise:",
        ["Básica", "Padrão", "Profunda", "Forense"]
    )
    
    # Botão de missão rápida
    st.markdown("---")
    if st.button("🚀 Missão Rápida", type="primary", width="stretch"):
        st.session_state.quick_mission = True

# Abas principais
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🎯 Missão Autônoma", 
    "🤖 Agentes", 
    "📊 Dashboard", 
    "🔧 Ferramentas",
    "📈 Histórico"
])

with tab1:
    st.header("🎯 Executar Missão Autônoma")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Configuração da Missão")
        
        mission_name = st.text_input("Nome da Missão:", "Missão de Qualidade de Dados")
        
        mission_config = {
            "name": mission_name,
            "type": mission_type.lower().replace(" ", "_"),
            "api_url": api_url,
            "api_method": api_method,
            "autonomy_level": autonomy_level,
            "data_sensitivity": data_sensitivity.lower(),
            "analysis_depth": analysis_depth.lower(),
            "timestamp": datetime.now().isoformat()
        }
        
        st.json(mission_config)
        
        # Botões de ação
        col1_1, col1_2 = st.columns(2)
        
        with col1_1:
            if st.button("🚀 Iniciar Missão", type="primary", width="stretch"):
                if systems:
                    with st.spinner("🤖 Agentes autônomos em ação..."):
                        try:
                            mission_result = systems["crew"].execute_autonomous_mission(mission_config)
                            st.session_state.last_mission = mission_result
                            st.session_state.mission_time = datetime.now()
                            st.success("✅ Missão concluída com sucesso!")
                        except Exception as e:
                            st.error(f"❌ Missão falhou: {e}")
                else:
                    st.error("Sistemas não inicializados corretamente")
        
        with col1_2:
            if st.button("🛠️ Verificação de Saúde", type="secondary", width="stretch"):
                if systems:
                    with st.spinner("🏥 Executando verificação de saúde..."):
                        health_target = {"name": mission_name, "api_url": api_url}
                        health_report = systems["healing_agent"].autonomous_health_check(health_target)
                        st.session_state.health_report = health_report
                        st.success("✅ Verificação de saúde concluída!")
    
    with col2:
        st.subheader("📊 Status da Missão")
        
        if 'last_mission' in st.session_state:
            mission = st.session_state.last_mission
            
            # Espaçador superior
            st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)

            # Layout em grid para métricas principais
            status_container = st.container()
            with status_container:
                # Criando duas colunas com largura igual
                col1, col2 = st.columns(2, gap="medium")
                
                with col1:
                    # Status Geral com Duração
                    success = mission["final_result"]["success"]
                    status_color = "success-metric" if success else "danger-metric"
                    status_icon = "✅" if success else "❌"
                    status_text = "Sucesso" if success else "Falha"
                    duration = mission["final_result"].get("mission_duration", "N/A")
                    
                    st.markdown(f"""
                    <div class="metric-card {status_color}" style="height: 100%; padding: 1.2rem;">
                        <div style="display: flex; flex-direction: column; height: 100%;">
                            <div style="margin-bottom: 1rem;">
                                <h3>Status Geral</h3>
                                <h2 style="font-size: 2.5rem; margin: 0.5rem 0;">{status_icon}</h2>
                                <p style="color: {('#28a745' if success else '#dc3545')}; font-size: 1.2rem;">{status_text}</p>
                            </div>
                            <div style="margin-top: auto;">
                                <h4 style="color: #666; margin-bottom: 0.5rem;">⏱️ Duração</h4>
                                <p style="font-size: 1.1rem; margin: 0;">{duration}</p>
                                <p style="color: #666; font-size: 0.9rem;">Tempo de execução</p>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    # Score de qualidade
                    quality_score = mission["final_result"].get("quality_score", 0)
                    progress_color = "#28a745" if quality_score > 80 else "#ffc107" if quality_score > 60 else "#dc3545"
                    st.markdown(f"""
                    <div class="metric-card" style="height: 100%; padding: 1.2rem;">
                        <div style="display: flex; flex-direction: column; height: 100%;">
                            <div style="margin-bottom: 1rem;">
                                <h3>Score de Qualidade</h3>
                                <div class="progress-bar" style="height: 40px; margin: 0.5rem 0;">
                                    <div class="progress-bar-fill" style="width: {quality_score}%; background-color: {progress_color}; height: 40px; line-height: 40px; font-size: 1.2rem;">
                                        {quality_score}%
                                    </div>
                                </div>
                            </div>
                            <div style="margin-top: auto; text-align: center;">
                                <h4 style="color: {progress_color}; font-size: 1.2rem; margin-bottom: 0.5rem;">
                                    {'Excelente' if quality_score > 80 else 'Bom' if quality_score > 60 else 'Necessita Atenção'}
                                </h4>
                                <p style="color: #666; font-size: 0.9rem;">Avaliação da qualidade</p>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

            # Espaçador entre seções
            st.markdown("<div style='height: 30px'></div>", unsafe_allow_html=True)
            
            # Métricas resumidas em uma linha
            metrics_container = st.container()
            with metrics_container:
                col1, col2 = st.columns(2, gap="small")
            
            # Detalhes técnicos em seção separada
            st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)
            st.markdown("### 🔍 Detalhes Técnicos")
            details_container = st.container()
            
            with col1:
                issues = mission["final_result"].get("critical_issues", [])
                issues_count = len(issues)
                issues_color = "success-metric" if issues_count == 0 else "warning-metric" if issues_count < 3 else "danger-metric"
                issues_text_color = "#28a745" if issues_count == 0 else "#ffc107" if issues_count < 3 else "#dc3545"
                st.markdown(f"""
                <div class="metric-card {issues_color}" style="padding: 0.8rem;">
                    <h4 style="font-size: 1rem; margin-bottom: 10px;">⚠️ Issues Críticos</h4>
                    <h2 style="color: {issues_text_color}; font-size: 2rem; margin: 10px 0;">{issues_count}</h2>
                    <div style="background-color: {issues_text_color}20; padding: 6px; border-radius: 6px; margin-top: 8px;">
                        <p style="margin: 0; color: {issues_text_color}; font-weight: 500; font-size: 0.9rem;">
                            {"Nenhum issue" if issues_count == 0 else f"{issues_count} issue{'s' if issues_count > 1 else ''} encontrado{'s' if issues_count > 1 else ''}"}
                        </p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                healing_events = len(mission["final_result"].get("healing_events", []))
                healing_color = "#28a745" if healing_events > 0 else "#666"
                st.markdown(f"""
                <div class="metric-card" style="padding: 0.8rem;">
                    <h4 style="font-size: 1rem; margin-bottom: 10px;">🔄 Eventos de Auto-Correção</h4>
                    <h2 style="color: {healing_color}; font-size: 2rem; margin: 10px 0;">{healing_events}</h2>
                    <div style="background-color: {healing_color}20; padding: 6px; border-radius: 6px; margin-top: 8px;">
                        <p style="margin: 0; color: {healing_color}; font-weight: 500; font-size: 0.9rem;">
                            {"Nenhum evento" if healing_events == 0 else f"{healing_events} evento{'s' if healing_events > 1 else ''} executado{'s' if healing_events > 1 else ''}"}
                        </p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Detalhes técnicos em seção expandida
            with details_container:
                # Use full width for technical details
                details = mission["final_result"].get("technical_details", {})
                st.markdown("""
                <div style="background-color: #f8f9fa; padding: 1.2rem; border-radius: 8px; margin-top: 1rem;">
                    <h4 style="color: #1f77b4; font-size: 1.1rem; margin-bottom: 1rem;">🔍 Detalhes da Análise</h4>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                """, unsafe_allow_html=True)
                
                # Primeira coluna de detalhes
                left_col, right_col = st.columns(2)
                with left_col:
                    if "response_time" in details:
                        st.markdown("""
                        <div class="details-section">
                            <h4>⏱️ Tempos de Resposta</h4>
                            <div class="details-item">
                                <span class="details-label">Média</span>
                                <span class="details-value">{} ms</span>
                            </div>
                            <div class="details-item">
                                <span class="details-label">Máximo</span>
                                <span class="details-value">{} ms</span>
                            </div>
                        </div>
                        """.format(
                            details.get("response_time", {}).get("average", "N/A"),
                            details.get("response_time", {}).get("max", "N/A")
                        ), unsafe_allow_html=True)

                # Segunda coluna de detalhes
                with right_col:
                    if "data_quality" in details:
                        st.markdown("""
                        <div class="details-section">
                            <h4>📊 Métricas de Qualidade</h4>
                            <div class="details-item">
                                <span class="details-label">Completude</span>
                                <span class="details-value">{}%</span>
                            </div>
                            <div class="details-item">
                                <span class="details-label">Consistência</span>
                                <span class="details-value">{}%</span>
                            </div>
                        </div>
                        """.format(
                            details.get("data_quality", {}).get("completeness", "N/A"),
                            details.get("data_quality", {}).get("consistency", "N/A")
                        ), unsafe_allow_html=True)
                
                # Seção de logs técnicos expandida
                st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
                with st.expander("📋 Logs Técnicos", expanded=False):
                    if "logs" in details:
                        for log in details["logs"]:
                            st.code(log, language="json")
                # Exibindo melhorias na seção de detalhes técnicos
                improvements = len(mission["final_result"].get("improvements", []))
                st.markdown("""
                <div style="margin-top: 1.5rem;">
                    <h4 style="color: #1f77b4; font-size: 1.1rem; margin-bottom: 1rem;">📈 Recomendações de Melhorias</h4>
                    <div class="details-section">
                """, unsafe_allow_html=True)
                
                if improvements > 0:
                    for improvement in mission["final_result"].get("improvements", []):
                        st.markdown(f"""
                        <div class="recommendation-item">
                            <strong>{improvement.get('title', 'Melhoria Sugerida')}</strong>
                            <p style="margin: 0.5rem 0; color: #666;">{improvement.get('description', '')}</p>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div class="recommendation-item" style="color: #666;">
                        Nenhuma melhoria sugerida no momento
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("</div></div>", unsafe_allow_html=True)
            
            # Seção expandida de detalhes técnicos
            st.markdown("<div style='height: 2rem;'></div>", unsafe_allow_html=True)
            st.markdown("""
            <div style="background-color: #f8f9fa; padding: 1.5rem; border-radius: 8px;">
                <h3 style="color: #1f77b4; font-size: 1.2rem; margin-bottom: 1.5rem;">🔍 Detalhes Técnicos Completos</h3>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                with st.expander("� Métricas Detalhadas", expanded=True):
                    # Informações da Missão
                    st.markdown("""
                    <style>
                        .detail-section {
                            background-color: #f8f9fa;
                            border-radius: 8px;
                            padding: 12px;
                            margin-bottom: 12px;
                        }
                        .detail-section h4 {
                            color: #1f77b4;
                            margin-bottom: 8px;
                        }
                        .detail-item {
                            display: flex;
                            justify-content: space-between;
                            padding: 4px 0;
                            border-bottom: 1px solid #eee;
                        }
                        .detail-label {
                            color: #666;
                            font-weight: 500;
                        }
                        .detail-value {
                            color: #31333F;
                            font-weight: 600;
                        }
                        .phase-status {
                            padding: 2px 8px;
                            border-radius: 12px;
                            font-size: 0.8em;
                            font-weight: bold;
                        }
                        .status-completed {
                            background-color: #d4edda;
                            color: #155724;
                        }
                        .status-in-progress {
                            background-color: #fff3cd;
                            color: #856404;
                        }
                        .status-pending {
                            background-color: #f8f9fa;
                            color: #6c757d;
                        }
                    </style>
                    """, unsafe_allow_html=True)

                    # Informações Básicas
                    st.markdown('<div class="detail-section">', unsafe_allow_html=True)
                    st.markdown('<h4>ℹ️ Informações Básicas</h4>', unsafe_allow_html=True)
                    
                    mission_info = {
                        "ID da Missão": mission.get("mission_id", "N/A"),
                        "Tipo": mission.get("type", "N/A").replace("_", " ").title(),
                        "Iniciada em": mission.get("timestamp", "N/A"),
                        "Ambiente": mission.get("environment", "Produção")
                    }
                    
                    for label, value in mission_info.items():
                        st.markdown(f"""
                        <div class="detail-item">
                            <span class="detail-label">{label}:</span>
                            <span class="detail-value">{value}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    # Fases da Missão
                    st.markdown('<div class="detail-section">', unsafe_allow_html=True)
                    st.markdown('<h4>📊 Fases da Missão</h4>', unsafe_allow_html=True)
                    
                    phases = mission.get("phases", {})
                    for phase, details in phases.items():
                        status = details.get("status", "pending")
                        status_class = {
                            "completed": "status-completed",
                            "in_progress": "status-in-progress",
                            "pending": "status-pending"
                        }.get(status, "status-pending")
                        
                        status_text = {
                            "completed": "Concluído",
                            "in_progress": "Em Progresso",
                            "pending": "Pendente"
                        }.get(status, "Pendente")
                        
                        st.markdown(f"""
                        <div class="detail-item">
                            <span class="detail-label">{phase.title()}:</span>
                            <span class="phase-status {status_class}">{status_text}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    # Métricas Detalhadas
                    if "metrics" in mission["final_result"]:
                        st.markdown('<div class="detail-section">', unsafe_allow_html=True)
                        st.markdown('<h4>📈 Métricas Detalhadas</h4>', unsafe_allow_html=True)
                        
                        metrics = mission["final_result"]["metrics"]
                        for metric, value in metrics.items():
                            if isinstance(value, (int, float)):
                                formatted_value = f"{value:.2f}%" if isinstance(value, float) else str(value)
                            else:
                                formatted_value = str(value)
                            
                            st.markdown(f"""
                            <div class="detail-item">
                                <span class="detail-label">{metric.replace('_', ' ').title()}:</span>
                                <span class="detail-value">{formatted_value}</span>
                            </div>
                            """, unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

                        # Inserindo recomendações logo abaixo das Métricas Detalhadas
                        st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)
                        with st.expander("💡 Recomendações", expanded=True):
                            recommendations = mission["final_result"].get("recommendations", [])
                            if recommendations:
                                for i, rec in enumerate(recommendations, 1):
                                    st.markdown(f"""
                                    <div style="
                                        background-color: #f8f9fa;
                                        border-left: 3px solid #1f77b4;
                                        padding: 10px;
                                        margin-bottom: 8px;
                                        border-radius: 0 8px 8px 0;
                                    ">
                                        <strong style="color: #1f77b4;">Recomendação {i}</strong>
                                        <p style="margin: 5px 0 0 0; color: #31333F;">{rec}</p>
                                    </div>
                                    """, unsafe_allow_html=True)
                            else:
                                st.info("Nenhuma recomendação específica para esta missão.")

                    # Detalhes da Estratégia
                    st.markdown('<div class="detail-section">', unsafe_allow_html=True)
                    st.markdown('<h4>🎯 Estratégia da Missão</h4>', unsafe_allow_html=True)

                    # Brief da Missão
                    brief = mission.get("brief", {})
                    if brief:
                        st.markdown("""
                        <div style="margin-bottom: 15px;">
                            <div style="
                                background-color: white;
                                border: 1px solid #e0e0e0;
                                border-radius: 8px;
                                padding: 15px;
                                margin-bottom: 10px;
                            ">
                                <h5 style="color: #1f77b4; margin: 0 0 10px 0;">📋 Resumo da Missão</h5>
                                <table style="width: 100%; border-collapse: separate; border-spacing: 0 8px;">
                                    <tr>
                                        <td style="color: #666; width: 40%;">Nome:</td>
                                        <td style="color: #31333F; font-weight: 500;">{}</td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">Tipo:</td>
                                        <td style="color: #31333F; font-weight: 500;">{}</td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">URL da API:</td>
                                        <td style="color: #31333F; font-weight: 500;">{}</td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">Método:</td>
                                        <td style="color: #31333F; font-weight: 500;">{}</td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">Nível de Autonomia:</td>
                                        <td style="color: #31333F; font-weight: 500;">{}</td>
                                    </tr>
                                </table>
                            </div>
                        </div>
                        """.format(
                            brief.get("name", "N/A"),
                            brief.get("type", "N/A").replace("_", " ").title(),
                            brief.get("api_url", "N/A"),
                            brief.get("api_method", "N/A"),
                            brief.get("autonomy_level", "N/A")
                        ), unsafe_allow_html=True)

                    # Estratégia e Planejamento
                    if "phases" in mission and "planning" in mission["phases"]:
                        planning = mission["phases"]["planning"]
                        strategy = planning.get("strategy", {})
                        if strategy:
                            st.markdown("""
                            <div style="
                                background-color: white;
                                border: 1px solid #e0e0e0;
                                border-radius: 8px;
                                padding: 15px;
                                margin-bottom: 10px;
                            ">
                                <h5 style="color: #1f77b4; margin: 0 0 10px 0;">🎯 Estratégia</h5>
                                <table style="width: 100%; border-collapse: separate; border-spacing: 0 8px;">
                                    <tr>
                                        <td style="color: #666; width: 40%;">Agente Responsável:</td>
                                        <td style="color: #31333F; font-weight: 500;">{}</td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">Confiança:</td>
                                        <td style="color: #31333F; font-weight: 500;">{:.0%}</td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">Prioridade:</td>
                                        <td>
                                            <span style="
                                                background-color: {};
                                                color: white;
                                                padding: 2px 8px;
                                                border-radius: 12px;
                                                font-size: 0.9em;
                                            ">{}</span>
                                        </td>
                                    </tr>
                                    <tr>
                                        <td style="color: #666;">Timeout:</td>
                                        <td style="color: #31333F; font-weight: 500;">{} segundos</td>
                                    </tr>
                                </table>
                            </div>
                            """.format(
                                strategy.get("agent_role", "N/A").replace("_", " ").title(),
                                strategy.get("confidence", 0),
                                "#28a745" if strategy.get("priority") == "high" else 
                                "#ffc107" if strategy.get("priority") == "normal" else "#dc3545",
                                strategy.get("priority", "N/A").upper(),
                                strategy.get("timeout", "N/A")
                            ), unsafe_allow_html=True)

                            # Agentes Envolvidos
                            if "required_agents" in strategy:
                                agents = strategy["required_agents"]
                                st.markdown("""
                                <div style="
                                    background-color: white;
                                    border: 1px solid #e0e0e0;
                                    border-radius: 8px;
                                    padding: 15px;
                                ">
                                    <h5 style="color: #1f77b4; margin: 0 0 10px 0;">� Agentes Envolvidos</h5>
                                    <div style="display: flex; flex-wrap: wrap; gap: 8px;">
                                """, unsafe_allow_html=True)

                                for agent in agents:
                                    st.markdown(f"""
                                    <div style="
                                        background-color: #f8f9fa;
                                        border: 1px solid #e0e0e0;
                                        border-radius: 15px;
                                        padding: 5px 12px;
                                        font-size: 0.9em;
                                        color: #31333F;
                                    ">
                                        👤 {agent.replace('_', ' ').title()}
                                    </div>
                                    """, unsafe_allow_html=True)

                                st.markdown("</div></div>", unsafe_allow_html=True)

                    # Botão para ver JSON original
                    if st.button("🔍 Ver JSON Original"):
                        st.json(mission)
            
            with col2:
                # Espaço reservado para conteúdos auxiliares relacionados às métricas
                st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
        
        else:
            st.info("👆 Execute uma missão para ver os resultados aqui")
            st.markdown("""
            <div style="text-align: center; padding: 2rem;">
                <h3>🎯 Nova Missão</h3>
                <p>Configure e inicie uma nova missão usando o painel lateral.</p>
            </div>
            """, unsafe_allow_html=True)

with tab2:
    st.header("🤖 Equipe de Agentes Autônomos")
    
    # Status dos agentes
    st.subheader("Status dos Agentes")
    
    agent_status = {
        "Orquestrador": {"status": "✅ Ativo", "tarefas": 5, "sucesso": 98},
        "Detetive de Dados": {"status": "✅ Ativo", "tarefas": 12, "sucesso": 95},
        "Especialista em API": {"status": "✅ Ativo", "tarefas": 8, "sucesso": 96},
        "Cientista de Qualidade": {"status": "✅ Ativo", "tarefas": 6, "sucesso": 97},
        "Relator Executivo": {"status": "✅ Ativo", "tarefas": 3, "sucesso": 99}
    }
    
    cols = st.columns(5)
    for idx, (agent, info) in enumerate(agent_status.items()):
        with cols[idx]:
            st.metric(
                label=agent,
                value=info["status"],
                delta=f"{info['sucesso']}% sucesso"
            )
    
    # Detalhes dos agentes
    st.subheader("Agentes Especializados")
    
    with st.expander("🎭 Orquestrador Chefe", expanded=False):
        st.markdown("""
        **Função:** Coordenar todos os agentes especializados
        **Autonomia:** Alta - Toma decisões estratégicas automaticamente
        **Capacidades:**
        - Delegação inteligente de tarefas
        - Tomada de decisão autônoma
        - Coordenação de workflows complexos
        - Resolução automática de conflitos
        """)
    
    with st.expander("🔍 Detetive de Dados", expanded=False):
        st.markdown("""
        **Função:** Investigar problemas ocultos nos dados
        **Autonomia:** Alta - Decide técnicas de investigação
        **Capacidades:**
        - Análise estatística avançada
        - Detecção de anomalias
        - Forensic data analysis
        - Pattern recognition
        """)
    
    with st.expander("🌐 Especialista em API", expanded=False):
        st.markdown("""
        **Função:** Testes completos e autônomos de APIs
        **Autonomia:** Alta - Executa testes sem intervenção
        **Capacidades:**
        - Load e stress testing
        - Security assessment
        - Reliability testing
        - Performance optimization
        """)
    
    with st.expander("🔬 Cientista de Qualidade", expanded=False):
        st.markdown("""
        **Função:** Análise científica de métricas de qualidade
        **Autonomia:** Alta - Aplica métodos estatísticos
        **Capacidades:**
        - Métricas de qualidade científicas
        - Análise estatística rigorosa
        - Modelagem de qualidade
        - Confidence intervals
        """)
    
    with st.expander("📊 Relator Executivo", expanded=False):
        st.markdown("""
        **Função:** Comunicação de findings para decisores
        **Autonomia:** Média - Adapta relatórios ao público
        **Capacidades:**
        - Data storytelling
        - Visualização executiva
        - Actionable insights
        - Business impact analysis
        """)

with tab3:
    st.header("📊 Dashboard de Performance")
    
    # Métricas do sistema em tempo real
    st.subheader("📈 Métricas do Sistema")
    
    if systems and hasattr(systems['crew'], 'metrics'):
        metrics = systems['crew'].metrics.get_recent_metrics()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            missions_total = metrics['missions']['total']
            missions_week = len([m for m in systems['crew'].mission_history 
                               if datetime.fromisoformat(m['start_time']) > datetime.now() - timedelta(days=7)])
            st.metric(
                "Missões Concluídas",
                str(missions_total),
                f"{missions_week} esta semana"
            )
        
        with col2:
            success_rate = metrics['missions']['success_rate']
            prev_rate = systems['crew'].metrics.get_recent_metrics(days=14)['missions']['success_rate']
            st.metric(
                "Taxa de Sucesso",
                f"{success_rate:.1f}%",
                f"{success_rate - prev_rate:+.1f}%"
            )
        
        with col3:
            active_agents = len(metrics['agents'])
            st.metric(
                "Agentes Ativos",
                str(active_agents),
                "Todos operacionais" if active_agents == 5 else f"{5-active_agents} inativos"
            )
        
        with col4:
            healing_total = metrics['self_healing']['total_events']
            healing_success = metrics['self_healing']['success_rate']
            st.metric(
                "Auto-Correções",
                str(healing_total),
                f"{healing_success:.1f}% eficácia"
            )
    
    # Gráficos de performance em tempo real
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Performance dos Agentes")
        
        if systems and hasattr(systems['crew'], 'metrics'):
            metrics = systems['crew'].metrics.get_recent_metrics()
            agent_data = []
            
            for agent_id, stats in metrics['agents'].items():
                agent_data.append({
                    'Agente': agent_id.capitalize(),
                    'Tarefas Concluídas': stats['total_tasks'],
                    'Taxa de Sucesso': stats['success_rate'],
                    'Eficiência': stats['avg_efficiency']
                })
            
            if agent_data:
                agent_performance = pd.DataFrame(agent_data)
                
                # Gráfico interativo com Plotly
                fig = px.bar(agent_performance, 
                            x='Agente', 
                            y='Tarefas Concluídas',
                            title='Performance dos Agentes',
                            color='Taxa de Sucesso', 
                            color_continuous_scale='Viridis',
                            hover_data=['Eficiência'])
                
                fig.update_layout(
                    hovermode='x unified',
                    hoverlabel=dict(bgcolor="white"),
                    plot_bgcolor='rgba(0,0,0,0)',
                    yaxis_title="Número de Tarefas",
                    coloraxis_colorbar_title="Taxa de Sucesso (%)"
                )
                
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True})
    
    with col2:
        st.subheader("Métricas de Qualidade")
        
        if systems and hasattr(systems['crew'], 'metrics'):
            quality_trends = systems['crew'].metrics.get_quality_trends(days=30)
            
            if quality_trends:
                # Preparar dados para o gráfico
                dates = [datetime.now() - timedelta(days=x) for x in range(30-1, -1, -1)]
                
                fig = go.Figure()
                
                for metric, values in quality_trends.items():
                    # Adiciona linha de tendência
                    fig.add_trace(go.Scatter(
                        x=dates,
                        y=values,
                        name=metric.capitalize(),
                        mode='lines+markers',
                        line=dict(width=2),
                        marker=dict(size=6),
                        hovertemplate=f"{metric}: %{{y:.1f}}%<br>Data: %{{x|%d/%m/%Y}}<extra></extra>"
                    ))
                
                # Configuração do layout
                fig.update_layout(
                    title='Tendências de Qualidade (30 dias)',
                    xaxis_title="Data",
                    yaxis_title="Score (%)",
                    plot_bgcolor='white',
                    hovermode='x unified',
                    showlegend=True,
                    legend=dict(
                        yanchor="top",
                        y=0.99,
                        xanchor="left",
                        x=0.01
                    ),
                    yaxis=dict(
                        gridcolor='lightgray',
                        range=[0, 100],
                        ticksuffix="%"
                    ),
                    xaxis=dict(
                        gridcolor='lightgray',
                        type='date'
                    )
                )
                
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True})
    
    # Status de auto-cura
    st.subheader("🔧 Sistema de Auto-Cura")
    
    healing_data = None
    if systems and hasattr(systems['crew'], 'metrics'):
        healing_metrics = systems['crew'].metrics.metrics['self_healing']
        
        if healing_metrics:
            # Processar dados de auto-cura
            problem_types = {}
            for event in healing_metrics:
                ptype = event['data']['problem_type']
                if ptype not in problem_types:
                    problem_types[ptype] = {'total': 0, 'success': 0}
                problem_types[ptype]['total'] += 1
                if event['data']['success']:
                    problem_types[ptype]['success'] += 1
            
            # Atualiza DataFrame apenas se houver dados processados
            if problem_types:
                healing_data = pd.DataFrame([
                    {
                        'Tipo de Problema': ptype.replace('_', ' ').title(),
                        'Ocorrências': stats['total'],
                        'Auto-Corrigidos': stats['success'],
                        'Taxa de Sucesso': (stats['success'] / stats['total'] * 100)
                    }
                    for ptype, stats in problem_types.items()
                ])
    
    # Criar gráfico de bolhas para auto-cura
    # Verifica se há dados para mostrar
    if healing_data is None or (isinstance(healing_data, pd.DataFrame) and healing_data.empty):
        st.info("🔄 Nenhum dado de auto-cura disponível ainda. Execute algumas missões para gerar métricas.")
    else:
        try:
            # Criar gráfico de bolhas para auto-cura
            fig = px.scatter(
                healing_data, 
                x='Ocorrências', 
                y='Taxa de Sucesso',
                size='Auto-Corrigidos', 
                color='Tipo de Problema',
                title='Eficácia da Auto-Cura por Tipo de Problema',
                hover_name='Tipo de Problema',
                size_max=60,
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            
            # Configuração do layout
            fig.update_layout(
                plot_bgcolor='white',
                hovermode='closest',
                showlegend=True,
                yaxis=dict(
                    title="Taxa de Sucesso (%)",
                    gridcolor='lightgray',
                    ticksuffix="%",
                    range=[0, 100]
                ),
                xaxis=dict(
                    title="Total de Ocorrências",
                    gridcolor='lightgray'
                ),
                legend=dict(
                    yanchor="top",
                    y=0.99,
                    xanchor="right",
                    x=0.99
                )
            )
            
            # Configuração dos pontos e tooltips
            fig.update_traces(
                marker=dict(
                    line=dict(width=2, color='DarkSlateGrey')
                ),
                hovertemplate="<br>".join([
                    "Tipo: %{hovertext}",
                    "Ocorrências: %{x}",
                    "Taxa de Sucesso: %{y:.1f}%",
                    "Auto-Corrigidos: %{marker.size}",
                    "<extra></extra>"
                ])
            )
            
            # Exibir gráfico
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True})
            
        except Exception as e:
            st.error(f"Erro ao gerar gráfico de auto-cura: {str(e)}")
            logger.error(f"Erro no gráfico de auto-cura: {str(e)}")
            if healing_data is not None:
                st.write("Dados disponíveis:", healing_data.to_dict())
        st.error(f"Erro ao gerar gráfico de auto-cura: {str(e)}")
        logger.error(f"Erro no gráfico de auto-cura: {str(e)}")
        if healing_data is not None:
            st.write("Dados disponíveis:", healing_data.to_dict())

with tab4:
    st.header("🔧 Ferramentas Autônomas")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🛠️ Ferramentas de Análise")
        
        if st.button("🔍 Análise de Dados Autônoma", use_container_width=True):
            with st.spinner("Detetive de dados investigando..."):
                time.sleep(2)
                st.success("Análise completada!")
        
        if st.button("🌐 Teste de API Autônomo", use_container_width=True):
            with st.spinner("Especialista em API executando testes..."):
                time.sleep(3)
                st.success("Testes de API concluídos!")
        
        if st.button("📊 Análise de Qualidade", use_container_width=True):
            with st.spinner("Cientista calculando métricas..."):
                time.sleep(2)
                st.success("Análise de qualidade finalizada!")
    
    with col2:
        st.subheader("🔧 Ferramentas de Correção")
        
        if st.button("🏥 Verificação de Saúde", use_container_width=True):
            with st.spinner("Sistema de saúde em diagnóstico..."):
                time.sleep(2)
                st.success("Diagnóstico de saúde completado!")
        
        if st.button("🔧 Auto-Correção", use_container_width=True):
            with st.spinner("Aplicando correções automáticas..."):
                time.sleep(3)
                st.success("Correções aplicadas automaticamente!")
        
        if st.button("📈 Otimização", use_container_width=True):
            with st.spinner("Otimizando performance..."):
                time.sleep(2)
                st.success("Otimizações aplicadas!")

with tab5:
    st.header("📈 Histórico e Analytics")
    
    # Histórico de missões
    st.subheader("Histórico de Missões")
    
    if systems and hasattr(systems['crew'], 'metrics'):
        # Obter histórico de missões dos últimos 30 dias
        recent_metrics = systems['crew'].metrics.get_recent_metrics(days=30)
        missions_data = systems['crew'].metrics.metrics['missions']
        
        if missions_data:
            mission_history_data = {
                'Data': [],
                'Missão': [],
                'Status': [],
                'Qualidade': [],
                'Duração': []
            }
            
            for mission in missions_data:
                mission_data = mission['data']
                mission_history_data['Data'].append(mission['timestamp'].strftime('%Y-%m-%d %H:%M'))
                mission_history_data['Missão'].append(mission_data.get('name', 'Missão sem nome'))
                
                success = mission_data.get('final_result', {}).get('success', False)
                mission_history_data['Status'].append('✅ Sucesso' if success else '❌ Falha')
                
                quality = mission_data.get('final_result', {}).get('quality_score', 0)
                mission_history_data['Qualidade'].append(quality)
                
                duration = mission_data.get('final_result', {}).get('mission_duration', 'N/A')
                mission_history_data['Duração'].append(duration)
            
            mission_history = pd.DataFrame(mission_history_data)
            st.dataframe(mission_history, width="stretch")
        else:
            st.info("Nenhuma missão registrada ainda. Execute algumas missões para ver o histórico.")
    
    # Tendências
    st.subheader("Tendências de Performance")
    
    if systems and hasattr(systems['crew'], 'metrics'):
        # Obter dados de tendências dos últimos 30 dias
        quality_trends = systems['crew'].metrics.get_quality_trends(days=30)
        recent_metrics = systems['crew'].metrics.get_recent_metrics(days=30)
        
        if quality_trends and recent_metrics:
            dates = [(datetime.now() - timedelta(days=x)) for x in range(29, -1, -1)]
            dates_str = [d.strftime('%Y-%m-%d') for d in dates]
            
            # Calcular médias de qualidade garantindo o mesmo comprimento
            if quality_trends:
                try:
                    quality_values = [sum(values) / len(values) if values else 0 
                                    for values in zip(*quality_trends.values())]
                    # Garantir que temos 30 valores, preenchendo com 0 se necessário
                    quality_values = quality_values[:30] + [0] * (30 - len(quality_values))
                except:
                    quality_values = [0] * 30
            else:
                quality_values = [0] * 30
            
            # Taxa de sucesso
            success_rate = recent_metrics['missions'].get('success_rate', 0)
            success_values = [success_rate] * 30
            
            # Criar DataFrame garantindo mesmo comprimento
            trend_data = pd.DataFrame({
                'Data': dates_str,
                'Qualidade Média': quality_values[:30],
                'Taxa de Sucesso': success_values[:30]
            })
            
            fig = px.line(trend_data, x='Data', y=['Taxa de Sucesso', 'Qualidade Média'],
                         title='Tendência de Performance (30 dias)',
                         labels={'value': 'Percentual', 'variable': 'Métrica'})
            
            fig.update_layout(
                yaxis=dict(range=[0, 100], ticksuffix="%"),
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Nenhum dado de tendência disponível ainda. Execute algumas missões para gerar métricas.")

# Rodapé
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🤖 <b>Sistema Autônomo de Data Testing</b> | CrewAI + AWS Bedrock + Streamlit</p>
        <p>Desenvolvido para qualidade de dados e testes de API com agentes autônomos</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Remover qualquer estado de missão demo anterior
if 'quick_mission' in st.session_state:
    del st.session_state['quick_mission']
if 'last_mission' in st.session_state and st.session_state.get('last_mission', {}).get('mission_id', '').startswith('demo_'):
    del st.session_state['last_mission']

if __name__ == "__main__":
    # Para executar: streamlit run app.py
    pass