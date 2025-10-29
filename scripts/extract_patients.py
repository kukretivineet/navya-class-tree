"""
Extract and classify patient data based on case classifications.

This script:
1. Reads caseid_classes.json to get case IDs and their classes
2. Reads both processed_parquet_patients.json AND processed_lungs_patients.json
3. Combines all patient data from both sources
4. Filters patients that exist in caseid_classes
5. Creates classified_patient_records.json with [patient_id, class, patient_data]

Output: src/data/processed_patients/classified_patient_records.json
"""

import json
from pathlib import Path

def extract_patients():
    # Define paths
    project_root = Path(__file__).parent.parent
    data_dir = project_root / "src" / "data"
    caseid_file = data_dir / "caseid_classes.json"
    parquet_patients_file = data_dir / "processed_parquet_patients.json"
    lungs_patients_file = data_dir / "processed_lungs_patients.json"
    output_dir = data_dir / "processed_patients"
    output_file = output_dir / "classified_patient_records.json"

    # Read caseid_classes.json
    print("Reading caseid_classes.json...")
    with open(caseid_file, 'r') as f:
        case_classes = json.load(f)

    # Create a mapping: case_id -> class
    case_id_to_class = {}
    for item in case_classes:
        case_id = item['case_id']
        classes = item['class']
        # Handle multiple entries for same case_id (keep the class info)
        if case_id not in case_id_to_class:
            case_id_to_class[case_id] = classes
        else:
            # Merge classes if there are duplicates
            existing_classes = set(case_id_to_class[case_id])
            new_classes = set(classes)
            case_id_to_class[case_id] = list(existing_classes.union(new_classes))

    print(f"Found {len(case_id_to_class)} unique case IDs with classes")

    # Read both patient files
    print("\nReading patient data files...")
    print("- processed_parquet_patients.json...")
    with open(parquet_patients_file, 'r') as f:
        parquet_patients = json.load(f)
    print(f"  Found {len(parquet_patients)} parquet patients")

    print("- processed_lungs_patients.json...")
    with open(lungs_patients_file, 'r') as f:
        lungs_patients = json.load(f)
    print(f"  Found {len(lungs_patients)} lungs patients")

    # Combine all patients
    all_patients = parquet_patients + lungs_patients
    print(f"\nTotal combined patients: {len(all_patients)}")

    # Extract and merge patients
    merged_data = []
    matched_from_parquet = 0
    matched_from_lungs = 0

    print("\nMatching patients with classifications...")

    # Process parquet patients
    for patient in parquet_patients:
        patient_id = patient.get('case_id')
        try:
            patient_id_int = int(patient_id) if isinstance(patient_id, str) else patient_id
        except (ValueError, TypeError):
            continue

        if patient_id_int in case_id_to_class:
            merged_record = {
                'patient_id': patient_id,
                'class': case_id_to_class[patient_id_int],
                'source': 'parquet',
                'patient_data': patient
            }
            merged_data.append(merged_record)
            matched_from_parquet += 1

    # Process lungs patients
    for patient in lungs_patients:
        patient_id = patient.get('case_id')
        try:
            patient_id_int = int(patient_id) if isinstance(patient_id, str) else patient_id
        except (ValueError, TypeError):
            continue

        if patient_id_int in case_id_to_class:
            merged_record = {
                'patient_id': patient_id,
                'class': case_id_to_class[patient_id_int],
                'source': 'lungs',
                'patient_data': patient
            }
            merged_data.append(merged_record)
            matched_from_lungs += 1

    total_matched = matched_from_parquet + matched_from_lungs
    print(f"✓ Matched {total_matched} patients with classifications:")
    print(f"  - From parquet: {matched_from_parquet}")
    print(f"  - From lungs: {matched_from_lungs}")
    print(f"  - Skipped: {len(all_patients) - total_matched} (no classification)")

    # Save merged data
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"\nSaving classified patient records to {output_file}...")
    with open(output_file, 'w') as f:
        json.dump(merged_data, f, indent=2)

    print(f"\n✓ Successfully created classified_patient_records.json")
    print(f"  Total classified records: {len(merged_data)}")
    print(f"  Output location: {output_file}")

    return merged_data

if __name__ == "__main__":
    extract_patients()
