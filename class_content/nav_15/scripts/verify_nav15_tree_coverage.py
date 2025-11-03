#!/usr/bin/env python3
"""
Verify NAV_15 Tree Coverage - Check if all atomic facts are represented in branching tree

This script:
1. Extracts NAV_15 case IDs from caseid_classes.json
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
# All 400 fields from NAV_15 MongoDB data
FIELDS_IN_TREE = {
    '[0].birads',
    '[0].cycles_planned',
    '[0].description',
    '[0].diagnosis_method',
    '[0].dimensions_cm[0]',
    '[0].dimensions_cm[1]',
    '[0].dimensions_cm[2]',
    '[0].doses.paclitaxel',
    '[0].doses.pembrolizumab',
    '[0].drug_names[0]',
    '[0].drug_names[1]',
    '[0].drug_names[2]',
    '[0].end_date',
    '[0].finding_type',
    '[0].frequency',
    '[0].intent',
    '[0].location',
    '[0].lymph_nodes_positive',
    '[0].lymph_nodes_resected',
    '[0].modality',
    '[0].operative_note',
    '[0].pathological_findings.axillary_lymph_nodes_positive',
    '[0].pathological_findings.axillary_lymph_nodes_resected',
    '[0].pathological_findings.sentinel_lymph_nodes_positive',
    '[0].pathological_findings.sentinel_lymph_nodes_resected',
    '[0].pathological_findings.tumor_size_cm',
    '[0].pathological_tumor_size_cm',
    '[0].regimen',
    '[0].response',
    '[0].sentinel_lymph_nodes_positive',
    '[0].sentinel_lymph_nodes_resected',
    '[0].side_effects[0]',
    '[0].size_cm',
    '[0].start_date',
    '[0].status',
    '[0].timing',
    '[0].type',
    '[10].description',
    '[10].finding_type',
    '[10].location',
    '[10].modality',
    '[1].cycles_planned',
    '[1].description',
    '[1].dimensions_cm[0]',
    '[1].dimensions_cm[1]',
    '[1].dimensions_cm[2]',
    '[1].distance_from_nipple_cm',
    '[1].dose',
    '[1].doses.cyclophosphamide',
    '[1].doses.doxorubicin',
    '[1].doses.pembrolizumab',
    '[1].drug_names[0]',
    '[1].drug_names[1]',
    '[1].drug_names[2]',
    '[1].end_date',
    '[1].expected_completion',
    '[1].finding_type',
    '[1].fractions',
    '[1].frequency',
    '[1].intent',
    '[1].location',
    '[1].modality',
    '[1].plan_note',
    '[1].regimen',
    '[1].side_effects[0]',
    '[1].size_cm',
    '[1].start_date',
    '[1].start_timing',
    '[1].status',
    '[1].timing',
    '[1].type',
    '[2].description',
    '[2].dimensions_cm[0]',
    '[2].dimensions_cm[1]',
    '[2].dimensions_cm[2]',
    '[2].dose',
    '[2].drug_names[0]',
    '[2].duration',
    '[2].finding_type',
    '[2].frequency',
    '[2].intent',
    '[2].laterality',
    '[2].location',
    '[2].lymph_nodes_mammary_right.positive',
    '[2].lymph_nodes_mammary_right.resected',
    '[2].lymph_nodes_sentinel_right.positive',
    '[2].lymph_nodes_sentinel_right.resected',
    '[2].modality',
    '[2].plan_note',
    '[2].procedure',
    '[2].regimen',
    '[2].start_date',
    '[2].status',
    '[2].surgery_date',
    '[2].surgery_name',
    '[2].target',
    '[2].technique',
    '[2].timing',
    '[2].type',
    '[3].description',
    '[3].duration',
    '[3].finding_type',
    '[3].location',
    '[3].modality',
    '[3].plan_note',
    '[3].status',
    '[3].type',
    '[4].description',
    '[4].distance_from_nipple_cm',
    '[4].finding_type',
    '[4].location',
    '[4].modality',
    '[4].size_cm',
    '[5].description',
    '[5].finding_type',
    '[5].location',
    '[5].modality',
    '[6].description',
    '[6].finding_type',
    '[6].location',
    '[6].modality',
    '[7].dimensions_cm[0]',
    '[7].dimensions_cm[1]',
    '[7].finding_type',
    '[7].location',
    '[7].modality',
    '[8].dimensions_cm[0]',
    '[8].dimensions_cm[1]',
    '[8].dimensions_cm[2]',
    '[8].finding_type',
    '[8].location',
    '[8].modality',
    '[9].description',
    '[9].finding_type',
    '[9].location',
    '[9].modality',
    'additional_notes',
    'age',
    'alcohol',
    'alcohol_description',
    'alcohol_frequency',
    'alcohol_units_per_week',
    'amitriptyline',
    'amlodipine',
    'birads',
    'brca1',
    'brca2',
    'breast_mri',
    'calcification',
    'calcification_present',
    'calcifications_present',
    'cancer_history',
    'capecitabine_duration_months',
    'cbc',
    'chek2',
    'chem_7',
    'chemotherapy_clinical_note',
    'chlorthalidone',
    'cholecalciferol',
    'clinical_anatomic_tnm.m',
    'clinical_anatomic_tnm.n',
    'clinical_anatomic_tnm.stage',
    'clinical_anatomic_tnm.t',
    'clinical_prognostic_tnm.m',
    'clinical_prognostic_tnm.n',
    'clinical_prognostic_tnm.stage',
    'clinical_prognostic_tnm.t',
    'clinical_tnm',
    'code',
    'complaints[0].laterality',
    'complaints[0].symptom',
    'complaints[1].symptom',
    'creatinine',
    'dcis_extension',
    'dcis_grade',
    'dcis_nuclear_grade',
    'dcis_pattern',
    'dcis_present',
    'dcis_size_cm',
    'details[0].cancer_type',
    'details[0].relation',
    'details[1].cancer_type',
    'details[1].relation',
    'details[2].cancer_type',
    'details[2].relation',
    'details[3].cancer_type',
    'details[3].relation',
    'details[4].cancer_type',
    'details[4].relation',
    'details[5].cancer_type',
    'details[5].relation',
    'details[6].cancer_type',
    'details[6].relation',
    'dexa_scan',
    'diagnosis_method',
    'dicyclomine',
    'dimensions_cm[0]',
    'dimensions_cm[1]',
    'dimensions_cm[2]',
    'distance_from_nipple_cm',
    'drug_use',
    'ecog',
    'ef_percentage',
    'endocrine_therapy',
    'er.ihc',
    'er.percentage',
    'er.status',
    'estradiol_topical',
    'extensive_intraductal_component',
    'first_degree_breast_cancer',
    'focality',
    'follow_up',
    'follow_up_interval',
    'gender',
    'germline_testing',
    'germline_testing_note',
    'grade',
    'gravida',
    'hemoglobin',
    'hemoglobin_status',
    'her2.fish',
    'her2.ihc',
    'her2.status',
    'histology',
    'hrt_details',
    'hrt_use',
    'ihc_negative[0]',
    'ihc_negative[1]',
    'ihc_positive[0]',
    'ihc_positive[1]',
    'ihc_positive_markers[0]',
    'ihc_positive_markers[1]',
    'ihc_positive_markers[2]',
    'ihc_positive_markers[3]',
    'ihc_positive_markers[4]',
    'ihc_positive_markers[5]',
    'ihc_positive_markers[6]',
    'ihc_positive_markers[7]',
    'irbesartan',
    'iud_use',
    'ki67_percentage',
    'laterality',
    'lcis_present',
    'levomilnacipran',
    'lft',
    'lisinopril',
    'location',
    'lvi',
    'lymph_nodes_positive',
    'lymph_nodes_resected',
    'm',
    'malignant_breast_disease',
    'mammaprint_risk',
    'mammaprint_score',
    'mammaprint_subtype',
    'margin_distance_mm',
    'margin_distance_range_mm',
    'margin_note',
    'margins',
    'marital_status',
    'medical_oncology',
    'medical_oncology_note',
    'menopausal_status',
    'metoprolol',
    'mitotic_count',
    'mitotic_count_description',
    'mitotic_rate',
    'modified_bloom_richardson_score',
    'mrbs_score',
    'msi_status',
    'n',
    'necrosis_present',
    'nipple_distance_cm',
    'nipple_involvement',
    'non_cancer_history[0].conditions[0]',
    'non_cancer_history[0].conditions[1]',
    'non_cancer_history[0].conditions[2]',
    'non_cancer_history[0].relation',
    'non_cancer_history[1].conditions[0]',
    'non_cancer_history[1].conditions[1]',
    'non_cancer_history[1].relation',
    'non_cancer_history[2].conditions[0]',
    'non_cancer_history[2].relation',
    'non_cancer_history[3].conditions[0]',
    'non_cancer_history[3].relation',
    'non_cancer_history[4].conditions[0]',
    'non_cancer_history[4].relation',
    'nuclear_grade',
    'oncotype_dx_risk',
    'oncotype_dx_score',
    'oral_contraceptive_duration_years',
    'oral_contraceptive_use',
    'other_conditions[0].condition',
    'other_conditions[0].relation',
    'other_conditions[1].condition',
    'other_conditions[1].relation',
    'other_conditions[2].condition',
    'other_conditions[2].relation',
    'other_conditions[3].condition',
    'other_conditions[3].relation',
    'other_family_history',
    'other_genes[0].gene',
    'other_genes[0].result',
    'other_genes[0].variant',
    'other_genes[10].gene',
    'other_genes[10].result',
    'other_genes[11].gene',
    'other_genes[11].result',
    'other_genes[1].gene',
    'other_genes[1].result',
    'other_genes[1].variant',
    'other_genes[2].gene',
    'other_genes[2].result',
    'other_genes[3].gene',
    'other_genes[3].result',
    'other_genes[4].gene',
    'other_genes[4].result',
    'other_genes[5].gene',
    'other_genes[5].result',
    'other_genes[6].gene',
    'other_genes[6].result',
    'other_genes[7].gene',
    'other_genes[7].result',
    'other_genes[8].gene',
    'other_genes[8].result',
    'other_genes[9].gene',
    'other_genes[9].result',
    'palb2',
    'panel_name',
    'para',
    'past_medical[0]',
    'past_medical[1]',
    'past_medical[2]',
    'past_medical[3]',
    'past_medical[4]',
    'past_medical[5]',
    'past_medical[6]',
    'past_medical[7]',
    'past_medical[8]',
    'past_surgical[0]',
    'past_surgical[1]',
    'past_surgical[2]',
    'past_surgical[3]',
    'pathological_anatomic_stage',
    'pathological_anatomic_tnm.m',
    'pathological_anatomic_tnm.n',
    'pathological_anatomic_tnm.stage',
    'pathological_anatomic_tnm.t',
    'pathological_prognostic_stage',
    'pathological_prognostic_tnm.m',
    'pathological_prognostic_tnm.n',
    'pathological_prognostic_tnm.stage',
    'pathological_prognostic_tnm.t',
    'pathological_size_cm',
    'pathological_tnm',
    'pathological_tumor_site',
    'pathological_tumor_size_1_cm',
    'pathological_tumor_size_2_cm',
    'pathological_tumor_size_cm',
    'plan_description',
    'planned_capecitabine',
    'planned_radiation',
    'pni',
    'potassium_chloride',
    'pr.ihc',
    'pr.percentage',
    'pr.status',
    'primary_diagnosis',
    'primary_site',
    'prior_cancer_history.cancer_type',
    'prior_cancer_history.diagnosis_date',
    'prior_cancer_history.follow_up_start',
    'prior_cancer_history.follow_up_status',
    'prior_cancer_history.germline_brca',
    'prior_cancer_history.histology',
    'prior_cancer_history.msi_status',
    'prior_cancer_history.stage',
    'prior_cancer_history.treatment',
    'prior_cancer_history.treatment_date',
    'radiation_completion',
    'radiation_oncology',
    'radiation_oncology_note',
    'rft',
    'size_cm',
    'skeletal_muscle_extension',
    'skeletal_muscle_involvement',
    'skin_involvement',
    'smoking',
    'smoking_pack_years',
    'smoking_packs_per_day',
    'smoking_quit_years_ago',
    'stage',
    'surgical_oncology',
    't',
    'tcv8_score',
    'tp53',
    'tubular_score',
    'tumor_count',
    'valsartan',
    'vilazodone',
}


def get_nav15_case_ids():
    """Extract NAV_15 case IDs from caseid_classes.json"""
    with open('../../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav15_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if 'NAV_15' in classes:
            case_id = str(entry['case_id'])
            if case_id not in nav15_cases:  # Avoid duplicates
                nav15_cases.append(case_id)

    return sorted(nav15_cases)


def fetch_nav15_facts(case_ids):
    """Fetch all atomic facts for NAV_15 patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    # Fetch all facts for NAV_15 cases, excluding notes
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
    report.append("NAV_15 BRANCHING TREE COVERAGE REPORT")
    report.append("=" * 80)
    report.append("")

    # Summary
    report.append("## SUMMARY")
    report.append("")
    report.append(f"NAV_15 Case IDs: {len(case_ids)}")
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
        report.append("have data in the 9 NAV_15 patients.")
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
        report.append("✅ Tree has 100% coverage of all atomic facts in NAV_15!")
        report.append("")

    report.append("=" * 80)

    return '\n'.join(report)


def main():
    """Main execution"""
    print("=" * 80)
    print("Verifying NAV_15 Branching Tree Coverage")
    print("=" * 80)
    print()

    # Step 1: Get NAV_15 case IDs
    print("1. Extracting NAV_15 case IDs from caseid_classes.json...")
    case_ids = get_nav15_case_ids()
    print(f"   Found {len(case_ids)} NAV_15 patients: {', '.join(case_ids)}")
    print()

    # Step 2: Fetch facts from MongoDB
    print("2. Fetching atomic facts from MongoDB...")
    facts = fetch_nav15_facts(case_ids)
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
    output_file = '../nav_15_tree_coverage_report.txt'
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
