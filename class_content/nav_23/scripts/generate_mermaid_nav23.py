#!/usr/bin/env python3
"""
Generate Mermaid Visualization for NAV_23 Hierarchical Tree

Creates a Mermaid diagram showing:
- Proper hierarchy (groups, decision points, fields)
- Decision points as diamonds
- Groups as rounded rectangles
- Fields as rectangles
- Siblings shown in parallel
"""

import json
from typing import List, Dict, Any


def sanitize_node_id(name) -> str:
    """Convert field name to valid Mermaid node ID"""
    # Convert to string first
    name = str(name)
    # Replace special characters
    node_id = name.replace(' ', '_').replace('-', '_').replace('.', '_')
    node_id = node_id.replace('(', '').replace(')', '').replace('[', '').replace(']', '')
    return node_id.upper()


def get_node_style(node: Dict[str, Any]) -> tuple:
    """Get Mermaid node shape based on node type"""
    node_type = node.get('type', 'field')
    is_decision = node.get('is_decision_point', False)
    name = node.get('name', '')

    if node_type == 'root':
        return '([', '])', 'root'
    elif node_type == 'group':
        return '[[', ']]', 'group'
    elif is_decision:
        return '{', '}', 'decision'
    else:
        return '[', ']', 'field'


def generate_mermaid_from_tree(tree: Dict[str, Any]) -> str:
    """Generate Mermaid diagram from tree structure"""

    mermaid_lines = [
        "```mermaid",
        "graph TB",
        ""
    ]

    # Track all nodes and edges
    nodes_defined = set()
    edges = []

    def process_node(node: Dict[str, Any], parent_id: str = None, indent: int = 1):
        """Recursively process nodes"""
        name = node.get('name', '')
        node_id = sanitize_node_id(name)
        node_type = node.get('type', 'field')
        is_decision = node.get('is_decision_point', False)
        level = node.get('level', 0)

        # Get node style
        shape_start, shape_end, style_class = get_node_style(node)

        # Format node label
        if is_decision:
            label = f"{name} ⚡"
            if node.get('branch_values'):
                values_str = ' | '.join(str(v) for v in node['branch_values'][:3])
                label = f"{name}\\n({values_str})"
        else:
            label = name

        # Define node if not already defined
        if node_id not in nodes_defined:
            node_def = f"    {node_id}{shape_start}{label}{shape_end}:::{style_class}"
            mermaid_lines.append(node_def)
            nodes_defined.add(node_id)

        # Add edge from parent
        if parent_id:
            edge = f"    {parent_id} --> {node_id}"
            if edge not in edges:
                edges.append(edge)

        # Process children
        children = node.get('children', [])
        for child in children:
            process_node(child, node_id, indent + 1)

    # Start processing from root
    process_node(tree)

    # Add all edges
    mermaid_lines.append("")
    mermaid_lines.append("    %% Edges")
    mermaid_lines.extend(edges)

    # Add styling
    mermaid_lines.extend([
        "",
        "    %% Styling",
        "    classDef root fill:#E1F5FF,stroke:#01579B,stroke-width:3px,color:#000",
        "    classDef group fill:#FFF9C4,stroke:#F57F17,stroke-width:2px,color:#000",
        "    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px,color:#000",
        "    classDef field fill:#C8E6C9,stroke:#2E7D32,stroke-width:1px,color:#000",
        "```"
    ])

    return '\n'.join(mermaid_lines)


def generate_compact_mermaid(tree: Dict[str, Any]) -> str:
    """Generate a more compact Mermaid diagram showing only groups and key decision points"""

    mermaid_lines = [
        "```mermaid",
        "graph TB",
        "    START([Breast Cancer Patient])",
        ""
    ]

    # Get all level 1 groups (main categories)
    level1_groups = []
    for child in tree.get('children', []):
        if child.get('type') == 'group' and child.get('level') == 1:
            level1_groups.append(child)

    # Connect root to level 1 groups
    for group in level1_groups:
        group_id = sanitize_node_id(group['name'])
        group_name = group['name']
        mermaid_lines.append(f"    START --> {group_id}[[{group_name}]]")

    # For each group, show key decision points and field count
    for group in level1_groups:
        group_id = sanitize_node_id(group['name'])

        # Count fields and find decision points
        decision_points = []
        field_count = 0

        def count_fields(node):
            nonlocal field_count
            if node.get('type') == 'field' or node.get('is_decision_point'):
                field_count += 1
                if node.get('is_decision_point'):
                    decision_points.append(node['name'])

            for child in node.get('children', []):
                count_fields(child)

        count_fields(group)

        # Add a note showing field count and decision points
        if decision_points:
            decisions_str = ', '.join(decision_points[:3])
            if len(decision_points) > 3:
                decisions_str += f', +{len(decision_points)-3} more'
            note_id = f"{group_id}_NOTE"
            mermaid_lines.append(f"    {group_id} -.-> {note_id}[\"{field_count} fields<br/>Key decisions: {decisions_str}\"]")
        else:
            note_id = f"{group_id}_NOTE"
            mermaid_lines.append(f"    {group_id} -.-> {note_id}[\"{field_count} fields\"]")

    mermaid_lines.extend([
        "",
        "    %% Styling",
        "    classDef groupStyle fill:#FFF9C4,stroke:#F57F17,stroke-width:2px",
    ])

    mermaid_lines.append("```")

    return '\n'.join(mermaid_lines)


def generate_detailed_decision_tree(tree: Dict[str, Any]) -> str:
    """Generate detailed Mermaid showing all decision points and their branches"""

    mermaid_lines = [
        "```mermaid",
        "graph TB",
        "    START([Breast Cancer Patient])",
        ""
    ]

    decision_counter = 0

    def process_for_decisions(node: Dict[str, Any], parent_id: str = "START", path: str = ""):
        nonlocal decision_counter

        if node.get('is_decision_point'):
            decision_counter += 1
            node_id = sanitize_node_id(node['name'])
            name = node['name']
            branch_values = node.get('branch_values', [])

            # Add decision node
            mermaid_lines.append(f"    {parent_id} --> {node_id}{{{name}}}")

            # Add branches
            for i, value in enumerate(branch_values):
                branch_id = f"{node_id}_{sanitize_node_id(value)}"
                mermaid_lines.append(f"    {node_id} -->|{value}| {branch_id}[{name}={value}]")

            return

        # Process children
        for child in node.get('children', []):
            process_for_decisions(child, parent_id, path)

    process_for_decisions(tree)

    mermaid_lines.extend([
        "",
        "    %% Styling",
        "    classDef decision fill:#FFCDD2,stroke:#C62828,stroke-width:2px",
        "```"
    ])

    return '\n'.join(mermaid_lines)


def main():
    """Main execution"""
    print("="*80)
    print("Generating Mermaid Visualizations for NAV_23 Hierarchical Tree")
    print("="*80)

    # Load tree
    print("\n1. Loading tree JSON...")
    with open('../nav_23_proper_hierarchical_tree.json', 'r') as f:
        tree = json.load(f)

    print(f"   ✅ Loaded tree with {tree['metadata']['total_fields']} fields")

    # Generate full detailed Mermaid
    print("\n2. Generating full hierarchical Mermaid diagram...")
    full_mermaid = generate_mermaid_from_tree(tree)

    output_file = '../nav_23_tree_full_mermaid.md'
    with open(output_file, 'w') as f:
        f.write("# NAV_23 Breast Cancer - Full Hierarchical Tree\n\n")
        f.write("## Complete Tree Structure\n\n")
        f.write("This diagram shows the complete hierarchical organization of all 106 atomic fact fields.\n\n")
        f.write("### Legend:\n")
        f.write("- 🟦 **Blue Rounded** = Root node\n")
        f.write("- 🟨 **Yellow Rounded** = Group nodes (categories)\n")
        f.write("- 🔴 **Red Diamond** = Decision point (creates branches) ⚡\n")
        f.write("- 🟩 **Green Rectangle** = Field (atomic fact)\n\n")
        f.write(full_mermaid)

    print(f"   ✅ Saved to {output_file}")

    # Generate compact summary Mermaid
    print("\n3. Generating compact summary diagram...")
    compact_mermaid = generate_compact_mermaid(tree)

    output_file = '../nav_23_tree_summary.md'
    with open(output_file, 'w') as f:
        f.write("# NAV_23 Breast Cancer - Tree Summary\n\n")
        f.write("## High-Level Structure\n\n")
        f.write("This diagram shows the main categories and their key decision points.\n\n")
        f.write(compact_mermaid)

    print(f"   ✅ Saved to {output_file}")

    # Generate decision points tree
    print("\n4. Generating decision points tree...")
    decision_mermaid = generate_detailed_decision_tree(tree)

    output_file = '../nav_23_decision_points.md'
    with open(output_file, 'w') as f:
        f.write("# NAV_23 Breast Cancer - Decision Points\n\n")
        f.write("## All Decision Points and Their Branches\n\n")
        f.write("This diagram shows all fields that create branches in the classification logic.\n\n")
        f.write(decision_mermaid)

    print(f"   ✅ Saved to {output_file}")

    print("\n" + "="*80)
    print("✅ Mermaid visualization generation complete!")
    print("="*80)


if __name__ == '__main__':
    main()
