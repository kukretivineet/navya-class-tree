#!/usr/bin/env python3
"""
Extract NAV_31 Patient Data from MongoDB
"""

import pymongo
import json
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

def get_nav31_case_ids():
    """Extract NAV_31 case IDs from caseid_classes.json"""
    with open('../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav31_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if 'NAV_31' in classes:
            nav31_cases.append(str(entry['case_id']))

    # Remove duplicates
    nav31_cases = list(set(nav31_cases))
    return nav31_cases

def fetch_nav31_facts(case_ids):
    """Fetch all atomic facts for NAV_31 patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    # Fetch facts, excluding notes/descriptions
    facts = list(collection.find({
        'case_id': {'$in': case_ids},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    return facts

def organize_patient_data(facts):
    """Organize facts by patient case_id"""
    patient_data = defaultdict(list)

    for fact in facts:
        case_id = fact.get('case_id')
        patient_data[case_id].append({
            'field_name': fact.get('field_name'),
            'category': fact.get('category'),
            'value': fact.get('value'),
            'data_type': fact.get('data_type')
        })

    return dict(patient_data)

def main():
    print("=" * 60)
    print("NAV_31 Patient Data Extraction")
    print("=" * 60)

    # Step 1: Get case IDs
    case_ids = get_nav31_case_ids()
    print(f"\nFound {len(case_ids)} NAV_31 patients:")
    for case_id in sorted(case_ids):
        print(f"  - {case_id}")

    # Step 2: Fetch facts from MongoDB
    print(f"\nFetching atomic facts from MongoDB...")
    facts = fetch_nav31_facts(case_ids)
    print(f"Retrieved {len(facts)} atomic facts")

    # Step 3: Organize by patient
    patient_data = organize_patient_data(facts)

    # Step 4: Save to JSON
    output_file = 'nav_31.json'
    with open(output_file, 'w') as f:
        json.dump(patient_data, f, indent=2)

    print(f"\n✅ Patient data saved to: {output_file}")

    # Summary statistics
    print("\n" + "=" * 60)
    print("Summary Statistics:")
    print("=" * 60)
    for case_id in sorted(patient_data.keys()):
        num_facts = len(patient_data[case_id])
        print(f"  Case {case_id}: {num_facts} facts")

    print(f"\nTotal patients: {len(patient_data)}")
    print(f"Total facts: {len(facts)}")

if __name__ == '__main__':
    main()
