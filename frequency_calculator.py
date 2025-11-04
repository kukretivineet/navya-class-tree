#!/usr/bin/env python3
"""
Frequency Calculator for NAV Classification Trees

Annotates tree structures with patient counts and frequencies for each branch value.

Example output:
  laterality:
    - Left (3 patients, 42.9%)
    - Right (3 patients, 42.9%)
    - Bilateral (1 patient, 14.2%)
"""

import json
from typing import Dict, List, Any
from collections import defaultdict, Counter
from pathlib import Path

from pipeline_utils import (
    PipelineConfig,
    load_json_file,
    save_json_file,
    count_field_values,
    analyze_field_coverage,
    get_timestamp,
    print_section_header,
    format_percentage
)


class FrequencyCalculator:
    """Calculate and add patient frequencies to tree structure"""

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.nav_class = config.nav_class
        self.nav_num = config.nav_num

    def load_inputs(self) -> tuple[Dict, Dict]:
        """Load tree structure and patient data"""
        tree_structure = load_json_file(self.config.tree_structure_file)
        patient_data = load_json_file(self.config.patient_data_file)
        return tree_structure, patient_data

    def calculate_entry_criteria_distribution(
        self,
        entry_criteria: Dict,
        patient_data: Dict
    ) -> Dict:
        """
        Calculate distribution for entry criteria fields

        Returns:
            {
                "field_name": {
                    "value": count,
                    "coverage": "100%"
                }
            }
        """
        distribution = {}
        total_patients = len(patient_data)

        for field_name, expected_value in entry_criteria.items():
            value_counts = count_field_values(patient_data, field_name)

            # For entry criteria, should be 100% one value
            distribution[field_name] = {}

            for value, count in value_counts.items():
                coverage_pct = (count / total_patients * 100) if total_patients > 0 else 0
                distribution[field_name][value] = {
                    "count": count,
                    "percentage": coverage_pct,
                    "coverage": format_percentage(coverage_pct)
                }

        return distribution

    def calculate_node_frequencies(
        self,
        nodes: List[Dict],
        patient_data: Dict
    ) -> List[Dict]:
        """
        Add frequency annotations to each node in the tree

        For each decision node:
        1. Count patients at this node (based on pathway)
        2. For each branch value, count patients
        3. Calculate percentages
        """
        total_patients = len(patient_data)
        annotated_nodes = []

        for node in nodes:
            annotated_node = node.copy()

            if node.get('type') == 'decision' and 'field_name' in node:
                field_name = node['field_name']

                # Get value distribution for this field
                value_counts = count_field_values(patient_data, field_name)
                field_analysis = analyze_field_coverage(patient_data, field_name)

                # Add frequency data to node
                annotated_node['total_patients_at_node'] = field_analysis['patients_with_field']
                annotated_node['coverage_percentage'] = field_analysis['coverage_percentage']
                annotated_node['values_distribution'] = value_counts

                # Annotate each branch
                if 'branches' in node:
                    annotated_branches = []

                    for branch in node['branches']:
                        annotated_branch = branch.copy()

                        # Get count for this specific value
                        value = str(branch['value'])
                        count = value_counts.get(value, 0)

                        # Calculate percentage
                        total_at_node = field_analysis['patients_with_field']
                        percentage = (count / total_at_node * 100) if total_at_node > 0 else 0

                        # Add frequency data
                        annotated_branch['patient_count'] = count
                        annotated_branch['percentage'] = round(percentage, 1)

                        annotated_branches.append(annotated_branch)

                    annotated_node['branches'] = annotated_branches

            annotated_nodes.append(annotated_node)

        return annotated_nodes

    def calculate_pathway_distribution(
        self,
        tree_structure: Dict,
        patient_data: Dict
    ) -> Dict[str, int]:
        """
        Calculate which pathways patients fall into

        This is a simplified version - for full pathway tracking,
        we would need to traverse the tree for each patient.

        For now, returns placeholder data.
        """
        # TODO: Implement full pathway traversal
        # For each patient:
        #   1. Start at root
        #   2. Follow branches based on patient's field values
        #   3. Record final pathway
        #
        # For now, return empty dict
        return {}

    def calculate_statistics(
        self,
        tree_with_freq: Dict,
        patient_data: Dict
    ) -> Dict:
        """Calculate overall statistics"""

        total_patients = len(patient_data)
        nodes = tree_with_freq['tree'].get('nodes', [])

        # Count decision nodes
        decision_nodes = [n for n in nodes if n.get('type') == 'decision']

        # Count terminal nodes
        terminal_nodes = [n for n in nodes if n.get('type') == 'terminal']

        # Get theoretical pathways from metadata
        pathway_summary = tree_with_freq.get('pathway_summary', {})
        theoretical_pathways = pathway_summary.get('total_pathways', 0)

        # Calculate populated pathways (from pathway distribution)
        pathway_dist = tree_with_freq.get('pathway_distribution', {})
        populated_pathways = len([p for p in pathway_dist.values() if p > 0])

        # Count total unique fields
        all_fields = set()
        if 'entry_criteria' in tree_with_freq:
            all_fields.update(tree_with_freq['entry_criteria'].keys())
        for node in nodes:
            if 'field_name' in node:
                all_fields.add(node['field_name'])

        return {
            'total_patients': total_patients,
            'fields_analyzed': len(all_fields),
            'decision_nodes': len(decision_nodes),
            'terminal_nodes': len(terminal_nodes),
            'pathways_populated': populated_pathways,
            'pathways_theoretical': theoretical_pathways,
            'pathway_coverage_pct': round(
                (populated_pathways / theoretical_pathways * 100) if theoretical_pathways > 0 else 0,
                2
            )
        }

    def add_frequencies(self) -> Dict:
        """Main frequency calculation pipeline"""

        print_section_header(f"Adding Frequencies to Tree for {self.nav_class}")

        # Load inputs
        print("\n📊 Loading tree structure and patient data...")
        tree_structure, patient_data = self.load_inputs()
        total_patients = len(patient_data)
        print(f"   - Patients: {total_patients}")
        print(f"   - Tree nodes: {len(tree_structure['tree'].get('nodes', []))}")

        # Create frequency-annotated tree
        freq_tree = {
            'metadata': {
                **tree_structure.get('metadata', {}),
                'total_patients': total_patients,
                'generated_at': get_timestamp(),
                'source_tree': self.config.tree_structure_file.name
            }
        }

        # Annotate entry criteria
        print("\n🔢 Calculating entry criteria distribution...")
        if 'entry_criteria' in tree_structure:
            entry_dist = self.calculate_entry_criteria_distribution(
                tree_structure['entry_criteria'],
                patient_data
            )
            freq_tree['entry_criteria_distribution'] = entry_dist
            print(f"   - Entry criteria fields: {len(entry_dist)}")

        # Annotate tree nodes
        print("\n📈 Calculating node frequencies...")
        nodes = tree_structure['tree'].get('nodes', [])
        annotated_nodes = self.calculate_node_frequencies(nodes, patient_data)

        freq_tree['tree'] = {
            'root_node': tree_structure['tree'].get('root_node', 'START'),
            'nodes': annotated_nodes
        }

        decision_nodes = [n for n in annotated_nodes if n.get('type') == 'decision']
        print(f"   - Decision nodes annotated: {len(decision_nodes)}")

        # Calculate pathway distribution
        print("\n🛤️  Calculating pathway distribution...")
        pathway_dist = self.calculate_pathway_distribution(tree_structure, patient_data)
        freq_tree['pathway_distribution'] = pathway_dist
        print(f"   - Pathways with patients: {len(pathway_dist)}")

        # Calculate statistics
        print("\n📊 Calculating statistics...")
        stats = self.calculate_statistics(freq_tree, patient_data)
        freq_tree['statistics'] = stats

        print(f"\n   Statistics:")
        print(f"      - Total patients: {stats['total_patients']}")
        print(f"      - Fields analyzed: {stats['fields_analyzed']}")
        print(f"      - Decision nodes: {stats['decision_nodes']}")
        print(f"      - Terminal nodes: {stats['terminal_nodes']}")

        # Save
        print(f"\n💾 Saving frequency-annotated tree to: {self.config.tree_freq_file}")
        save_json_file(freq_tree, self.config.tree_freq_file)

        print(f"\n🎉 Frequency calculation complete!")
        print(f"   - Output: {self.config.tree_freq_file}")

        return freq_tree


def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Add frequencies to classification tree')
    parser.add_argument('nav_class', help='NAV class (e.g., NAV_1, NAV_23)')
    args = parser.parse_args()

    # Create config
    config = PipelineConfig(args.nav_class)

    # Check inputs exist
    if not config.tree_structure_file.exists():
        print(f"❌ Tree structure not found: {config.tree_structure_file}")
        print("   Run tree generation first: python 03_generate_tree_llm.py")
        return 1

    if not config.patient_data_file.exists():
        print(f"❌ Patient data not found: {config.patient_data_file}")
        return 1

    # Calculate frequencies
    calculator = FrequencyCalculator(config)

    try:
        freq_tree = calculator.add_frequencies()
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
