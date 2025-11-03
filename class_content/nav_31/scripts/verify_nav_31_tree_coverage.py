#!/usr/bin/env python3
"""
Verify NAV_31 Tree Coverage
Ensures all 223 atomic facts from MongoDB are represented in the branching tree
"""

import pymongo
import json
import re
from collections import defaultdict

# MongoDB configuration
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions - NOT atomic facts)
EXCLUDE_FIELDS = {
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

# All fields that MUST be in the tree (extracted from nav_31.json)
FIELDS_IN_TREE = {
    "[0].birads",
    "[0].description",
    "[0].dimensions_cm[0]",
    "[0].dimensions_cm[1]",
    "[0].dimensions_cm[2]",
    "[0].dose",
    "[0].drug_names[0]",
    "[0].drug_names[1]",
    "[0].end_date",
    "[0].finding_type",
    "[0].location",
    "[0].modality",
    "[0].regimen",
    "[0].response",
    "[0].size_cm",
    "[0].start_date",
    "[0].status",
    "[0].type",
    "[1].birads",
    "[1].cycles_planned",
    "[1].description",
    "[1].dimensions_cm[0]",
    "[1].dimensions_cm[1]",
    "[1].dimensions_cm[2]",
    "[1].drug_names[0]",
    "[1].finding_type",
    "[1].frequency",
    "[1].location",
    "[1].lymph_nodes_positive",
    "[1].lymph_nodes_resected",
    "[1].modality",
    "[1].regimen",
    "[1].size_cm",
    "[1].start_date",
    "[1].status",
    "[1].type",
    "[2].birads",
    "[2].cycles_planned",
    "[2].description",
    "[2].dimensions_cm[0]",
    "[2].dimensions_cm[1]",
    "[2].dose",
    "[2].drug_names[0]",
    "[2].duration",
    "[2].extension[0]",
    "[2].finding_type",
    "[2].frequency",
    "[2].location",
    "[2].modality",
    "[2].regimen",
    "[2].size_cm",
    "[2].start_date",
    "[2].status",
    "[2].type",
    "[3].birads",
    "[3].description",
    "[3].dimensions_cm[0]",
    "[3].dimensions_cm[1]",
    "[3].dimensions_cm[2]",
    "[3].finding_type",
    "[3].location",
    "[3].modality",
    "[4].description",
    "[4].finding_type",
    "[4].location",
    "[4].modality",
    "[5].description",
    "[5].finding_type",
    "[5].location",
    "[5].modality",
    "additional_tumors[0].location",
    "additional_tumors[0].site",
    "additional_tumors[0].size_cm",
    "additional_tumors[0].tumor_number",
    "additional_tumors[1].location",
    "additional_tumors[1].site",
    "additional_tumors[1].size_cm",
    "additional_tumors[1].tumor_number",
    "age",
    "age_at_first_pregnancy",
    "age_at_menarche",
    "alcohol",
    "alcohol_units_per_week",
    "appointment_date",
    "appointment_provider",
    "assessment",
    "atr",
    "biopsy_site",
    "brca1",
    "brca2",
    "brca_tumor",
    "breastfeeding_history",
    "calcifications_present",
    "cancer_history",
    "cbc",
    "chek2",
    "chem_7",
    "clinical_tnm",
    "code",
    "complaints[0].laterality",
    "complaints[0].symptom",
    "complaints[1].symptom",
    "creatinine",
    "dcis_present",
    "details[0].cancer_type",
    "details[0].relation",
    "details[1].cancer_type",
    "details[1].relation",
    "details[2].cancer_type",
    "details[2].relation",
    "details[3].cancer_type",
    "details[3].relation",
    "details[4].cancer_type",
    "details[4].relation",
    "details[5].cancer_type",
    "details[5].relation",
    "details[6].cancer_type",
    "details[6].relation",
    "details[7].cancer_type",
    "details[7].relation",
    "details[8].cancer_type",
    "details[8].relation",
    "diagnosis_made_by",
    "dimensions_cm[0]",
    "dimensions_cm[1]",
    "dimensions_cm[2]",
    "drug_use",
    "ecog",
    "er.ihc",
    "er.percentage",
    "er.status",
    "first_degree_breast_cancer",
    "first_degree_ovarian_cancer",
    "focality",
    "gender",
    "germline_mutations",
    "grade",
    "gravida",
    "hemoglobin",
    "her2.fish",
    "her2.ihc",
    "her2.status",
    "histology",
    "hrt_use",
    "ki67_percentage",
    "laterality",
    "lcis_present",
    "lft",
    "location",
    "lvi",
    "lymph_nodes_positive",
    "lymph_nodes_resected",
    "m",
    "margin_distance_mm",
    "margins",
    "menopausal_status",
    "msi",
    "mskcc_second_opinion_surgical_oncology",
    "n",
    "necrosis_present",
    "nipple_involvement",
    "oncotype_dx_risk",
    "oncotype_dx_score",
    "oral_contraceptive_use",
    "other_genes[0].gene",
    "other_genes[0].result",
    "other_genes[0].variant",
    "other_genes[1].gene",
    "other_genes[1].result",
    "other_genes[1].variant",
    "other_genes[2].gene",
    "other_genes[2].result",
    "other_genes[3].gene",
    "other_genes[3].result",
    "other_genes[4].gene",
    "other_genes[4].result",
    "other_genes[4].variant",
    "other_genes[5].gene",
    "other_genes[5].result",
    "other_genes[6].gene",
    "other_genes[6].result",
    "other_genes[7].gene",
    "other_genes[7].result",
    "other_genes[8].gene",
    "other_genes[8].result",
    "palb2",
    "panel_name",
    "para",
    "past_medical[0]",
    "past_medical[1]",
    "past_medical[2]",
    "past_medical[3]",
    "past_medical[4]",
    "past_medical[5]",
    "past_medical[6]",
    "past_medical[7]",
    "past_medical[8]",
    "past_surgical[0]",
    "past_surgical[1]",
    "past_surgical[2]",
    "past_surgical[3]",
    "past_surgical[4]",
    "past_surgical[5]",
    "pathological_tnm",
    "pathological_tumor_site",
    "patient_note",
    "physical_exam",
    "pr.ihc",
    "pr.percentage",
    "pr.status",
    "primary_diagnosis",
    "primary_site",
    "right_breast_mastectomy_findings",
    "size_cm",
    "skin_involvement",
    "smoking",
    "smoking_pack_years",
    "stage",
    "substage",
    "surgical_oncology_note",
    "t",
    "tp53",
    "wbc",
}

def get_nav31_case_ids():
    """Extract NAV_31 case IDs from caseid_classes.json"""
    with open('../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav31_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if 'NAV_31' in classes:
            nav31_cases.append(str(entry['case_id']))

    return list(set(nav31_cases))

def fetch_nav31_facts(case_ids):
    """Fetch all atomic facts for NAV_31 patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    facts = list(collection.find({
        'case_id': {'$in': case_ids},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    return facts

def analyze_coverage(facts):
    """Analyze which facts are covered in the tree"""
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

            if len(field_data[field_name]['sample_values']) < 5:
                val_str = str(value)[:100]
                field_data[field_name]['sample_values'].add(val_str)

    all_fields = set(field_data.keys())
    covered_fields = all_fields & FIELDS_IN_TREE
    missing_fields = all_fields - FIELDS_IN_TREE

    return field_data, covered_fields, missing_fields

def main():
    print("=" * 80)
    print("NAV_31 BRANCHING TREE COVERAGE VERIFICATION")
    print("=" * 80)

    # Get case IDs
    case_ids = get_nav31_case_ids()
    print(f"\n✓ Found {len(case_ids)} NAV_31 patients")

    # Fetch facts
    facts = fetch_nav31_facts(case_ids)
    print(f"✓ Fetched {len(facts)} atomic facts from MongoDB")

    # Analyze coverage
    field_data, covered_fields, missing_fields = analyze_coverage(facts)

    total_fields = len(field_data)
    covered_count = len(covered_fields)
    missing_count = len(missing_fields)
    coverage_pct = (covered_count / total_fields * 100) if total_fields > 0 else 0

    print(f"\n" + "=" * 80)
    print(f"COVERAGE SUMMARY")
    print("=" * 80)
    print(f"\nTotal unique fields in MongoDB: {total_fields}")
    print(f"Fields in tree (FIELDS_IN_TREE): {len(FIELDS_IN_TREE)}")
    print(f"Covered fields: {covered_count}")
    print(f"Missing fields: {missing_count}")
    print(f"\nCoverage: {covered_count}/{total_fields} = {coverage_pct:.1f}%")

    if missing_count == 0:
        print("\n" + "🎉" * 40)
        print("✅ 100% COVERAGE! All atomic facts are represented in the tree!")
        print("🎉" * 40)
    else:
        print(f"\n❌ Missing {missing_count} fields from the tree:\n")
        for field in sorted(missing_fields):
            info = field_data[field]
            print(f"  - {field}")
            print(f"      Category: {info['category']}")
            print(f"      Occurrences: {info['count']}")
            print(f"      Patients: {len(info['case_ids'])}")
            print(f"      Sample values: {list(info['sample_values'])[:3]}")
            print()

    # Save detailed report
    report_file = 'nav_31_tree_coverage_report.txt'
    with open(report_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("NAV_31 BRANCHING TREE COVERAGE REPORT\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Total patients: {len(case_ids)}\n")
        f.write(f"Total facts: {len(facts)}\n")
        f.write(f"Total unique fields: {total_fields}\n")
        f.write(f"Covered fields: {covered_count}\n")
        f.write(f"Missing fields: {missing_count}\n")
        f.write(f"Coverage: {coverage_pct:.1f}%\n\n")

        if missing_count == 0:
            f.write("🎉 100% COVERAGE ACHIEVED!\n\n")
        else:
            f.write(f"Missing {missing_count} fields:\n\n")
            for field in sorted(missing_fields):
                info = field_data[field]
                f.write(f"  - {field}\n")
                f.write(f"      Category: {info['category']}\n")
                f.write(f"      Occurrences: {info['count']}\n")
                f.write(f"      Patients: {len(info['case_ids'])}\n\n")

        f.write("\n" + "=" * 80 + "\n")
        f.write("COVERED FIELDS DETAILS\n")
        f.write("=" * 80 + "\n\n")
        for field in sorted(covered_fields):
            info = field_data[field]
            f.write(f"{field}\n")
            f.write(f"  Category: {info['category']}\n")
            f.write(f"  Count: {info['count']}\n")
            f.write(f"  Patients: {len(info['case_ids'])}\n\n")

    print(f"\n✓ Detailed report saved to: {report_file}")

if __name__ == '__main__':
    main()
