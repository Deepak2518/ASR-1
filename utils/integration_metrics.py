"""
Integration Metrics Tracker for Multi-Agent System
Measures communication, collaboration, and integration quality between agents
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import matplotlib.pyplot as plt
import seaborn as sns
from config.config import REPORTS_DIR

class AgentIntegrationMetrics:
    """Track and analyze integration quality between agents"""
    
    def __init__(self):
        self.metrics = {
            'agent_interactions': [],
            'data_handoffs': [],
            'decision_dependencies': [],
            'error_propagation': [],
            'workflow_efficiency': {}
        }
        self.start_time = datetime.now()
        
    def log_interaction(self, from_agent: str, to_agent: str, 
                       data_type: str, data_size: int, success: bool):
        """Log interaction between two agents"""
        self.metrics['agent_interactions'].append({
            'timestamp': datetime.now().isoformat(),
            'from': from_agent,
            'to': to_agent,
            'data_type': data_type,
            'data_size': data_size,
            'success': success
        })
    
    def log_data_handoff(self, from_agent: str, to_agent: str, 
                        handoff_type: str, quality_score: float):
        """Log data quality during handoff"""
        self.metrics['data_handoffs'].append({
            'timestamp': datetime.now().isoformat(),
            'from': from_agent,
            'to': to_agent,
            'type': handoff_type,
            'quality_score': quality_score  # 0-1 scale
        })
    
    def log_decision_dependency(self, dependent_agent: str, 
                               depends_on_agent: str, decision_type: str):
        """Log when one agent's decision depends on another's output"""
        self.metrics['decision_dependencies'].append({
            'timestamp': datetime.now().isoformat(),
            'dependent': dependent_agent,
            'depends_on': depends_on_agent,
            'decision_type': decision_type
        })
    
    def calculate_integration_score(self) -> Dict[str, float]:
        """Calculate overall integration quality score"""
        
        # 1. Communication Efficiency (successful interactions / total)
        total_interactions = len(self.metrics['agent_interactions'])
        successful = sum(1 for i in self.metrics['agent_interactions'] if i['success'])
        communication_score = successful / total_interactions if total_interactions > 0 else 0
        
        # 2. Data Quality Score (average handoff quality)
        handoffs = self.metrics['data_handoffs']
        data_quality_score = sum(h['quality_score'] for h in handoffs) / len(handoffs) if handoffs else 0
        
        # 3. Dependency Coverage (all agents participate)
        unique_agents = set()
        for dep in self.metrics['decision_dependencies']:
            unique_agents.add(dep['dependent'])
            unique_agents.add(dep['depends_on'])
        dependency_coverage = len(unique_agents) / 4  # We have 4 agents
        
        # 4. Error Resilience (1 - error propagation rate)
        errors = self.metrics['error_propagation']
        error_rate = len(errors) / total_interactions if total_interactions > 0 else 0
        error_resilience = 1 - error_rate
        
        # 5. Overall Integration Score (weighted average)
        overall_score = (
            communication_score * 0.3 +
            data_quality_score * 0.3 +
            dependency_coverage * 0.2 +
            error_resilience * 0.2
        )
        
        return {
            'communication_efficiency': round(communication_score * 100, 2),
            'data_quality': round(data_quality_score * 100, 2),
            'dependency_coverage': round(dependency_coverage * 100, 2),
            'error_resilience': round(error_resilience * 100, 2),
            'overall_integration_score': round(overall_score * 100, 2)
        }
    
    def generate_interaction_graph(self, output_file=None):
        """Generate agent interaction flow diagram"""
        if output_file is None:
            output_file = REPORTS_DIR / f"agent_interaction_graph_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        # Count interactions between agents
        interaction_matrix = {}
        for interaction in self.metrics['agent_interactions']:
            key = f"{interaction['from']} → {interaction['to']}"
            interaction_matrix[key] = interaction_matrix.get(key, 0) + 1
        
        # Create visualization
        fig, ax = plt.subplots(figsize=(12, 8))
        
        agents = ['Scanner', 'Analyzer', 'Fixer', 'Reporter']
        
        # Create matrix for heatmap
        import numpy as np
        matrix = np.zeros((4, 4))
        
        agent_map = {
            'scanner': 0, 'analyzer': 1, 'fixer': 2, 'reporter': 3
        }
        
        for interaction in self.metrics['agent_interactions']:
            from_idx = agent_map.get(interaction['from'].lower(), -1)
            to_idx = agent_map.get(interaction['to'].lower(), -1)
            if from_idx >= 0 and to_idx >= 0:
                matrix[from_idx][to_idx] += 1
        
        sns.heatmap(matrix, annot=True, fmt='g', cmap='YlOrRd', 
                   xticklabels=agents, yticklabels=agents, ax=ax)
        ax.set_title('Agent Interaction Heatmap', fontsize=16, fontweight='bold')
        ax.set_xlabel('To Agent', fontsize=12)
        ax.set_ylabel('From Agent', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f" Agent interaction heatmap saved to: {output_file}")
        return output_file
    
    def generate_data_flow_diagram(self, output_file=None):
        """Generate data flow quality diagram"""
        if output_file is None:
            output_file = REPORTS_DIR / f"data_flow_quality_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        
        handoffs = self.metrics['data_handoffs']
        
        if not handoffs:
            print(" No data handoffs to visualize")
            return None
        
        # Group by handoff type
        handoff_quality = {}
        for h in handoffs:
            handoff_type = f"{h['from']} → {h['to']}"
            if handoff_type not in handoff_quality:
                handoff_quality[handoff_type] = []
            handoff_quality[handoff_type].append(h['quality_score'] * 100)
        
        # Create bar chart
        fig, ax = plt.subplots(figsize=(14, 6))
        
        types = list(handoff_quality.keys())
        avg_quality = [sum(scores)/len(scores) for scores in handoff_quality.values()]
        
        colors = ['#2ecc71' if q >= 80 else '#f39c12' if q >= 60 else '#e74c3c' for q in avg_quality]
        
        bars = ax.bar(range(len(types)), avg_quality, color=colors, alpha=0.7, edgecolor='black')
        
        ax.set_xticks(range(len(types)))
        ax.set_xticklabels(types, rotation=45, ha='right')
        ax.set_ylabel('Data Quality Score (%)', fontsize=12, fontweight='bold')
        ax.set_title('Data Handoff Quality Between Agents', fontsize=16, fontweight='bold')
        ax.set_ylim(0, 100)
        ax.axhline(y=80, color='green', linestyle='--', linewidth=1, alpha=0.5, label='Excellent (80%)')
        ax.axhline(y=60, color='orange', linestyle='--', linewidth=1, alpha=0.5, label='Good (60%)')
        ax.legend()
        
        # Add value labels
        for bar, val in zip(bars, avg_quality):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.1f}%', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f" Data flow quality chart saved to: {output_file}")
        return output_file
    
    def generate_integration_report(self, output_file=None):
        """Generate comprehensive integration analysis report"""
        if output_file is None:
            output_file = REPORTS_DIR / f"integration_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        scores = self.calculate_integration_score()
        
        report = []
        report.append("="*80)
        report.append("MULTI-AGENT INTEGRATION QUALITY REPORT")
        report.append("="*80)
        report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Analysis Duration: {(datetime.now() - self.start_time).total_seconds():.2f} seconds")
        
        report.append(f"\n{'='*80}")
        report.append("INTEGRATION QUALITY METRICS")
        report.append(f"{'='*80}")
        
        report.append(f"\n1. Communication Efficiency:    {scores['communication_efficiency']:.2f}%")
        report.append(f"   └─ Measures successful message passing between agents")
        
        report.append(f"\n2. Data Quality Score:          {scores['data_quality']:.2f}%")
        report.append(f"   └─ Measures quality of data during agent handoffs")
        
        report.append(f"\n3. Dependency Coverage:         {scores['dependency_coverage']:.2f}%")
        report.append(f"   └─ Measures how well agents collaborate on decisions")
        
        report.append(f"\n4. Error Resilience:            {scores['error_resilience']:.2f}%")
        report.append(f"   └─ Measures system's ability to handle errors gracefully")
        
        report.append(f"\n{'-'*80}")
        report.append(f"OVERALL INTEGRATION SCORE:      {scores['overall_integration_score']:.2f}%")
        report.append(f"{'-'*80}")
        
        # Interpretation
        overall = scores['overall_integration_score']
        if overall >= 90:
            rating = "EXCELLENT - Highly integrated system"
        elif overall >= 75:
            rating = "GOOD - Well-integrated system"
        elif overall >= 60:
            rating = "FAIR - Moderate integration"
        else:
            rating = "NEEDS IMPROVEMENT - Low integration quality"
        
        report.append(f"\nIntegration Rating: {rating}")
        
        report.append(f"\n{'='*80}")
        report.append("DETAILED STATISTICS")
        report.append(f"{'='*80}")
        
        report.append(f"\nTotal Agent Interactions:       {len(self.metrics['agent_interactions'])}")
        report.append(f"Successful Interactions:        {sum(1 for i in self.metrics['agent_interactions'] if i['success'])}")
        report.append(f"Data Handoffs:                  {len(self.metrics['data_handoffs'])}")
        report.append(f"Decision Dependencies:          {len(self.metrics['decision_dependencies'])}")
        
        report.append(f"\n{'='*80}")
        report.append("END OF REPORT")
        report.append(f"{'='*80}\n")
        
        # Save report
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
        
        print('\n'.join(report))
        print(f" Integration report saved to: {output_file}")
        return output_file
    
    def save_metrics(self, output_file=None):
        """Save raw metrics to JSON"""
        if output_file is None:
            output_file = REPORTS_DIR / f"integration_metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.metrics, f, indent=2)
        
        print(f" Raw integration metrics saved to: {output_file}")
        return output_file


# Global instance
integration_tracker = AgentIntegrationMetrics()