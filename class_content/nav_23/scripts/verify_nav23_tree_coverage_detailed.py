#!/usr/bin/env python3
"""
ULTRA-DETAILED NAV_23 Tree Coverage Verification

This script performs exhaustive verification to ensure NO details are missed:
1. Extracts NAV_23 case IDs with validation
2. Fetches ALL atomic facts with detailed logging
3. Excludes notes/descriptions with explicit checking
4. Performs comprehensive coverage analysis
5. Generates detailed report with all findings
"""

import pymongo
import json
from collections import defaultdict, Counter
from pprint import pformat

# MongoDB connection
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions/free-text - NOT atomic facts)
EXCLUDE_FIELDS = {
    # Explicit notes
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    # Descriptions and free text explanations
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

# Fields currently in the branching tree (from nav_23_branching_tree.md)
FIELDS_IN_TREE = {
    # Demographics
    'age', 'gender',

    # Clinical Presentation
    'complaints', 'ecog', 'birads', 'primary_diagnosis',

    # Diagnosis
    'code', 'laterality', 'histology', 'grade', 'stage',

    # Menopausal
    'menopausal_status',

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

    # Treatment
    'surgery_intent_timing', 'intent_timing', 'surgery_name', 'surgery_date',
    'therapy_regimen', 'treatment_start_date', 'treatment_end_date',
}


def log_section(title, level=1):
    """Print formatted section header"""
    if level == 1:
        print("\n" + "=" * 100)
        print(f"  {title}")
        print("=" * 100)
    elif level == 2:
        print("\n" + "-" * 100)
        print(f"  {title}")
        print("-" * 100)
    else:
        print(f"\n>>> {title}")


def get_nav23_case_ids():
    """
    Extract NAV_23 case IDs from caseid_classes.json

    ULTRA-DETAILED: Verify file exists, parse correctly, validate case IDs
    """
    log_section("STEP 1: Extract NAV_23 Case IDs", level=1)

    file_path = 'src/data/caseid_classes.json'
    print(f"📂 Reading file: {file_path}")

    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        print(f"✅ File loaded successfully")
        print(f"   Total entries in file: {len(data)}")
    except Exception as e:
        print(f"❌ ERROR loading file: {e}")
        raise

    # Extract NAV_23 cases
    nav23_cases = []
    all_classes = set()

    for entry in data:
        case_id = entry.get('case_id')
        classes = entry.get('class', [])

        # Track all classes seen
        all_classes.update(classes)

        # Check if this is NAV_23
        if 'NAV_23' in classes:
            nav23_cases.append(str(case_id))
            print(f"   ✓ Found NAV_23 patient: {case_id} (classes: {classes})")

    print(f"\n📊 Summary:")
    print(f"   Total NAV_23 patients found: {len(nav23_cases)}")
    print(f"   Case IDs: {', '.join(sorted(nav23_cases))}")
    print(f"   All classes in file: {sorted(all_classes)}")

    if len(nav23_cases) == 0:
        print("⚠️  WARNING: No NAV_23 patients found!")

    return nav23_cases


def fetch_all_facts_from_mongodb(case_ids):
    """
    Fetch ALL facts for NAV_23 patients from MongoDB

    ULTRA-DETAILED: Connect, query, validate data
    """
    log_section("STEP 2: Fetch All Facts from MongoDB", level=1)

    print(f"🔌 Connecting to MongoDB...")
    print(f"   URI: {MONGODB_URI}")
    print(f"   Database: {MONGO_DATABASE}")
    print(f"   Collection: {MONGO_COLLECTION}")

    try:
        client = pymongo.MongoClient(MONGODB_URI)
        db = client[MONGO_DATABASE]
        collection = db[MONGO_COLLECTION]
        print(f"✅ Connected successfully")
    except Exception as e:
        print(f"❌ ERROR connecting: {e}")
        raise

    # Get total count in collection
    total_in_collection = collection.count_documents({})
    print(f"   Total documents in collection: {total_in_collection}")

    # Fetch ALL facts for NAV_23 (including notes for now)
    print(f"\n🔍 Querying facts for case IDs: {case_ids}")
    all_facts = list(collection.find({'case_id': {'$in': case_ids}}))
    print(f"   ✅ Fetched {len(all_facts)} total facts (including notes)")

    # Show sample fact structure
    if all_facts:
        print(f"\n📋 Sample fact structure:")
        sample = all_facts[0]
        for key in sorted(sample.keys()):
            val = sample[key]
            if isinstance(val, str) and len(val) > 50:
                val = val[:50] + "..."
            print(f"      {key}: {val}")

    # Count facts per patient
    print(f"\n📊 Facts per patient:")
    patient_counts = Counter(f['case_id'] for f in all_facts)
    for case_id in sorted(patient_counts.keys()):
        print(f"      Patient {case_id}: {patient_counts[case_id]} facts")

    return all_facts


def identify_and_exclude_notes(all_facts):
    """
    Identify note/description fields and exclude them

    ULTRA-DETAILED: Check each field, log exclusions
    """
    log_section("STEP 3: Identify and Exclude Note/Description Fields", level=1)

    # Separate atomic facts from notes
    atomic_facts = []
    excluded_facts = []

    # Track which excluded fields we actually see
    excluded_fields_seen = set()

    for fact in all_facts:
        field_name = fact.get('field_name')

        if field_name in EXCLUDE_FIELDS:
            excluded_facts.append(fact)
            excluded_fields_seen.add(field_name)
        else:
            atomic_facts.append(fact)

    print(f"📊 Exclusion Summary:")
    print(f"   Total facts fetched: {len(all_facts)}")
    print(f"   Atomic facts (kept): {len(atomic_facts)}")
    print(f"   Note/description facts (excluded): {len(excluded_facts)}")
    print(f"   Exclusion rate: {len(excluded_facts)/len(all_facts)*100:.1f}%")

    print(f"\n🗑️  Excluded fields actually found in data:")
    for field in sorted(excluded_fields_seen):
        count = sum(1 for f in excluded_facts if f.get('field_name') == field)
        print(f"      {field}: {count} facts")

    print(f"\n📋 Defined exclusion list (from EXCLUDE_FIELDS):")
    for field in sorted(EXCLUDE_FIELDS):
        status = "✓ Found" if field in excluded_fields_seen else "✗ Not in data"
        print(f"      {status}: {field}")

    # Warn about potential notes not in exclude list
    print(f"\n🔍 Checking for potential missed note fields...")
    potential_notes = []
    for fact in atomic_facts:
        field_name = fact.get('field_name', '')
        # Check if field name contains note-like keywords
        if any(keyword in field_name.lower() for keyword in ['note', 'description', 'comment', 'detail']):
            potential_notes.append(field_name)

    if potential_notes:
        print(f"⚠️  WARNING: Found {len(set(potential_notes))} fields with note-like names:")
        for field in sorted(set(potential_notes)):
            print(f"      {field}")
        print(f"   ⚠️  Review these to confirm they are atomic facts!")
    else:
        print(f"✅ No note-like field names found in atomic facts")

    return atomic_facts, excluded_facts


def analyze_atomic_facts(atomic_facts):
    """
    Analyze atomic facts in detail

    ULTRA-DETAILED: Group by field, track values, categories
    """
    log_section("STEP 4: Analyze Atomic Facts", level=1)

    # Organize facts by field_name
    field_data = defaultdict(lambda: {
        'category': None,
        'count': 0,
        'sample_values': [],
        'case_ids': set(),
        'all_values': []
    })

    for fact in atomic_facts:
        field_name = fact.get('field_name')
        category = fact.get('category')
        value = fact.get('value')
        case_id = fact.get('case_id')

        if field_name:
            field_data[field_name]['category'] = category
            field_data[field_name]['count'] += 1
            field_data[field_name]['case_ids'].add(case_id)
            field_data[field_name]['all_values'].append(value)

            # Store sample values (limit to 5 unique)
            if len(field_data[field_name]['sample_values']) < 5:
                val_str = str(value)[:100]
                if val_str not in field_data[field_name]['sample_values']:
                    field_data[field_name]['sample_values'].append(val_str)

    print(f"📊 Analysis Summary:")
    print(f"   Total atomic facts: {len(atomic_facts)}")
    print(f"   Unique field names: {len(field_data)}")

    # Group by category
    by_category = defaultdict(list)
    for field, data in field_data.items():
        by_category[data['category']].append(field)

    print(f"   Unique categories: {len(by_category)}")
    print(f"\n📁 Fields by category:")
    for category in sorted(by_category.keys()):
        fields = by_category[category]
        print(f"      {category}: {len(fields)} fields")

    # Check for fields with very few facts (might be edge cases)
    print(f"\n🔍 Fields with sparse data (≤2 facts):")
    sparse_fields = {f: data for f, data in field_data.items() if data['count'] <= 2}
    if sparse_fields:
        for field in sorted(sparse_fields.keys()):
            data = sparse_fields[field]
            print(f"      {field}: {data['count']} facts in {len(data['case_ids'])} patients")
    else:
        print(f"      None - all fields have >2 facts")

    return field_data, by_category


def compare_with_tree(field_data):
    """
    Compare atomic facts with branching tree fields

    ULTRA-DETAILED: Check coverage, identify gaps
    """
    log_section("STEP 5: Compare with Branching Tree", level=1)

    all_fields = set(field_data.keys())

    print(f"📊 Coverage Analysis:")
    print(f"   Fields in MongoDB data: {len(all_fields)}")
    print(f"   Fields in branching tree: {len(FIELDS_IN_TREE)}")

    # Calculate coverage
    covered_fields = all_fields & FIELDS_IN_TREE
    missing_fields = all_fields - FIELDS_IN_TREE
    extra_fields = FIELDS_IN_TREE - all_fields

    coverage_percent = len(covered_fields) / len(all_fields) * 100 if all_fields else 0

    print(f"\n✅ COVERED (in both data and tree): {len(covered_fields)} fields ({coverage_percent:.1f}%)")
    print(f"❌ MISSING (in data but NOT in tree): {len(missing_fields)} fields")
    print(f"⚠️  EXTRA (in tree but NOT in data): {len(extra_fields)} fields")

    # Detailed breakdown by category
    print(f"\n📊 Coverage by Category:")
    categories = set(field_data[f]['category'] for f in all_fields)

    for category in sorted(categories):
        cat_fields = {f for f in all_fields if field_data[f]['category'] == category}
        cat_covered = cat_fields & FIELDS_IN_TREE
        cat_missing = cat_fields - FIELDS_IN_TREE

        cat_coverage = len(cat_covered) / len(cat_fields) * 100 if cat_fields else 0
        print(f"   {category}:")
        print(f"      Total: {len(cat_fields)} | Covered: {len(cat_covered)} | Missing: {len(cat_missing)} | Coverage: {cat_coverage:.0f}%")

    return covered_fields, missing_fields, extra_fields


def generate_ultra_detailed_report(case_ids, atomic_facts, excluded_facts, field_data,
                                    by_category, covered_fields, missing_fields, extra_fields):
    """
    Generate comprehensive report with ALL details
    """
    log_section("STEP 6: Generate Ultra-Detailed Report", level=1)

    report = []

    # Header
    report.append("=" * 120)
    report.append("NAV_23 BRANCHING TREE COVERAGE REPORT - ULTRA-DETAILED VERIFICATION")
    report.append("=" * 120)
    report.append("")
    report.append("This report provides exhaustive verification to ensure NO details are missed.")
    report.append("")

    # Executive Summary
    report.append("=" * 120)
    report.append("## EXECUTIVE SUMMARY")
    report.append("=" * 120)
    report.append("")
    report.append(f"NAV_23 Case IDs: {len(case_ids)}")
    report.append(f"Case IDs: {', '.join(sorted(case_ids))}")
    report.append("")
    report.append(f"Total Facts in MongoDB: {len(atomic_facts) + len(excluded_facts)}")
    report.append(f"  • Atomic Facts (kept): {len(atomic_facts)}")
    report.append(f"  • Note/Description Facts (excluded): {len(excluded_facts)}")
    report.append("")
    report.append(f"Unique Atomic Fact Fields: {len(field_data)}")
    report.append(f"Fields Defined in Branching Tree: {len(FIELDS_IN_TREE)}")
    report.append("")

    coverage_percent = len(covered_fields) / len(field_data) * 100 if field_data else 0
    report.append(f"✅ Fields COVERED (in both data & tree): {len(covered_fields)} ({coverage_percent:.1f}%)")
    report.append(f"❌ Fields MISSING (in data but NOT in tree): {len(missing_fields)}")
    report.append(f"⚠️  Fields EXTRA (in tree but NOT in data): {len(extra_fields)}")
    report.append("")

    if missing_fields:
        report.append(f"🚨 ACTION REQUIRED: {len(missing_fields)} fields need to be added to the branching tree!")
    else:
        report.append(f"🎉 PERFECT: 100% coverage - all atomic facts are in the tree!")
    report.append("")

    # Coverage by Category
    report.append("=" * 120)
    report.append("## COVERAGE BY CATEGORY")
    report.append("=" * 120)
    report.append("")

    for category in sorted(by_category.keys()):
        cat_fields = set(by_category[category])
        cat_covered = cat_fields & covered_fields
        cat_missing = cat_fields & missing_fields
        cat_coverage = len(cat_covered) / len(cat_fields) * 100 if cat_fields else 0

        status = "✅" if len(cat_missing) == 0 else "❌"
        report.append(f"{status} {category.upper()}")
        report.append(f"   Total fields: {len(cat_fields)}")
        report.append(f"   Covered: {len(cat_covered)} ({cat_coverage:.0f}%)")
        report.append(f"   Missing: {len(cat_missing)}")
        report.append("")

    # Detailed Missing Fields
    report.append("=" * 120)
    report.append("## ❌ MISSING FIELDS - DETAILED ANALYSIS")
    report.append("=" * 120)
    report.append("")

    if missing_fields:
        report.append(f"These {len(missing_fields)} atomic fact fields are in MongoDB but NOT in the branching tree:")
        report.append("")

        # Group by category
        missing_by_cat = defaultdict(list)
        for field in missing_fields:
            missing_by_cat[field_data[field]['category']].append(field)

        for category in sorted(missing_by_cat.keys()):
            report.append(f"### {category.upper()} ({len(missing_by_cat[category])} missing)")
            report.append("")

            for field in sorted(missing_by_cat[category]):
                data = field_data[field]
                report.append(f"  ❌ {field}")
                report.append(f"     • Category: {data['category']}")
                report.append(f"     • Occurrences: {data['count']} facts across {len(data['case_ids'])} patients")
                report.append(f"     • Patients: {', '.join(sorted(data['case_ids']))}")

                # Sample values
                if data['sample_values']:
                    report.append(f"     • Sample values:")
                    for i, val in enumerate(data['sample_values'], 1):
                        report.append(f"         {i}. {val}")

                # ACTION
                report.append(f"     • ⚠️  ACTION: Add this field to the branching tree")
                report.append(f"     • 💡 SUGGESTION: Place in appropriate branch based on clinical workflow")
                report.append("")
    else:
        report.append("🎉 NO MISSING FIELDS!")
        report.append("All atomic facts from NAV_23 data are represented in the branching tree.")
        report.append("")

    # Covered Fields (for completeness)
    report.append("=" * 120)
    report.append("## ✅ COVERED FIELDS - COMPLETE LIST")
    report.append("=" * 120)
    report.append("")
    report.append(f"These {len(covered_fields)} fields are properly covered in the branching tree:")
    report.append("")

    covered_by_cat = defaultdict(list)
    for field in covered_fields:
        covered_by_cat[field_data[field]['category']].append(field)

    for category in sorted(covered_by_cat.keys()):
        report.append(f"### {category.upper()} ({len(covered_by_cat[category])} fields)")
        report.append("")

        for field in sorted(covered_by_cat[category]):
            data = field_data[field]
            report.append(f"  ✅ {field}")
            report.append(f"     • Count: {data['count']} facts | Patients: {len(data['case_ids'])}")
            if data['sample_values']:
                val_str = ', '.join(data['sample_values'][:3])
                if len(val_str) > 80:
                    val_str = val_str[:80] + '...'
                report.append(f"     • Values: {val_str}")
            report.append("")

    # Extra Fields
    if extra_fields:
        report.append("=" * 120)
        report.append("## ⚠️  EXTRA FIELDS (In Tree but Not in NAV_23 Data)")
        report.append("=" * 120)
        report.append("")
        report.append(f"These {len(extra_fields)} fields are defined in the tree but don't have data in NAV_23:")
        report.append("")
        for field in sorted(extra_fields):
            report.append(f"  ⚠️  {field}")
        report.append("")
        report.append("NOTE: This is acceptable if these are valid fields that just don't happen")
        report.append("to have data in the 7 NAV_23 patients.")
        report.append("")

    # Excluded Fields
    report.append("=" * 120)
    report.append("## 📝 EXCLUDED FIELDS (Notes/Descriptions)")
    report.append("=" * 120)
    report.append("")
    report.append(f"These {len(EXCLUDE_FIELDS)} fields were explicitly excluded as non-atomic facts:")
    report.append("")

    # Show which ones actually had data
    excluded_with_data = set(f.get('field_name') for f in excluded_facts)

    for field in sorted(EXCLUDE_FIELDS):
        if field in excluded_with_data:
            count = sum(1 for f in excluded_facts if f.get('field_name') == field)
            report.append(f"  🗑️  {field} ({count} facts excluded)")
        else:
            report.append(f"  📋 {field} (defined but no data in NAV_23)")
    report.append("")

    # Recommendations
    report.append("=" * 120)
    report.append("## 💡 RECOMMENDATIONS & ACTION ITEMS")
    report.append("=" * 120)
    report.append("")

    if missing_fields:
        report.append(f"### 🚨 CRITICAL: Add {len(missing_fields)} Missing Fields")
        report.append("")
        report.append("To achieve 100% coverage of NAV_23 atomic facts:")
        report.append("")
        report.append("1. Review each missing field above")
        report.append("2. Determine appropriate placement in clinical workflow:")
        report.append("   • Family/Medical/Social history → Early in patient journey")
        report.append("   • Reproductive history → After demographics, before/alongside menopausal status")
        report.append("   • Laboratory values → After diagnosis, before treatment")
        report.append("3. Add fields to appropriate branches in the tree")
        report.append("4. Consider if any fields should be decision points vs. data fields")
        report.append("")

        # Group recommendations by where to add
        report.append("### Recommended Placement:")
        report.append("")

        if any('family_history' == field_data[f]['category'] for f in missing_fields):
            report.append("📌 FAMILY HISTORY fields → Add early in tree, possibly as branch point")
            report.append("   (May influence genetic testing decisions)")
            report.append("")

        if any('reproductive_history' == field_data[f]['category'] for f in missing_fields):
            report.append("📌 REPRODUCTIVE HISTORY fields → Add near menopausal_status")
            report.append("   (Risk factors for breast cancer)")
            report.append("")

        if any('social_history' == field_data[f]['category'] for f in missing_fields):
            report.append("📌 SOCIAL HISTORY fields → Add early, grouped together")
            report.append("   (Risk factors, not decision points)")
            report.append("")

        if any('laboratory' == field_data[f]['category'] for f in missing_fields):
            report.append("📌 LABORATORY fields → Add before treatment planning")
            report.append("   (Needed to assess treatment fitness)")
            report.append("")

        if any('medical_history' == field_data[f]['category'] for f in missing_fields):
            report.append("📌 MEDICAL HISTORY fields → Add early, may affect treatment decisions")
            report.append("   (Comorbidities influence therapy choice)")
            report.append("")
    else:
        report.append("🎉 EXCELLENT: Tree has 100% coverage!")
        report.append("")
        report.append("The branching tree includes all atomic facts found in NAV_23 patients.")
        report.append("")

    # Validation Checklist
    report.append("=" * 120)
    report.append("## ✓ VALIDATION CHECKLIST")
    report.append("=" * 120)
    report.append("")

    checks = [
        (len(case_ids) == 7, f"Correct number of NAV_23 patients (expected 7, found {len(case_ids)})"),
        (len(atomic_facts) > 0, f"Atomic facts fetched from MongoDB (found {len(atomic_facts)})"),
        (len(field_data) > 0, f"Unique fields identified (found {len(field_data)})"),
        (len(excluded_facts) > 0, f"Note fields properly excluded (excluded {len(excluded_facts)} facts)"),
        (coverage_percent >= 80, f"Coverage >= 80% (actual: {coverage_percent:.1f}%)"),
    ]

    for passed, description in checks:
        status = "✅" if passed else "❌"
        report.append(f"{status} {description}")
    report.append("")

    report.append("=" * 120)
    report.append("END OF REPORT")
    report.append("=" * 120)

    return '\n'.join(report)


def main():
    """Main execution with ultra-detailed logging"""

    print("\n")
    print("█" * 100)
    print("█                                                                                                  █")
    print("█                    ULTRA-DETAILED NAV_23 TREE COVERAGE VERIFICATION                            █")
    print("█                                                                                                  █")
    print("█" * 100)
    print("\n")

    # Step 1: Get NAV_23 case IDs
    case_ids = get_nav23_case_ids()

    if not case_ids:
        print("\n❌ ERROR: No NAV_23 case IDs found. Cannot proceed.")
        return

    # Step 2: Fetch all facts from MongoDB
    all_facts = fetch_all_facts_from_mongodb(case_ids)

    if not all_facts:
        print("\n❌ ERROR: No facts found in MongoDB for NAV_23 patients.")
        return

    # Step 3: Identify and exclude notes
    atomic_facts, excluded_facts = identify_and_exclude_notes(all_facts)

    # Step 4: Analyze atomic facts
    field_data, by_category = analyze_atomic_facts(atomic_facts)

    # Step 5: Compare with tree
    covered_fields, missing_fields, extra_fields = compare_with_tree(field_data)

    # Step 6: Generate report
    report = generate_ultra_detailed_report(
        case_ids, atomic_facts, excluded_facts, field_data,
        by_category, covered_fields, missing_fields, extra_fields
    )

    # Save report
    output_file = '../nav_23_tree_coverage_ULTRA_DETAILED.txt'
    with open(output_file, 'w') as f:
        f.write(report)

    log_section("VERIFICATION COMPLETE", level=1)
    print(f"📄 Ultra-detailed report saved to: {output_file}")
    print("")

    # Final summary
    print("=" * 100)
    print("FINAL SUMMARY")
    print("=" * 100)
    coverage_percent = len(covered_fields) / len(field_data) * 100 if field_data else 0
    print(f"NAV_23 Patients: {len(case_ids)}")
    print(f"Atomic Facts: {len(atomic_facts)}")
    print(f"Unique Fields: {len(field_data)}")
    print(f"✅ Covered: {len(covered_fields)} ({coverage_percent:.1f}%)")
    print(f"❌ Missing: {len(missing_fields)}")
    print(f"⚠️  Extra: {len(extra_fields)}")
    print("")

    if missing_fields:
        print(f"🚨 ACTION REQUIRED: {len(missing_fields)} fields need to be added to tree")
        print(f"   See detailed report: {output_file}")
    else:
        print(f"🎉 PERFECT: 100% coverage achieved!")

    print("=" * 100)
    print("")

    return case_ids, atomic_facts, excluded_facts, field_data, covered_fields, missing_fields, extra_fields


if __name__ == '__main__':
    main()
