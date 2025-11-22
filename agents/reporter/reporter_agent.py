import json
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from datetime import datetime
from config.config import REPORTS_DIR, THRESHOLDS, THRESHOLD_ORDER
import pandas as pd

class ReporterAgent:
    """Agent responsible for generating reports and visualizations"""
    
    def __init__(self):
        self.reports_dir = REPORTS_DIR
        self.metrics = {
            'phases': [],
            'vulnerability_counts': [],
            'reduction_percentages': []
        }
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
        
        # Add these new attributes
        self.actual_initial_total = None
        self.actual_final_total = None
        
    def add_scan_result(self, phase, threshold, before_count, after_count):
        """Add scan result for tracking"""
        reduction = 0
        if before_count > 0:
            reduction = ((before_count - after_count) / before_count) * 100
        
        self.metrics['phases'].append(f"{phase}\n{threshold}")
        self.metrics['vulnerability_counts'].append({
            'before': before_count,
            'after': after_count
        })
        self.metrics['reduction_percentages'].append(reduction)
        
        print(f"\n {phase.upper()} - {threshold.replace('_', ' ').upper()}")
        print(f"   Before: {before_count} vulnerabilities")
        print(f"   After:  {after_count} vulnerabilities")
        print(f"   Reduced: {before_count - after_count} ({reduction:.1f}%)")
    
    def generate_vulnerability_trend_chart(self, output_file=None):
        """Generate line chart showing vulnerability reduction trend"""
        if not self.metrics['phases']:
            print(" No data to visualize")
            return None
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"vulnerability_trend_{timestamp}.png"
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        phases = self.metrics['phases']
        before_counts = [vc['before'] for vc in self.metrics['vulnerability_counts']]
        after_counts = [vc['after'] for vc in self.metrics['vulnerability_counts']]
        
        x = range(len(phases))
        
        # Plot lines
        ax.plot(x, before_counts, marker='o', linewidth=2, markersize=8, 
                label='Before Fix', color='#e74c3c', linestyle='--')
        ax.plot(x, after_counts, marker='o', linewidth=2, markersize=8, 
                label='After Fix', color='#27ae60')
        
        # Fill area between
        ax.fill_between(x, before_counts, after_counts, alpha=0.3, color='#3498db')
        
        # Annotations
        for i, (before, after) in enumerate(zip(before_counts, after_counts)):
            reduction = before - after
            if reduction > 0:
                ax.annotate(f'-{reduction}', 
                           xy=(i, (before + after) / 2),
                           ha='center', va='center',
                           bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.7),
                           fontsize=9, fontweight='bold')
        
        ax.set_xlabel('Phase & Threshold', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Vulnerabilities', fontsize=12, fontweight='bold')
        ax.set_title('Vulnerability Reduction Trend Across Phases', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(phases, rotation=45, ha='right')
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f" Trend chart saved to: {output_file}")
        return output_file
    
    def generate_reduction_bar_chart(self, output_file=None):
        """Generate bar chart showing reduction percentages"""
        if not self.metrics['phases']:
            print(" No data to visualize")
            return None
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"reduction_percentages_{timestamp}.png"
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        phases = self.metrics['phases']
        reductions = self.metrics['reduction_percentages']
        
        colors = ['#27ae60' if r > 0 else '#e74c3c' for r in reductions]
        bars = ax.bar(range(len(phases)), reductions, color=colors, alpha=0.7, edgecolor='black')
        
        # Add value labels on bars
        for i, (bar, reduction) in enumerate(zip(bars, reductions)):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{reduction:.1f}%',
                   ha='center', va='bottom' if height > 0 else 'top',
                   fontsize=10, fontweight='bold')
        
        ax.set_xlabel('Phase & Threshold', fontsize=12, fontweight='bold')
        ax.set_ylabel('Reduction Percentage (%)', fontsize=12, fontweight='bold')
        ax.set_title('Vulnerability Reduction by Phase', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(range(len(phases)))
        ax.set_xticklabels(phases, rotation=45, ha='right')
        ax.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f" Reduction chart saved to: {output_file}")
        return output_file
    
    def generate_phase_comparison_chart(self, output_file=None):
        """Generate grouped bar chart comparing before/after across phases"""
        if not self.metrics['phases']:
            print(" No data to visualize")
            return None
        
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"phase_comparison_{timestamp}.png"
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        phases = self.metrics['phases']
        before_counts = [vc['before'] for vc in self.metrics['vulnerability_counts']]
        after_counts = [vc['after'] for vc in self.metrics['vulnerability_counts']]
        
        x = range(len(phases))
        width = 0.35
        
        bars1 = ax.bar([i - width/2 for i in x], before_counts, width, 
                       label='Before Fix', color='#e74c3c', alpha=0.8)
        bars2 = ax.bar([i + width/2 for i in x], after_counts, width, 
                       label='After Fix', color='#27ae60', alpha=0.8)
        
        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('Phase & Threshold', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Vulnerabilities', fontsize=12, fontweight='bold')
        ax.set_title('Before vs After Comparison by Phase', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(phases, rotation=45, ha='right')
        ax.legend(loc='upper right', fontsize=10)
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f" Comparison chart saved to: {output_file}")
        return output_file
    
    def generate_summary_report(self, output_file=None):
        """Generate comprehensive text summary report"""
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.reports_dir / f"summary_report_{timestamp}.txt"
        
        if not self.metrics['vulnerability_counts']:
            print(" No data to report")
            return None
        
        # Use actual totals if provided, otherwise calculate from metrics
        if self.actual_initial_total is not None and self.actual_final_total is not None:
            total_before = self.actual_initial_total
            total_after = self.actual_final_total
        else:
            # Fallback to old calculation
            total_before = self.metrics['vulnerability_counts'][0]['before']
            total_after = self.metrics['vulnerability_counts'][-1]['after']
        
        total_fixed = total_before - total_after
        overall_reduction = (total_fixed / total_before * 100) if total_before > 0 else 0
        
        report = []
        report.append("="*70)
        report.append("ASR 2.0 - AUTOMATED SECURITY REMEDIATION REPORT")
        report.append("="*70)
        report.append(f"\nReport Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"\n{'='*70}")
        report.append("\nOVERALL SUMMARY")
        report.append(f"{'='*70}")
        report.append(f"Total Vulnerabilities (Initial):  {total_before}")
        report.append(f"Total Vulnerabilities (Final):    {total_after}")
        report.append(f"Total Fixed:                       {total_fixed}")
        report.append(f"Overall Reduction:                 {overall_reduction:.2f}%")
        
        report.append(f"\n{'='*70}")
        report.append("PHASE-BY-PHASE BREAKDOWN")
        report.append(f"{'='*70}")
        
        for i, phase in enumerate(self.metrics['phases']):
            before = self.metrics['vulnerability_counts'][i]['before']
            after = self.metrics['vulnerability_counts'][i]['after']
            reduction = self.metrics['reduction_percentages'][i]
            
            report.append(f"\n{i+1}. {phase}")
            report.append(f"   Before: {before:>4} | After: {after:>4} | Reduced: {before-after:>3} ({reduction:>5.1f}%)")
        
        report.append(f"\n{'='*70}")
        report.append("END OF REPORT")
        report.append(f"{'='*70}\n")
        
        # Save report
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))
        
        # Also print to console
        print('\n'.join(report))
        
        print(f" Summary report saved to: {output_file}")
        return output_file
    
    def generate_all_reports(self):
        """Generate all reports and visualizations"""
        print("\n" + "="*60)
        print(" GENERATING COMPREHENSIVE REPORTS")
        print("="*60)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Generate all charts
        self.generate_vulnerability_trend_chart()
        self.generate_reduction_bar_chart()
        self.generate_phase_comparison_chart()
        self.generate_summary_report()
        
        print("\n All reports generated successfully!")
        return True

# Test the reporter
if __name__ == "__main__":
    reporter = ReporterAgent()
    print("\n Testing Reporter Agent...")
    
    # Simulate some test data
    print("\n Adding sample data...")
    reporter.add_scan_result('dependency', 'small_scale', 34, 20)
    reporter.add_scan_result('dependency', 'medium_scale', 20, 10)
    reporter.add_scan_result('dependency', 'large_scale', 10, 5)
    
    # Generate reports
    reporter.generate_all_reports()
    
    print("\n Reporter Agent test complete!")