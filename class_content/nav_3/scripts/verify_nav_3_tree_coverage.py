#!/usr/bin/env python3
"""
Verify NAV_3 Tree Coverage
Ensures all 346 atomic facts from MongoDB are represented in the branching tree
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

# All fields that MUST be in the tree (extracted from nav_3.json)
FIELDS_IN_TREE = {
    "[0].birads",
    "[0].cycles_planned",
    "[0].description",
    "[0].dimensions_cm[0]",
    "[0].dimensions_cm[1]",
    "[0].dimensions_cm[2]",
    "[0].distance_from_nipple_cm",
    "[0].doses.paclitaxel",
    "[0].doses.pembrolizumab",
    "[0].drug_names[0]",
    "[0].drug_names[1]",
    "[0].drug_names[2]",
    "[0].end_date",
    "[0].extension[0]",
    "[0].extension[1]",
    "[0].extension[2]",
    "[0].finding_type",
    "[0].frequency",
    "[0].intent",
    "[0].location",
    "[0].modality",
    "[0].regimen",
    "[0].response",
    "[0].side_effects[0]",
    "[0].size_cm",
    "[0].start_date",
    "[0].status",
    "[0].timing",
    "[0].type",
    "[10].description",
    "[10].finding_type",
    "[10].location",
    "[10].modality",
    "[1].cycles_completed",
    "[1].cycles_planned",
    "[1].description",
    "[1].dimensions_cm[0]",
    "[1].dimensions_cm[1]",
    "[1].dimensions_cm[2]",
    "[1].dose",
    "[1].doses.cyclophosphamide",
    "[1].doses.doxorubicin",
    "[1].doses.pembrolizumab",
    "[1].drug_names[0]",
    "[1].drug_names[1]",
    "[1].drug_names[2]",
    "[1].end_date",
    "[1].finding_type",
    "[1].frequency",
    "[1].intent",
    "[1].location",
    "[1].modality",
    "[1].modification",
    "[1].regimen",
    "[1].side_effects[0]",
    "[1].side_effects[1]",
    "[1].side_effects[2]",
    "[1].side_effects[3]",
    "[1].size_cm",
    "[1].start_date",
    "[1].status",
    "[1].timing",
    "[1].type",
    "[2].cycles_planned",
    "[2].description",
    "[2].dimensions_cm[0]",
    "[2].dimensions_cm[1]",
    "[2].dimensions_cm[2]",
    "[2].dose",
    "[2].drug_names[0]",
    "[2].drug_names[1]",
    "[2].drug_names[2]",
    "[2].end_date",
    "[2].finding_type",
    "[2].frequency",
    "[2].intent",
    "[2].laterality",
    "[2].location",
    "[2].lymph_nodes_mammary_right.positive",
    "[2].lymph_nodes_mammary_right.resected",
    "[2].lymph_nodes_sentinel_right.positive",
    "[2].lymph_nodes_sentinel_right.resected",
    "[2].modality",
    "[2].procedure",
    "[2].regimen",
    "[2].size_cm",
    "[2].start_date",
    "[2].status",
    "[2].surgery_date",
    "[2].surgery_name",
    "[2].suv",
    "[2].timing",
    "[2].type",
    "[3].birads",
    "[3].description",
    "[3].dimensions_cm[0]",
    "[3].dimensions_cm[1]",
    "[3].dimensions_cm[2]",
    "[3].finding_type",
    "[3].location",
    "[3].modality",
    "[3].regimen",
    "[3].size_cm",
    "[3].start_date",
    "[3].status",
    "[3].type",
    "[4].description",
    "[4].dimensions_cm[0]",
    "[4].dimensions_cm[1]",
    "[4].dimensions_cm[2]",
    "[4].distance_from_nipple_cm",
    "[4].finding_type",
    "[4].location",
    "[4].modality",
    "[4].size_cm",
    "[5].description",
    "[5].finding_type",
    "[5].location",
    "[5].modality",
    "[6].description",
    "[6].finding_type",
    "[6].location",
    "[6].modality",
    "[7].dimensions_cm[0]",
    "[7].dimensions_cm[1]",
    "[7].finding_type",
    "[7].location",
    "[7].modality",
    "[8].dimensions_cm[0]",
    "[8].dimensions_cm[1]",
    "[8].dimensions_cm[2]",
    "[8].finding_type",
    "[8].location",
    "[8].modality",
    "[9].description",
    "[9].finding_type",
    "[9].location",
    "[9].modality",
    "additional_tumors[0].dimensions_cm[0]",
    "additional_tumors[0].dimensions_cm[1]",
    "additional_tumors[0].dimensions_cm[2]",
    "additional_tumors[0].location",
    "additional_tumors[0].site",
    "additional_tumors[0].size_cm",
    "additional_tumors[0].tumor_number",
    "additional_tumors[1].dimensions_cm[0]",
    "additional_tumors[1].dimensions_cm[1]",
    "additional_tumors[1].dimensions_cm[2]",
    "additional_tumors[1].site",
    "additional_tumors[1].size_cm",
    "additional_tumors[1].tumor_number",
    "age",
    "age_at_first_pregnancy",
    "age_at_menarche",
    "alcohol",
    "alcohol_units_per_week",
    "atr",
    "birads",
    "brca1",
    "brca2",
    "breastfeeding_history",
    "bun",
    "calcification",
    "cancer_history",
    "capecitabine_duration_months",
    "cbc",
    "chek2",
    "chem_7",
    "chemotherapy_clinical_note",
    "chemotherapy_side_effects",
    "ck7.status",
    "clinical_anatomic_tnm.m",
    "clinical_anatomic_tnm.n",
    "clinical_anatomic_tnm.stage",
    "clinical_anatomic_tnm.t",
    "clinical_note_medical_oncology",
    "clinical_note_surgical_oncology",
    "clinical_prognostic_tnm.m",
    "clinical_prognostic_tnm.n",
    "clinical_prognostic_tnm.stage",
    "clinical_prognostic_tnm.t",
    "clinical_tnm",
    "code",
    "complaints[0].laterality",
    "complaints[0].symptom",
    "creatinine",
    "current_diagnosis",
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
    "diagnosis_method",
    "dimensions_cm[0]",
    "dimensions_cm[1]",
    "dimensions_cm[2]",
    "distance_from_nipple_cm",
    "drug_use",
    "ecog",
    "ef_percentage",
    "er.ihc",
    "er.percentage",
    "er.status",
    "final_margins_surgery",
    "first_degree_breast_cancer",
    "focality",
    "follow_up_interval",
    "gender",
    "germline_testing",
    "glucose",
    "grade",
    "gravida",
    "hemoglobin",
    "hemoglobin_status",
    "her2.fish",
    "her2.ihc",
    "her2.status",
    "histology",
    "hrt_use",
    "ihc_positive",
    "ihc_positive_markers[0]",
    "ihc_positive_markers[1]",
    "ihc_positive_markers[2]",
    "ihc_positive_markers[3]",
    "intent_timing",
    "ki67_percentage",
    "laterality",
    "lcis_present",
    "lft",
    "location",
    "lvi",
    "lymph_nodes_positive",
    "lymph_nodes_resected",
    "m",
    "malignant_breast_disease",
    "margin_distance_mm",
    "margin_distance_range_mm",
    "margins",
    "medical_oncology",
    "menopausal_status",
    "microcalcifications",
    "mrbs",
    "mrbs_score",
    "n",
    "necrosis_present",
    "nipple_involvement",
    "number_of_pathological_sentinel_lymph_nodes_positive",
    "number_of_pathological_sentinel_lymph_nodes_resected",
    "number_of_right_mammary_pathological_lymph_nodes_positive_resected",
    "number_of_right_sentinel_pathological_lymph_nodes_positive_resected",
    "oral_contraceptive_use",
    "other_genes[0].gene",
    "other_genes[0].result",
    "other_genes[0].variant",
    "other_genes[1].gene",
    "other_genes[1].result",
    "other_genes[2].gene",
    "other_genes[2].result",
    "other_genes[3].gene",
    "other_genes[3].result",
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
    "pathological_anatomic_tnm.m",
    "pathological_anatomic_tnm.n",
    "pathological_anatomic_tnm.stage",
    "pathological_anatomic_tnm.t",
    "pathological_prognostic_tnm.m",
    "pathological_prognostic_tnm.n",
    "pathological_prognostic_tnm.stage",
    "pathological_prognostic_tnm.t",
    "pathological_tnm",
    "pathological_tumor_site",
    "pathological_tumor_size_1_cm",
    "pathological_tumor_size_2_cm",
    "plan_description",
    "planned_capecitabine",
    "planned_radiation",
    "pni",
    "pr.ihc",
    "pr.percentage",
    "pr.status",
    "primary_diagnosis",
    "primary_site",
    "prior_cancer",
    "prior_cancer_history.cancer_type",
    "prior_cancer_history.diagnosis_date",
    "prior_cancer_history.follow_up_start",
    "prior_cancer_history.follow_up_status",
    "prior_cancer_history.germline_brca",
    "prior_cancer_history.histology",
    "prior_cancer_history.msi_status",
    "prior_cancer_history.stage",
    "prior_cancer_history.treatment",
    "prior_cancer_history.treatment_date",
    "prior_history_of_cancer",
    "radiology_note_mammogram",
    "radiology_note_mri",
    "rbc",
    "rft",
    "size_cm",
    "skeletal_muscle_involvement",
    "skin_involvement",
    "smoking",
    "smoking_pack_years",
    "stage",
    "substage",
    "surgery_date",
    "surgical_oncology",
    "t",
    "til_percentage",
    "tp53",
    "tumor_count",
    "tumor_focality",
    "tumor_infiltrating_lymphocytes",
    "wbc",
}

def get_nav3_case_ids():
    """Extract NAV_3 case IDs from caseid_classes.json"""
    with open('../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav3_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if 'NAV_3' in classes:
            nav3_cases.append(str(entry['case_id']))

    return list(set(nav3_cases))

def fetch_nav3_facts(case_ids):
    """Fetch all atomic facts for NAV_3 patients from MongoDB"""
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
    print("NAV_3 BRANCHING TREE COVERAGE VERIFICATION")
    print("=" * 80)

    # Get case IDs
    case_ids = get_nav3_case_ids()
    print(f"\n✓ Found {len(case_ids)} NAV_3 patients")

    # Fetch facts
    facts = fetch_nav3_facts(case_ids)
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
    report_file = 'nav_3_tree_coverage_report.txt'
    with open(report_file, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("NAV_3 BRANCHING TREE COVERAGE REPORT\n")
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
