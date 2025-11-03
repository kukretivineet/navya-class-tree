#!/usr/bin/env python3
"""
Analyze NAV_15 Pattern - Find 100% Common Characteristics
"""

import json
from collections import Counter, defaultdict

def load_nav15_data():
    """Load NAV_15 patient data"""
    with open('../nav_15.json', 'r') as f:
        return json.load(f)


def analyze_field_frequencies(patients):
    """Analyze frequency of each field and its values"""

    # Track which patients have each field
    field_presence = defaultdict(set)
    field_values = defaultdict(list)

    for case_id, fields in patients.items():
        for field_name, field_data in fields.items():
            field_presence[field_name].add(case_id)

            # Extract key value
            value = field_data['value']
            if isinstance(value, dict):
                # For complex values, track the key indicators
                if 'status' in value:
                    field_values[field_name].append(value['status'])
                else:
                    field_values[field_name].append(str(value))
            else:
                field_values[field_name].append(str(value))

    return field_presence, field_values


def find_100_percent_common(field_presence, field_values, total_patients):
    """Find fields that are present in 100% of patients with same value"""

    common_fields = {}

    for field_name, patient_set in field_presence.items():
        presence_pct = (len(patient_set) / total_patients) * 100

        if presence_pct == 100.0:
            # Check if all values are the same
            values = field_values[field_name]
            value_counts = Counter(values)
            most_common_value, count = value_counts.most_common(1)[0]

            value_pct = (count / len(values)) * 100

            common_fields[field_name] = {
                'presence_pct': presence_pct,
                'value': most_common_value,
                'value_pct': value_pct,
                'all_values': dict(value_counts)
            }

    return common_fields


def find_branching_points(field_presence, field_values, total_patients):
    """Find fields with multiple values that create branches"""

    branching_fields = {}

    for field_name, patient_set in field_presence.items():
        presence_pct = (len(patient_set) / total_patients) * 100

        # Only consider fields present in most patients
        if presence_pct >= 50.0:
            values = field_values[field_name]
            value_counts = Counter(values)

            # Branching if multiple distinct values
            if len(value_counts) > 1:
                branching_fields[field_name] = {
                    'presence_pct': presence_pct,
                    'num_values': len(value_counts),
                    'value_distribution': dict(value_counts)
                }

    return branching_fields


def main():
    print("=" * 80)
    print("NAV_15 PATTERN ANALYSIS")
    print("=" * 80)
    print()

    # Load data
    patients = load_nav15_data()
    total_patients = len(patients)

    print(f"Total Patients: {total_patients}")
    print(f"Case IDs: {', '.join(sorted(patients.keys()))}")
    print()

    # Analyze field frequencies
    field_presence, field_values = analyze_field_frequencies(patients)

    print(f"Total Unique Fields: {len(field_presence)}")
    print()

    # Find 100% common fields
    print("=" * 80)
    print("100% COMMON CHARACTERISTICS (Entry Criteria)")
    print("=" * 80)
    print()

    common_fields = find_100_percent_common(field_presence, field_values, total_patients)

    # Group by category
    important_common = []
    for field_name, data in sorted(common_fields.items()):
        if data['value_pct'] == 100.0:
            important_common.append((field_name, data))

    print(f"Found {len(important_common)} fields with 100% same value across all patients:")
    print()

    for field_name, data in important_common:
        print(f"✓ {field_name}: {data['value']} (100% of patients)")

    print()

    # Find branching points
    print("=" * 80)
    print("BRANCHING DECISION POINTS")
    print("=" * 80)
    print()

    branching_fields = find_branching_points(field_presence, field_values, total_patients)

    # Sort by presence percentage (descending)
    sorted_branching = sorted(branching_fields.items(),
                             key=lambda x: x[1]['presence_pct'],
                             reverse=True)

    print(f"Found {len(sorted_branching)} fields with multiple values:")
    print()

    for field_name, data in sorted_branching[:20]:  # Top 20 branching points
        print(f"• {field_name}")
        print(f"  Present in: {data['presence_pct']:.1f}% of patients")
        print(f"  Values ({data['num_values']}): {data['value_distribution']}")
        print()

    # Key biomarkers
    print("=" * 80)
    print("KEY BIOMARKERS")
    print("=" * 80)
    print()

    biomarkers = ['er', 'pr', 'her2', 'ki67_percentage']
    for bm in biomarkers:
        if bm in field_values:
            print(f"• {bm}:")
            value_counts = Counter(field_values[bm])
            for value, count in value_counts.most_common():
                pct = (count / len(field_values[bm])) * 100
                print(f"  - {value}: {count}/{len(field_values[bm])} ({pct:.1f}%)")
        else:
            print(f"• {bm}: NOT FOUND")
        print()

    # Save detailed analysis
    output = {
        'total_patients': total_patients,
        'case_ids': sorted(patients.keys()),
        'common_fields_100pct': {k: v for k, v in important_common},
        'branching_fields': dict(sorted_branching[:30])
    }

    with open('nav_15_pattern_analysis.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("=" * 80)
    print(f"✅ Detailed analysis saved to: nav_15_pattern_analysis.json")
    print("=" * 80)


if __name__ == '__main__':
    main()
