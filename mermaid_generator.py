#!/usr/bin/env python3
"""
Mermaid Diagram Generator for NAV Classification Trees

Converts frequency-annotated JSON tree structures into Mermaid flowchart diagrams.

Output format:
```mermaid
graph TB
    START([NAV_23: Entry Criteria])
    START --> LATERALITY{laterality}
    LATERALITY -->|Left (3)| GRADE_L{grade}
    LATERALITY -->|Right (3)| GRADE_R{grade}
    LATERALITY -->|Bilateral (1)| GRADE_B{grade}
```
"""

import json
from typing import Dict, List, Any
from pathlib import Path

from pipeline_utils import (
    PipelineConfig,
    load_json_file,
    print_section_header
)


class MermaidGenerator:
    """Generate Mermaid diagrams from JSON tree structures"""

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.nav_class = config.nav_class
        self.nav_num = config.nav_num

    def load_tree(self) -> Dict:
        """Load frequency-annotated tree"""
        return load_json_file(self.config.tree_freq_file)

    def format_entry_criteria(self, tree: Dict) -> List[str]:
        """Format entry criteria as text block"""
        lines = []

        # Get entry criteria
        entry_criteria = tree.get('entry_criteria_distribution', {})

        if not entry_criteria:
            # Fallback to non-annotated entry criteria
            entry_criteria = tree.get('entry_criteria', {})

        if entry_criteria:
            lines.append("## Entry Criteria (100% Common)")
            lines.append("")

            for field, data in sorted(entry_criteria.items()):
                if isinstance(data, dict) and 'count' in data:
                    # Frequency-annotated format
                    for value, info in data.items():
                        lines.append(f"- **{field}**: {value} ({info['count']} patients)")
                else:
                    # Simple format
                    lines.append(f"- **{field}**: {data}")

        return lines

    def escape_label(self, text: str) -> str:
        """Escape special characters for Mermaid labels"""
        # Replace characters that break Mermaid syntax
        text = str(text)
        text = text.replace('"', "'")
        text = text.replace('[', '(')
        text = text.replace(']', ')')
        text = text.replace('{', '(')
        text = text.replace('}', ')')
        return text

    def generate_node_mermaid(self, node: Dict) -> List[str]:
        """
        Generate Mermaid lines for a single node

        Node types:
        - entry: ([Label])  - Rounded rectangle
        - decision: {Label} - Diamond
        - terminal: [Label] - Rectangle
        """
        lines = []
        node_id = node['id']
        node_type = node.get('type', 'decision')

        if node_type == 'entry':
            # Entry node (rounded)
            description = node.get('description', self.nav_class)
            lines.append(f"    {node_id}([{description}])")

        elif node_type == 'decision':
            # Decision node (diamond)
            field_name = node.get('field_name', node_id)
            lines.append(f"    {node_id}{{{field_name}}}")

            # Add branches with frequencies
            if 'branches' in node:
                for branch in node['branches']:
                    value = self.escape_label(branch['value'])
                    next_node = branch['next']

                    # Add frequency if available
                    if 'patient_count' in branch:
                        count = branch['patient_count']
                        label = f"{value} ({count})"
                    else:
                        label = value

                    lines.append(f"    {node_id} -->|{label}| {next_node}")

        elif node_type == 'terminal':
            # Terminal node (rectangle)
            pathway = node.get('pathway', node_id)
            description = node.get('description', f"Terminal: {pathway}")

            # Truncate long descriptions
            if len(description) > 50:
                description = description[:47] + "..."

            lines.append(f"    {node_id}[{description}]")

        return lines

    def generate_mermaid_diagram(self, tree: Dict) -> List[str]:
        """Generate complete Mermaid flowchart"""

        lines = []

        # Add mermaid code block start
        lines.append("```mermaid")
        lines.append("graph TB")

        # Add root/start node
        root_node = tree['tree'].get('root_node', 'START')
        entry_desc = f"{self.nav_class}: Entry Criteria"
        lines.append(f"    {root_node}([{entry_desc}])")

        # Generate nodes
        nodes = tree['tree'].get('nodes', [])

        # Find first decision node to connect from START
        first_decision = None
        for node in nodes:
            if node.get('type') == 'decision':
                first_decision = node['id']
                break

        if first_decision:
            lines.append(f"    {root_node} --> {first_decision}")

        # Add all nodes
        for node in nodes:
            node_lines = self.generate_node_mermaid(node)
            lines.extend(node_lines)

        # Close mermaid block
        lines.append("```")

        return lines

    def generate_statistics_section(self, tree: Dict) -> List[str]:
        """Generate statistics section"""
        lines = []

        if 'statistics' in tree:
            stats = tree['statistics']

            lines.append("## Tree Statistics")
            lines.append("")
            lines.append(f"- **Total Patients**: {stats.get('total_patients', 'N/A')}")
            lines.append(f"- **Fields Analyzed**: {stats.get('fields_analyzed', 'N/A')}")
            lines.append(f"- **Decision Nodes**: {stats.get('decision_nodes', 'N/A')}")
            lines.append(f"- **Terminal Nodes**: {stats.get('terminal_nodes', 'N/A')}")

            if 'pathways_theoretical' in stats:
                lines.append(f"- **Theoretical Pathways**: {stats['pathways_theoretical']}")

            if 'pathways_populated' in stats:
                lines.append(f"- **Populated Pathways**: {stats['pathways_populated']} ({stats.get('pathway_coverage_pct', 0)}%)")

        return lines

    def generate_metadata_section(self, tree: Dict) -> List[str]:
        """Generate metadata section"""
        lines = []

        if 'metadata' in tree:
            meta = tree['metadata']

            lines.append("## Metadata")
            lines.append("")
            lines.append(f"- **Class**: {meta.get('class', self.nav_class)}")
            lines.append(f"- **Total Patients**: {meta.get('total_patients', 'N/A')}")

            if 'generated_at' in meta:
                lines.append(f"- **Generated**: {meta['generated_at']}")

            if 'source_tree' in meta:
                lines.append(f"- **Source**: {meta['source_tree']}")

        return lines

    def generate_complete_markdown(self, tree: Dict) -> str:
        """Generate complete Markdown document with Mermaid diagram"""

        lines = []

        # Title
        lines.append(f"# {self.nav_class} Classification Tree")
        lines.append("")
        lines.append("Auto-generated branching decision tree with patient frequencies.")
        lines.append("")

        # Entry criteria
        entry_lines = self.format_entry_criteria(tree)
        if entry_lines:
            lines.extend(entry_lines)
            lines.append("")

        # Mermaid diagram
        lines.append("## Branching Tree Diagram")
        lines.append("")
        mermaid_lines = self.generate_mermaid_diagram(tree)
        lines.extend(mermaid_lines)
        lines.append("")

        # Statistics
        stats_lines = self.generate_statistics_section(tree)
        if stats_lines:
            lines.extend(stats_lines)
            lines.append("")

        # Metadata
        meta_lines = self.generate_metadata_section(tree)
        if meta_lines:
            lines.extend(meta_lines)
            lines.append("")

        # Footer
        lines.append("---")
        lines.append("")
        lines.append("*Generated automatically by NAV Classification Pipeline*")

        return "\n".join(lines)

    def generate(self) -> str:
        """Main generation pipeline"""

        print_section_header(f"Generating Mermaid Diagram for {self.nav_class}")

        # Load tree
        print("\n📊 Loading frequency-annotated tree...")
        tree = self.load_tree()
        nodes = tree['tree'].get('nodes', [])
        print(f"   - Nodes: {len(nodes)}")
        print(f"   - Total patients: {tree['metadata'].get('total_patients', 'N/A')}")

        # Generate markdown
        print("\n🎨 Generating Mermaid diagram...")
        markdown = self.generate_complete_markdown(tree)
        print(f"   - Markdown length: {len(markdown)} characters")

        # Count elements
        mermaid_lines = [l for l in markdown.split('\n') if '-->' in l or '{' in l or '[' in l]
        print(f"   - Diagram elements: {len(mermaid_lines)}")

        # Save
        print(f"\n💾 Saving Mermaid diagram to: {self.config.mermaid_file}")
        with open(self.config.mermaid_file, 'w') as f:
            f.write(markdown)

        print(f"\n🎉 Mermaid generation complete!")
        print(f"   - Output: {self.config.mermaid_file}")

        return markdown


def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate Mermaid diagram from tree JSON')
    parser.add_argument('nav_class', help='NAV class (e.g., NAV_1, NAV_23)')
    args = parser.parse_args()

    # Create config
    config = PipelineConfig(args.nav_class)

    # Check input exists
    if not config.tree_freq_file.exists():
        print(f"❌ Frequency tree not found: {config.tree_freq_file}")
        print("   Run frequency calculation first: python 04_add_frequencies.py")
        return 1

    # Generate Mermaid
    generator = MermaidGenerator(config)

    try:
        markdown = generator.generate()
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    exit(main())
