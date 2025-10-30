"""
Visualize the hierarchical fact tree in an easy-to-read format
"""

import json
import sys


def print_tree_ascii(node, indent=0, is_last=True, prefix="", show_facts=True):
    """
    Print tree in ASCII art format

    Symbols:
    ⬢ = Root node
    ◆ = Decision node (diamond, like in flow.png)
    □ = Data node (box)
    ■ = End node
    ├─ = Branch connector
    └─ = Last branch connector
    │  = Vertical line
    """
    # Determine connector
    if indent == 0:
        connector = ""
    elif is_last:
        connector = "└─ "
    else:
        connector = "├─ "

    # Determine node symbol based on type
    node_type = node.get('type', 'data')
    node_name = node.get('name', 'Unnamed')
    node_id = node.get('id', '')

    if node_type == 'root':
        symbol = "⬢"
        style = "\033[1;36m"  # Cyan bold
    elif node_type == 'decision':
        symbol = "◆"
        style = "\033[1;33m"  # Yellow bold
        decision_value = node.get('decision_value', '?')
        node_name = f"{node_name} [{decision_value}]"
    elif node_type == 'end':
        symbol = "■"
        style = "\033[1;32m"  # Green bold
    else:
        symbol = "□"
        style = "\033[0;37m"  # White

    reset = "\033[0m"

    # Print node
    print(f"{prefix}{connector}{style}{symbol} {node_name}{reset}")

    # Update prefix for children
    if indent > 0:
        if is_last:
            new_prefix = prefix + "   "
        else:
            new_prefix = prefix + "│  "
    else:
        new_prefix = ""

    # Print facts
    if show_facts and node.get('facts'):
        facts = node['facts']
        for i, fact in enumerate(facts):
            is_last_fact = (i == len(facts) - 1)
            fact_connector = "└─" if is_last_fact else "├─"
            field = fact['field']
            value = fact['value']

            # Truncate long values
            value_str = str(value)
            if len(value_str) > 60:
                value_str = value_str[:57] + "..."

            print(f"{new_prefix}  {fact_connector} \033[0;36m{field}\033[0m: {value_str}")

    # Handle branches (decision nodes)
    if node.get('branches'):
        branches = list(node['branches'].items())
        for i, (branch_name, branch_data) in enumerate(branches):
            is_taken = branch_data.get('taken', False)
            is_last_branch = (i == len(branches) - 1)

            # Show branch decision
            marker = "✓" if is_taken else "✗"
            marker_color = "\033[1;32m" if is_taken else "\033[0;31m"

            branch_connector = "└─" if is_last_branch else "├─"
            print(f"{new_prefix}{branch_connector} {marker_color}{marker}{reset} Branch: \033[1m{branch_name}\033[0m")

            # Recurse into taken branch
            if is_taken and branch_data.get('node'):
                branch_prefix = new_prefix + ("   " if is_last_branch else "│  ")
                print_tree_ascii(
                    branch_data['node'],
                    indent + 1,
                    is_last=True,
                    prefix=branch_prefix,
                    show_facts=show_facts
                )

    # Handle children (sequential nodes)
    elif node.get('children'):
        children = node['children']
        for i, child in enumerate(children):
            is_last_child = (i == len(children) - 1)
            print_tree_ascii(
                child,
                indent + 1,
                is_last=is_last_child,
                prefix=new_prefix,
                show_facts=show_facts
            )


def get_tree_stats(node):
    """Get statistics about the tree"""
    stats = {
        'total_nodes': 0,
        'data_nodes': 0,
        'decision_nodes': 0,
        'total_facts': 0,
        'max_depth': 0,
        'decision_points': []
    }

    def traverse(n, depth=0):
        stats['total_nodes'] += 1
        stats['max_depth'] = max(stats['max_depth'], depth)

        node_type = n.get('type', 'data')
        if node_type == 'decision':
            stats['decision_nodes'] += 1
            stats['decision_points'].append({
                'name': n.get('name'),
                'field': n.get('decision_field'),
                'value': n.get('decision_value')
            })
        elif node_type == 'data':
            stats['data_nodes'] += 1

        stats['total_facts'] += len(n.get('facts', []))

        # Traverse branches
        if n.get('branches'):
            for branch_data in n['branches'].values():
                if branch_data.get('taken') and branch_data.get('node'):
                    traverse(branch_data['node'], depth + 1)

        # Traverse children
        if n.get('children'):
            for child in n['children']:
                traverse(child, depth + 1)

    traverse(node)
    return stats


def print_patient_tree(tree_data, show_facts=True):
    """Print a single patient tree"""
    case_id = tree_data['case_id']
    created_at = tree_data.get('created_at', 'Unknown')

    print("\n" + "="*80)
    print(f"PATIENT TREE: {case_id}")
    print("="*80)

    # Get statistics
    stats = get_tree_stats(tree_data['root'])

    print(f"\nStatistics:")
    print(f"  • Total Facts: {tree_data['total_facts']}")
    print(f"  • Nodes in Path: {stats['total_nodes']}")
    print(f"  • Data Nodes: {stats['data_nodes']}")
    print(f"  • Decision Points: {stats['decision_nodes']}")
    print(f"  • Tree Depth: {stats['max_depth']}")
    print(f"  • Created: {created_at}")

    if stats['decision_points']:
        print(f"\nDecision Path:")
        for i, dp in enumerate(stats['decision_points'], 1):
            print(f"  {i}. {dp['name']}: {dp['field']} = {dp['value']}")

    print("\n" + "-"*80)
    print("TREE STRUCTURE")
    print("-"*80 + "\n")

    # Print tree
    print_tree_ascii(tree_data['root'], show_facts=show_facts)

    print("\n" + "="*80 + "\n")


def main():
    # Load trees
    try:
        with open('fact_trees_hierarchical.json', 'r') as f:
            trees = json.load(f)
    except FileNotFoundError:
        print("Error: fact_trees_hierarchical.json not found")
        print("Please run create_fact_tree.py first")
        return

    print("\n" + "█"*80)
    print("█" + " "*78 + "█")
    print("█" + "  BREAST CANCER PATIENT FACT TREES".center(78) + "█")
    print("█" + f"  {len(trees)} Patients".center(78) + "█")
    print("█" + " "*78 + "█")
    print("█"*80)

    # Check command line arguments
    if len(sys.argv) > 1:
        # Show specific patient
        case_id = sys.argv[1]
        tree = next((t for t in trees if t['case_id'] == case_id), None)
        if tree:
            show_facts = "--no-facts" not in sys.argv
            print_patient_tree(tree, show_facts=show_facts)
        else:
            print(f"\nError: Patient {case_id} not found")
            print(f"Available patients: {', '.join(t['case_id'] for t in trees)}")
    else:
        # Show all patients (without facts for brevity)
        for tree in trees:
            print_patient_tree(tree, show_facts=False)

        print("\n" + "="*80)
        print("USAGE")
        print("="*80)
        print("\nTo see a specific patient with facts:")
        print(f"  python scripts/visualize_tree.py <case_id>")
        print(f"\nAvailable case IDs:")
        for tree in trees:
            print(f"  - {tree['case_id']}")
        print("\nTo hide facts:")
        print(f"  python scripts/visualize_tree.py <case_id> --no-facts")
        print()


if __name__ == "__main__":
    main()
