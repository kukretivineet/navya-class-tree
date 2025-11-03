#!/usr/bin/env python3
"""
Extract NAV_15 Patient Data from MongoDB
"""

import pymongo
import json

# MongoDB connection
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions)
EXCLUDE_FIELDS = {
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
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

    # Fetch all facts, excluding notes/descriptions
    facts = list(collection.find({
        'case_id': {'$in': case_ids},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    return facts


def organize_by_patient(facts):
    """Organize facts by patient for analysis"""
    patients = {}

    for fact in facts:
        case_id = fact.get('case_id')
        field_name = fact.get('field_name')
        value = fact.get('value')
        category = fact.get('category')

        if case_id not in patients:
            patients[case_id] = {}

        patients[case_id][field_name] = {
            'value': value,
            'category': category
        }

    return patients


def main():
    print("=" * 80)
    print("Extracting NAV_15 Patient Data")
    print("=" * 80)
    print()

    # Step 1: Get case IDs
    case_ids = get_nav15_case_ids()
    print(f"Found {len(case_ids)} NAV_15 patients")
    print(f"Case IDs: {', '.join(case_ids)}")
    print()

    # Step 2: Fetch facts
    facts = fetch_nav15_facts(case_ids)
    print(f"Fetched {len(facts)} atomic facts from MongoDB")
    print()

    # Step 3: Organize by patient
    patients = organize_by_patient(facts)

    # Save to JSON
    output_file = '../nav_15.json'
    with open(output_file, 'w') as f:
        json.dump(patients, f, indent=2)

    print(f"✅ Patient data saved to: {output_file}")
    print()

    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Patients: {len(patients)}")
    print(f"Total Facts: {len(facts)}")
    print(f"Avg Facts per Patient: {len(facts)/len(patients):.1f}")
    print()


if __name__ == '__main__':
    main()
