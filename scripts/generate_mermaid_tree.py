"""
Generate Mermaid diagram from hierarchical fact tree
Creates a visual flowchart-style tree diagram
"""

import json
import sys


class MermaidTreeGenerator:
    """Generate Mermaid diagrams from patient fact trees"""

    def __init__(self):
        self.node_counter = 0
        self.node_map = {}

    def generate_node_id(self, node_id):
        """Generate unique Mermaid node ID"""
        if node_id not in self.node_map:
            self.node_map[node_id] = f"node{self.node_counter}"
            self.node_counter += 1
        return self.node_map[node_id]

    def escape_label(self, text):
        """Escape special characters for Mermaid"""
        if not text:
            return ""
        text = str(text)
        # Replace quotes and special characters
        text = text.replace('"', "'")
        text = text.replace('\n', ' ')
        text = text.replace('\r', ' ')
        # Truncate long text
        if len(text) > 50:
            text = text[:47] + "..."
        return text

    def format_facts(self, facts):
        """Format facts for display in node"""
        if not facts:
            return []

        lines = []
        for fact in facts[:3]:  # Limit to 3 facts per node
            field = fact['field']
            value = self.escape_label(fact['value'])
            lines.append(f"{field}: {value}")

        if len(facts) > 3:
            lines.append(f"... +{len(facts) - 3} more")

        return lines

    def generate_node_label(self, node):
        """Generate label for a node"""
        name = self.escape_label(node['name'])
        node_type = node.get('type', 'data')

        # Get facts
        facts = node.get('facts', [])
        fact_lines = self.format_facts(facts)

        # Build label
        if node_type == 'decision':
            decision_value = node.get('decision_value', '?')
            label = f"{name}<br/>[{decision_value}]"
        else:
            label = name

        # Add facts if present
        if fact_lines and len(fact_lines) <= 2:
            label += "<br/>" + "<br/>".join(fact_lines)

        return label

    def get_node_shape(self, node_type):
        """Get Mermaid shape syntax for node type"""
        shapes = {
            'root': ('[', ']'),           # Rectangle with round edges
            'decision': ('{', '}'),       # Diamond
            'data': ('[', ']'),           # Rectangle
            'end': ('([', '])'),          # Stadium shape
        }
        return shapes.get(node_type, ('[', ']'))

    def generate_node_def(self, node, parent_id=None):
        """Generate Mermaid node definition"""
        node_id = self.generate_node_id(node['id'])
        node_type = node.get('type', 'data')
        label = self.generate_node_label(node)

        # Get shape
        open_shape, close_shape = self.get_node_shape(node_type)

        # Build node definition
        node_def = f"    {node_id}{open_shape}\"{label}\"{close_shape}"

        # Add styling class
        if node_type == 'root':
            node_def += ":::rootStyle"
        elif node_type == 'decision':
            node_def += ":::decisionStyle"
        elif node_type == 'end':
            node_def += ":::endStyle"
        else:
            node_def += ":::dataStyle"

        return node_def, node_id

    def generate_tree(self, node, parent_id=None, branch_label=None, lines=None, indent=0):
        """Recursively generate Mermaid diagram"""
        if lines is None:
            lines = []

        # Generate node definition
        node_def, node_id = self.generate_node_def(node)

        # Add node (only once)
        if node_def not in lines:
            lines.append(node_def)

        # Add connection from parent
        if parent_id:
            if branch_label:
                connection = f"    {parent_id} -->|{branch_label}| {node_id}"
            else:
                connection = f"    {parent_id} --> {node_id}"
            lines.append(connection)

        # Handle branches (decision nodes)
        if node.get('branches'):
            for branch_name, branch_data in node['branches'].items():
                is_taken = branch_data.get('taken', False)

                if is_taken and branch_data.get('node'):
                    # Only show taken branch
                    self.generate_tree(
                        branch_data['node'],
                        node_id,
                        branch_name,
                        lines,
                        indent + 1
                    )
                else:
                    # Show placeholder for untaken branch
                    placeholder_id = f"{node_id}_{branch_name}_untaken"
                    lines.append(f"    {placeholder_id}[\"❌ {branch_name}\"]:::untakenStyle")
                    lines.append(f"    {node_id} -.->|{branch_name}| {placeholder_id}")

        # Handle children (sequential nodes)
        elif node.get('children'):
            for child in node['children']:
                self.generate_tree(
                    child,
                    node_id,
                    None,
                    lines,
                    indent + 1
                )

        return lines

    def generate_mermaid(self, tree_data, title=None):
        """Generate complete Mermaid diagram"""
        case_id = tree_data.get('case_id', 'Unknown')
        total_facts = tree_data.get('total_facts', 0)

        if title is None:
            title = f"Patient {case_id} - Fact Tree ({total_facts} facts)"

        # Reset counters
        self.node_counter = 0
        self.node_map = {}

        # Generate tree
        lines = [
            "```mermaid",
            "graph TD",
            f"    %% {title}",
            ""
        ]

        # Generate nodes and connections
        tree_lines = self.generate_tree(tree_data['root'])
        lines.extend(tree_lines)

        # Add styling
        lines.extend([
            "",
            "    %% Styling",
            "    classDef rootStyle fill:#4A90E2,stroke:#2E5C8A,stroke-width:3px,color:#FFF",
            "    classDef decisionStyle fill:#F5A623,stroke:#D68910,stroke-width:2px,color:#000",
            "    classDef dataStyle fill:#7ED321,stroke:#5FA319,stroke-width:2px,color:#000",
            "    classDef endStyle fill:#50E3C2,stroke:#32B89E,stroke-width:2px,color:#000",
            "    classDef untakenStyle fill:#E8E8E8,stroke:#999,stroke-width:1px,color:#666,stroke-dasharray: 5 5",
            "```"
        ])

        return '\n'.join(lines)


def main():
    # Load trees
    try:
        with open('fact_trees_hierarchical.json', 'r') as f:
            trees = json.load(f)
    except FileNotFoundError:
        print("Error: fact_trees_hierarchical.json not found")
        print("Please run create_fact_tree.py first")
        return

    # Get case_id from command line or use first patient
    if len(sys.argv) > 1:
        case_id = sys.argv[1]
        tree = next((t for t in trees if t['case_id'] == case_id), None)
        if not tree:
            print(f"Error: Patient {case_id} not found")
            print(f"Available patients: {', '.join(t['case_id'] for t in trees)}")
            return
        trees_to_process = [tree]
    else:
        # Process all trees
        trees_to_process = trees

    # Generate Mermaid diagrams
    generator = MermaidTreeGenerator()

    for tree in trees_to_process:
        case_id = tree['case_id']

        # Generate diagram
        mermaid_diagram = generator.generate_mermaid(tree)

        # Save to file
        output_file = f"patient_{case_id}_tree.md"
        with open(output_file, 'w') as f:
            f.write(f"# Patient {case_id} - Fact Tree\n\n")
            f.write(f"**Total Facts:** {tree['total_facts']}\n\n")
            f.write(f"**Structure Type:** {tree.get('structure_type', 'hierarchical_tree')}\n\n")
            f.write(f"**Created:** {tree.get('created_at', 'Unknown')}\n\n")
            f.write("## Tree Diagram\n\n")
            f.write(mermaid_diagram)
            f.write("\n\n## How to View\n\n")
            f.write("1. Copy the Mermaid code above\n")
            f.write("2. Paste into [Mermaid Live Editor](https://mermaid.live/)\n")
            f.write("3. Or view in any Markdown viewer that supports Mermaid (GitHub, GitLab, etc.)\n")

        print(f"✓ Generated Mermaid diagram: {output_file}")

    print(f"\n{'='*70}")
    print(f"Generated {len(trees_to_process)} Mermaid diagram(s)")
    print(f"{'='*70}")

    if len(trees_to_process) == 1:
        print(f"\nTo view the diagram:")
        print(f"1. Open {output_file}")
        print(f"2. Copy the Mermaid code")
        print(f"3. Paste into https://mermaid.live/")
    else:
        print(f"\nGenerated files:")
        for tree in trees_to_process:
            print(f"  - patient_{tree['case_id']}_tree.md")
        print(f"\nTo generate diagram for specific patient:")
        print(f"  python scripts/generate_mermaid_tree.py <case_id>")


if __name__ == "__main__":
    main()
