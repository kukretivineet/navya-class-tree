"""
Generate Minimal Verification Decision Trees for Each Class

Purpose: Create simplified decision trees for VERIFICATION (not discovery)
- A patient is manually tagged with a class (e.g., NAV_11)
- The tree verifies if the patient actually matches that class's criteria
- Only includes ESSENTIAL branches, removes unnecessary complexity

Logic:
- Identify ESSENTIAL discriminating features for each class
- Create minimal tree with only necessary decision points
- Remove branches that don't lead to the target class
"""

import json
from collections import defaultdict
from pathlib import Path

def extract_features(data, prefix=""):
    """Recursively extract features from nested patient data"""
    features = {}
    if isinstance(data, dict):
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                features.update(extract_features(value, full_key))
            else:
                features[full_key] = value
    return features

def load_data():
    """Load patient data"""
    data_path = Path("src/data/processed_patients/classified_patient_records.json")
    with open(data_path, 'r') as f:
        data = json.load(f)

    classes = defaultdict(list)
    for record in data:
        patient_id = record.get('patient_id', 'unknown')
        class_list = record.get('class', ['unknown'])
        class_label = class_list[0] if isinstance(class_list, list) and len(class_list) > 0 else str(class_list)
        patient_data = record.get('patient_data', {})
        features = extract_features(patient_data)

        classes[class_label].append({
            'id': patient_id,
            'features': features,
            'raw_data': patient_data
        })

    return classes

def get_essential_features(class_label, patients, all_classes):
    """
    Identify ESSENTIAL features for a class
    Essential = High prevalence in class (>70%) AND low in others (<30%)
    """
    # Count features in this class
    feature_counts = defaultdict(lambda: defaultdict(int))
    for patient in patients:
        for feature_name, feature_value in patient['features'].items():
            value_str = str(feature_value)
            feature_counts[feature_name][value_str] += 1

    # Calculate prevalence in this class vs others
    essential = []
    for feature_name, value_counts in feature_counts.items():
        for value, count in value_counts.items():
            prevalence_in_class = (count / len(patients)) * 100

            # Calculate prevalence in other classes
            other_counts = []
            for other_class, other_patients in all_classes.items():
                if other_class != class_label:
                    other_count = sum(1 for p in other_patients
                                     if p['features'].get(feature_name) == value)
                    other_total = len(other_patients)
                    other_prev = (other_count / other_total * 100) if other_total > 0 else 0
                    other_counts.append(other_prev)

            avg_other_prevalence = sum(other_counts) / len(other_counts) if other_counts else 0

            # Essential if high in class and low in others
            if prevalence_in_class >= 70 and avg_other_prevalence < 30:
                essential.append({
                    'feature': feature_name,
                    'value': value,
                    'prevalence_in_class': prevalence_in_class,
                    'prevalence_in_others': avg_other_prevalence,
                    'discrimination_score': prevalence_in_class - avg_other_prevalence
                })

    # Sort by discrimination score
    essential.sort(key=lambda x: x['discrimination_score'], reverse=True)

    return essential

def create_decision_tree_definition(class_label, essential_features, patient_count):
    """
    Create a minimal decision tree definition for verification
    """
    # Filter to key medical features only
    medical_keywords = ['receptor', 'er', 'pr', 'her', 'menopausal', 'stage',
                       'grade', 'diagnosis', 'laterality', 'lymph', 'metastatic',
                       'invasive', 'tnm']

    key_features = [f for f in essential_features
                   if any(kw in f['feature'].lower() for kw in medical_keywords)]

    # Limit to top 5 most discriminative
    key_features = key_features[:5]

    tree = {
        'class': class_label,
        'patient_count': patient_count,
        'verification_steps': [],
        'decision_nodes': []
    }

    # Create verification steps
    for i, feat in enumerate(key_features, 1):
        short_name = feat['feature'].split('.')[-1]
        tree['verification_steps'].append({
            'step': i,
            'check': short_name,
            'expected_value': feat['value'][:50],
            'confidence': f"{feat['prevalence_in_class']:.0f}%"
        })

        tree['decision_nodes'].append({
            'feature': short_name,
            'full_path': feat['feature'],
            'expected': feat['value'][:50],
            'match_rate': feat['prevalence_in_class']
        })

    return tree

def generate_mermaid_tree(class_label, tree_def):
    """
    Generate Mermaid syntax for visualization
    """
    lines = []
    lines.append(f"```mermaid")
    lines.append(f"flowchart TD")
    lines.append(f"    Start[Patient Tagged as {class_label}]")

    if not tree_def['verification_steps']:
        lines.append(f"    Start --> End[Verification: DEFAULT CLASS]")
    else:
        prev_node = "Start"
        for i, step in enumerate(tree_def['verification_steps']):
            node_id = f"Check{i+1}"
            check_name = step['check'].replace(' ', '_')
            expected = step['expected_value'][:30].replace('"', "'")

            # Decision node
            lines.append(f"    {prev_node} --> {node_id}{{{step['check']}?}}")

            # Yes path
            next_node = f"Pass{i+1}"
            lines.append(f"    {node_id} -->|{expected}| {next_node}[✓ Step {step['step']}: {step['confidence']}]")

            # No path (verification fails)
            lines.append(f"    {node_id} -->|Other| Fail{i+1}[✗ Does not match {class_label}]")

            prev_node = next_node

        # Final verification
        lines.append(f"    {prev_node} --> End[✓ VERIFIED as {class_label}]")

    lines.append(f"```")

    return "\n".join(lines)

def generate_simple_tree_text(class_label, tree_def):
    """
    Generate simple text representation of decision tree
    """
    lines = []
    lines.append(f"\n{'='*80}")
    lines.append(f"VERIFICATION TREE: {class_label}")
    lines.append(f"{'='*80}")
    lines.append(f"Patient Count: {tree_def['patient_count']}")
    lines.append(f"\nVerification Steps:")

    if not tree_def['verification_steps']:
        lines.append("  → This is a DEFAULT/CATCH-ALL class")
        lines.append("  → No specific discriminating features")
        lines.append("  → Patients who don't match other specific criteria")
    else:
        lines.append("\n  START: Patient is tagged as " + class_label)
        for step in tree_def['verification_steps']:
            lines.append(f"\n  STEP {step['step']}: Check {step['check']}")
            lines.append(f"    ├─ Expected: {step['expected_value']}")
            lines.append(f"    ├─ Confidence: {step['confidence']}")
            lines.append(f"    ├─ IF MATCH → Continue to next step")
            lines.append(f"    └─ IF NO MATCH → ✗ Patient does not belong to {class_label}")

        lines.append(f"\n  END: ✓ Patient VERIFIED as {class_label}")

    lines.append(f"\n{'='*80}")

    return "\n".join(lines)

def main():
    """Generate verification trees for all classes"""
    print("Loading patient data...")
    classes = load_data()

    print(f"Loaded {sum(len(p) for p in classes.values())} patients across {len(classes)} classes")

    # Focus on odd-numbered classes as requested
    target_classes = ['NAV_1', 'NAV_3', 'NAV_5', 'NAV_7', 'NAV_9']

    all_trees = {}
    text_output = []
    mermaid_output = []

    print("\n" + "="*80)
    print("GENERATING MINIMAL VERIFICATION TREES")
    print("="*80)

    for class_label in sorted(classes.keys()):
        if class_label not in target_classes:
            continue

        patients = classes[class_label]
        print(f"\nProcessing {class_label} ({len(patients)} patients)...")

        # Get essential features
        essential = get_essential_features(class_label, patients, classes)

        # Create tree definition
        tree_def = create_decision_tree_definition(class_label, essential, len(patients))
        all_trees[class_label] = tree_def

        # Generate text representation
        text_tree = generate_simple_tree_text(class_label, tree_def)
        text_output.append(text_tree)
        print(text_tree)

        # Generate Mermaid diagram
        mermaid_tree = generate_mermaid_tree(class_label, tree_def)
        mermaid_output.append(f"\n## {class_label}\n")
        mermaid_output.append(mermaid_tree)

    # Save outputs
    output_dir = Path(".")

    # Save text version
    with open(output_dir / "CLASS_VERIFICATION_TREES.txt", 'w') as f:
        f.write("MINIMAL VERIFICATION DECISION TREES\n")
        f.write("="*80 + "\n")
        f.write("\nPurpose: Verify if a manually tagged patient matches the class criteria\n")
        f.write("Usage: Patient tagged as NAV_X → Use NAV_X tree to verify\n")
        f.write("="*80 + "\n")
        f.write("\n".join(text_output))

    # Save Mermaid version
    with open(output_dir / "CLASS_VERIFICATION_TREES.md", 'w') as f:
        f.write("# Class Verification Decision Trees\n\n")
        f.write("## Purpose\n")
        f.write("These are **minimal verification trees** for each class.\n\n")
        f.write("### How to Use:\n")
        f.write("1. A patient is manually tagged with a class (e.g., NAV_1)\n")
        f.write("2. Use the corresponding tree to VERIFY if the patient matches the criteria\n")
        f.write("3. Each tree only includes ESSENTIAL discriminating features\n")
        f.write("4. Unnecessary branches are removed for simplicity\n\n")
        f.write("---\n\n")
        f.write("\n".join(mermaid_output))

    # Save JSON version for programmatic use
    with open(output_dir / "class_verification_trees.json", 'w') as f:
        json.dump(all_trees, f, indent=2)

    print("\n" + "="*80)
    print("OUTPUTS GENERATED")
    print("="*80)
    print("1. CLASS_VERIFICATION_TREES.txt - Text representation")
    print("2. CLASS_VERIFICATION_TREES.md - Mermaid diagrams")
    print("3. class_verification_trees.json - JSON format")

if __name__ == "__main__":
    main()
