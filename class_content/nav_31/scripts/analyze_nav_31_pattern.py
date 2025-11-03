#!/usr/bin/env python3
"""
Analyze NAV_31 Patient Pattern
Identifies 100% common characteristics and branching decision points
"""

import json
from collections import defaultdict, Counter

def load_patient_data():
    """Load NAV_31 patient data"""
    with open('nav_31.json', 'r') as f:
        return json.load(f)

def analyze_field_patterns(patient_data):
    """Analyze field frequency and values across all patients"""
    total_patients = len(patient_data)

    # Track field occurrences and values per patient
    field_patient_count = defaultdict(set)  # How many patients have this field
    field_values = defaultdict(lambda: defaultdict(int))  # Field -> Value -> Count
    field_categories = {}  # Field -> Category

    for case_id, facts in patient_data.items():
        for fact in facts:
            field_name = fact['field_name']
            category = fact.get('category', 'unknown')
            value = fact.get('value')

            field_patient_count[field_name].add(case_id)
            field_categories[field_name] = category

            # Convert value to string for counting
            if isinstance(value, dict):
                value_str = json.dumps(value, sort_keys=True)
            elif isinstance(value, list):
                value_str = str(sorted(value))
            else:
                value_str = str(value)

            field_values[field_name][value_str] += 1

    return field_patient_count, field_values, field_categories, total_patients

def identify_common_characteristics(field_patient_count, field_values, total_patients):
    """Identify fields that are 100% common across all patients"""
    common_fields = {}

    for field_name, patient_set in field_patient_count.items():
        coverage = len(patient_set) / total_patients * 100

        if coverage == 100.0:
            # This field is present in all patients
            values = field_values[field_name]
            unique_values = len(values)

            # If all patients have the SAME value, it's an entry criterion
            if unique_values == 1:
                common_fields[field_name] = {
                    'coverage': 100.0,
                    'unique_values': unique_values,
                    'value': list(values.keys())[0],
                    'type': 'ENTRY_CRITERION'
                }
            else:
                common_fields[field_name] = {
                    'coverage': 100.0,
                    'unique_values': unique_values,
                    'values': dict(values),
                    'type': 'BRANCHING_POINT'
                }

    return common_fields

def identify_branching_points(field_patient_count, field_values, total_patients, min_coverage=40):
    """Identify fields that create branching decision points"""
    branching_fields = {}

    for field_name, patient_set in field_patient_count.items():
        coverage = len(patient_set) / total_patients * 100
        values = field_values[field_name]
        unique_values = len(values)

        # Branching points:
        # - Present in at least min_coverage% of patients
        # - Have multiple distinct values (2+)
        # - Not too many values (< 20 to be manageable)
        if coverage >= min_coverage and 2 <= unique_values < 20:
            branching_fields[field_name] = {
                'coverage': coverage,
                'unique_values': unique_values,
                'values': dict(values),
                'patient_count': len(patient_set)
            }

    return branching_fields

def categorize_fields(field_categories):
    """Group fields by category"""
    categories = defaultdict(list)
    for field_name, category in field_categories.items():
        categories[category].append(field_name)
    return dict(categories)

def main():
    print("=" * 80)
    print("NAV_31 PATTERN ANALYSIS")
    print("=" * 80)

    # Load data
    patient_data = load_patient_data()
    print(f"\nAnalyzing {len(patient_data)} NAV_31 patients...")

    # Analyze patterns
    field_patient_count, field_values, field_categories, total_patients = analyze_field_patterns(patient_data)

    print(f"Total unique fields: {len(field_patient_count)}")

    # Identify 100% common characteristics
    print("\n" + "=" * 80)
    print("100% COMMON CHARACTERISTICS (Entry Criteria)")
    print("=" * 80)

    common_fields = identify_common_characteristics(field_patient_count, field_values, total_patients)
    entry_criteria = {k: v for k, v in common_fields.items() if v['type'] == 'ENTRY_CRITERION'}

    if entry_criteria:
        print(f"\nFound {len(entry_criteria)} entry criteria (present in ALL patients with SAME value):\n")
        for field_name, info in sorted(entry_criteria.items()):
            print(f"  ✓ {field_name}: {info['value']}")
    else:
        print("\nNo absolute entry criteria found (no fields with 100% same value across all patients)")

    # Identify branching points
    print("\n" + "=" * 80)
    print("BRANCHING DECISION POINTS")
    print("=" * 80)

    branching_fields = identify_branching_points(field_patient_count, field_values, total_patients)

    # Sort by coverage (descending)
    sorted_branching = sorted(branching_fields.items(), key=lambda x: x[1]['coverage'], reverse=True)

    print(f"\nFound {len(sorted_branching)} branching fields:\n")
    for field_name, info in sorted_branching[:20]:  # Show top 20
        print(f"  • {field_name}:")
        print(f"      Coverage: {info['coverage']:.1f}% ({info['patient_count']}/{total_patients} patients)")
        print(f"      Unique values: {info['unique_values']}")

        # Show value distribution
        values_sorted = sorted(info['values'].items(), key=lambda x: x[1], reverse=True)
        for val, count in values_sorted[:5]:  # Show top 5 values
            val_short = val[:60] + '...' if len(val) > 60 else val
            print(f"        - {val_short}: {count} patients")

        if len(values_sorted) > 5:
            print(f"        ... and {len(values_sorted) - 5} more values")
        print()

    # Categorize fields
    print("\n" + "=" * 80)
    print("FIELDS BY CATEGORY")
    print("=" * 80)

    categories = categorize_fields(field_categories)
    for category in sorted(categories.keys()):
        fields = categories[category]
        print(f"\n{category.upper()}: {len(fields)} fields")
        for field in sorted(fields)[:10]:  # Show first 10
            coverage = len(field_patient_count[field]) / total_patients * 100
            print(f"  - {field} ({coverage:.0f}%)")
        if len(fields) > 10:
            print(f"  ... and {len(fields) - 10} more")

    # Calculate pathway complexity
    print("\n" + "=" * 80)
    print("PATHWAY COMPLEXITY ESTIMATE")
    print("=" * 80)

    # Take top branching fields with high coverage
    primary_branches = [info for _, info in sorted_branching[:5] if info['coverage'] >= 60]

    if primary_branches:
        total_pathways = 1
        print("\nPrimary branching fields (>60% coverage):")
        for i, (field_name, info) in enumerate(sorted_branching[:5]):
            if info['coverage'] >= 60:
                print(f"  {i+1}. {field_name}: {info['unique_values']} options")
                total_pathways *= info['unique_values']

        print(f"\nEstimated base pathways: {total_pathways}")
    else:
        print("\nLimited primary branching - this may be a more focused classification")

    # Save detailed analysis
    output = {
        'total_patients': total_patients,
        'total_fields': len(field_patient_count),
        'entry_criteria': entry_criteria,
        'branching_fields': branching_fields,
        'categories': categories,
        'field_coverage': {
            field: {
                'coverage': len(patients) / total_patients * 100,
                'patient_count': len(patients)
            }
            for field, patients in field_patient_count.items()
        }
    }

    with open('nav_31_pattern_analysis.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("\n" + "=" * 80)
    print("✅ Detailed analysis saved to: nav_31_pattern_analysis.json")
    print("=" * 80)

if __name__ == '__main__':
    main()
