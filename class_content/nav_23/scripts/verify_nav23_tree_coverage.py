#!/usr/bin/env python3
"""
Verify NAV_23 Tree Coverage - Check if all atomic facts are represented in branching tree

This script:
1. Extracts NAV_23 case IDs from caseid_classes.json
2. Fetches all atomic facts from MongoDB for those cases
3. Excludes notes/descriptions (non-atomic facts)
4. Checks which facts are in the branching tree
5. Generates detailed coverage report
"""

import pymongo
import json
from collections import defaultdict, Counter

# MongoDB connection
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions - not atomic facts)
EXCLUDE_FIELDS = {
    # Explicit notes
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    # Descriptions and free text
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

# Fields currently in the branching tree (from nav_23_branching_tree.md)
FIELDS_IN_TREE = {
    # Demographics
    'age', 'gender',

    # Family History
    'cancer_history', 'first_degree_breast_cancer',

    # Social History
    'smoking', 'alcohol', 'alcohol_units_per_week', 'drug_use',

    # Medical History
    'past_medical', 'past_surgical', 'prior_history_of_cancer',

    # Reproductive History
    'menopausal_status', 'age_at_menarche', 'age_at_first_pregnancy',
    'gravida', 'para', 'oral_contraceptive_use', 'hrt_use',

    # Clinical Presentation
    'complaints', 'ecog', 'birads', 'primary_diagnosis',

    # Diagnosis
    'code', 'laterality', 'histology', 'grade', 'stage',

    # Tumor Characteristics
    'primary_site', 'location', 'tumor_site', 'size_cm', 'dimensions_cm',
    'pathological_tumor_site', 'pathological_tumor_site_2',
    'pathological_tumor_size_cm', 'focality', 'dcis_present', 'lcis_present',
    'necrosis_present', 'microcalcification_present', 'additional_tumors',

    # Biomarkers
    'er', 'pr', 'her2', 'ki67_percentage', 'modified_bloom_richardson_score',
    'mrbs', 'cancer_grade', 'ihc_negative',

    # TNM Staging
    'clinical_tnm', 'pathological_tnm', 't', 'n', 'm',
    'pathological_prognostic_stage', 'pathological_prognostic_tnm_stage',

    # Pathology
    'diagnosis_method', 'diagnosis_made_by', 'malignant_disease',
    'margins', 'margin_distance_mm', 'final_margins_surgery',
    'lvi', 'extranodal_extension', 'dermal_lymphovascular_invasion',
    'skin_involvement', 'nipple_involvement', 'muscle_involvement',
    'skeletal_muscle_involvement', 'microcalcification',
    'her2_neu_average_copy_number',

    # Lymph Nodes
    'lymph_nodes_positive', 'lymph_nodes_resected', 'lymph_node_location',
    'number_of_pathological_regional_lymph_nodes_positive',
    'number_of_pathological_regional_lymph_nodes_resected',
    'number_of_pathological_left_sentinel_lymph_nodes_positive_resected',
    'pathological_regional_lymph_nodes_size_cm',
    'pathological_right_axillary_lymph_node_size_cm',
    'pathological_right_axillary_lymph_nodes_positive',
    'pathological_right_axillary_lymph_nodes_resected',
    'pathological_right_axillary_sentinel_lymph_nodes_positive',
    'pathological_right_axillary_sentinel_lymph_nodes_resected',

    # Genetic Testing
    'panel_name', 'brca1', 'brca2', 'tp53', 'chek2', 'palb2', 'other_genes',
    'oncotype_dx_score', 'oncotype_dx_risk',
    'oncotype_dx_chemotherapy_benefit_percentage',
    'oncotype_dx_recurrence_risk_9yr_with_hormone_therapy_alone',

    # Laboratory
    'cbc', 'lft', 'rft', 'chem_7', 'hemoglobin', 'ef_percentage',

    # Treatment
    'surgery_intent_timing', 'intent_timing', 'surgery_name', 'surgery_date',
    'therapy_regimen', 'treatment_start_date', 'treatment_end_date',
}


def get_nav23_case_ids():
    """Extract NAV_23 case IDs from caseid_classes.json"""
    with open('../../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav23_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if 'NAV_23' in classes:
            nav23_cases.append(str(entry['case_id']))

    return nav23_cases


def fetch_nav23_facts(case_ids):
    """Fetch all atomic facts for NAV_23 patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    # Fetch all facts for NAV_23 cases, excluding notes
    facts = list(collection.find({
        'case_id': {'$in': case_ids},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    return facts


def analyze_coverage(facts):
    """Analyze which facts are covered in the tree and which are missing"""

    # Organize facts by field_name
    field_data = defaultdict(lambda: {
        'category': None,
        'count': 0,
        'sample_values': set(),
        'case_ids': set()
    })

    for fact in facts:
        field_name = fact.get('field_name')
        category = fact.get('category')
        value = fact.get('value')
        case_id = fact.get('case_id')

        if field_name:
            field_data[field_name]['category'] = category
            field_data[field_name]['count'] += 1
            field_data[field_name]['case_ids'].add(case_id)

            # Store sample values (limit to 5)
            if len(field_data[field_name]['sample_values']) < 5:
                val_str = str(value)[:100]  # Truncate long values
                field_data[field_name]['sample_values'].add(val_str)

    # Check coverage
    all_fields = set(field_data.keys())
    covered_fields = all_fields & FIELDS_IN_TREE
    missing_fields = all_fields - FIELDS_IN_TREE
    extra_fields = FIELDS_IN_TREE - all_fields

    return field_data, covered_fields, missing_fields, extra_fields


def generate_report(case_ids, facts, field_data, covered_fields, missing_fields, extra_fields):
    """Generate comprehensive coverage report"""

    report = []
    report.append("=" * 80)
    report.append("NAV_23 BRANCHING TREE COVERAGE REPORT")
    report.append("=" * 80)
    report.append("")

    # Summary
    report.append("## SUMMARY")
    report.append("")
    report.append(f"NAV_23 Case IDs: {len(case_ids)}")
    report.append(f"Case IDs: {', '.join(sorted(case_ids))}")
    report.append("")
    report.append(f"Total Facts in MongoDB: {len(facts)}")
    report.append(f"Unique Atomic Fact Fields: {len(field_data)}")
    report.append(f"Fields in Branching Tree: {len(FIELDS_IN_TREE)}")
    report.append("")
    report.append(f"✅ Fields Covered: {len(covered_fields)}")
    report.append(f"❌ Fields Missing from Tree: {len(missing_fields)}")
    report.append(f"⚠️  Fields in Tree but not in Data: {len(extra_fields)}")
    report.append("")
    report.append(f"Coverage: {len(covered_fields)/len(field_data)*100:.1f}%")
    report.append("")

    # Covered fields by category
    report.append("=" * 80)
    report.append("## ✅ FIELDS COVERED IN TREE")
    report.append("=" * 80)
    report.append("")

    by_category = defaultdict(list)
    for field in sorted(covered_fields):
        category = field_data[field]['category']
        by_category[category].append(field)

    for category in sorted(by_category.keys()):
        report.append(f"### {category.upper()}")
        report.append("")
        for field in sorted(by_category[category]):
            data = field_data[field]
            report.append(f"  ✅ {field}")
            report.append(f"     Category: {data['category']}")
            report.append(f"     Count: {data['count']} facts across {len(data['case_ids'])} patients")

            # Sample values
            if data['sample_values']:
                sample_str = ', '.join(sorted(data['sample_values']))
                if len(sample_str) > 100:
                    sample_str = sample_str[:100] + '...'
                report.append(f"     Sample values: {sample_str}")
            report.append("")

    # Missing fields
    report.append("=" * 80)
    report.append("## ❌ FIELDS MISSING FROM TREE (NEED TO BE ADDED)")
    report.append("=" * 80)
    report.append("")

    if missing_fields:
        by_category = defaultdict(list)
        for field in sorted(missing_fields):
            category = field_data[field]['category']
            by_category[category].append(field)

        for category in sorted(by_category.keys()):
            report.append(f"### {category.upper()}")
            report.append("")
            for field in sorted(by_category[category]):
                data = field_data[field]
                report.append(f"  ❌ {field}")
                report.append(f"     Category: {data['category']}")
                report.append(f"     Count: {data['count']} facts across {len(data['case_ids'])} patients")

                # Sample values
                if data['sample_values']:
                    sample_str = ', '.join(sorted(data['sample_values']))
                    if len(sample_str) > 100:
                        sample_str = sample_str[:100] + '...'
                    report.append(f"     Sample values: {sample_str}")

                # Where to add in tree
                report.append(f"     ⚠️  ACTION: Add this field to the branching tree")
                report.append("")
    else:
        report.append("🎉 No missing fields! All atomic facts are represented in the tree.")
        report.append("")

    # Extra fields
    if extra_fields:
        report.append("=" * 80)
        report.append("## ⚠️  FIELDS IN TREE BUT NOT IN NAV_23 DATA")
        report.append("=" * 80)
        report.append("")
        report.append("These fields are defined in the tree but don't appear in NAV_23 MongoDB data:")
        report.append("")
        for field in sorted(extra_fields):
            report.append(f"  ⚠️  {field}")
        report.append("")
        report.append("NOTE: This is OK if these are valid fields that just don't happen to")
        report.append("have data in the 7 NAV_23 patients.")
        report.append("")

    # Excluded fields reminder
    report.append("=" * 80)
    report.append("## 📝 EXCLUDED FIELDS (Notes/Descriptions)")
    report.append("=" * 80)
    report.append("")
    report.append("These fields were excluded as they are not atomic facts:")
    report.append("")
    for field in sorted(EXCLUDE_FIELDS):
        report.append(f"  • {field}")
    report.append("")

    # Recommendations
    report.append("=" * 80)
    report.append("## 💡 RECOMMENDATIONS")
    report.append("=" * 80)
    report.append("")

    if missing_fields:
        report.append("### TO ACHIEVE 100% COVERAGE:")
        report.append("")
        report.append("1. Add the missing fields to the branching tree")
        report.append("2. Determine appropriate branch points for each missing field")
        report.append("3. Place fields in correct clinical workflow order")
        report.append("")
        report.append(f"Missing fields to add: {len(missing_fields)}")
        report.append("")
    else:
        report.append("✅ Tree has 100% coverage of all atomic facts in NAV_23!")
        report.append("")

    report.append("=" * 80)

    return '\n'.join(report)


def main():
    """Main execution"""
    print("=" * 80)
    print("Verifying NAV_23 Branching Tree Coverage")
    print("=" * 80)
    print()

    # Step 1: Get NAV_23 case IDs
    print("1. Extracting NAV_23 case IDs from caseid_classes.json...")
    case_ids = get_nav23_case_ids()
    print(f"   Found {len(case_ids)} NAV_23 patients: {', '.join(case_ids)}")
    print()

    # Step 2: Fetch facts from MongoDB
    print("2. Fetching atomic facts from MongoDB...")
    facts = fetch_nav23_facts(case_ids)
    print(f"   Fetched {len(facts)} facts (after excluding notes/descriptions)")
    print()

    # Step 3: Analyze coverage
    print("3. Analyzing tree coverage...")
    field_data, covered_fields, missing_fields, extra_fields = analyze_coverage(facts)
    print(f"   Unique fields in data: {len(field_data)}")
    print(f"   Fields in tree: {len(FIELDS_IN_TREE)}")
    print(f"   Coverage: {len(covered_fields)}/{len(field_data)} = {len(covered_fields)/len(field_data)*100:.1f}%")
    print()

    # Step 4: Generate report
    print("4. Generating detailed coverage report...")
    report = generate_report(case_ids, facts, field_data, covered_fields, missing_fields, extra_fields)

    # Save report
    output_file = '../nav_23_tree_coverage_report.txt'
    with open(output_file, 'w') as f:
        f.write(report)

    print(f"   ✅ Report saved to: {output_file}")
    print()

    # Print summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"✅ Covered: {len(covered_fields)} fields")
    print(f"❌ Missing: {len(missing_fields)} fields")
    print(f"⚠️  Extra: {len(extra_fields)} fields")
    print()

    if missing_fields:
        print(f"⚠️  {len(missing_fields)} fields need to be added to the branching tree")
        print(f"   See {output_file} for details")
    else:
        print("🎉 100% COVERAGE! All atomic facts are in the tree!")

    print()
    print("=" * 80)

    return field_data, covered_fields, missing_fields, extra_fields


if __name__ == '__main__':
    main()
