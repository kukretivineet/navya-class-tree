import json
from collections import defaultdict
from pathlib import Path

def extract_classification_logic():
    """Extract the distinguishing logic for each class"""

    # Load the data
    data_path = Path("src/data/processed_patients/classified_patient_records.json")
    with open(data_path, 'r') as f:
        data = json.load(f)

    # Group patients by class
    classes = defaultdict(list)
    for record in data:
        patient_id = record.get('patient_id', 'unknown')
        class_list = record.get('class', ['unknown'])
        class_label = class_list[0] if isinstance(class_list, list) and len(class_list) > 0 else str(class_list)
        patient_data = record.get('patient_data', {})
        classes[class_label].append((patient_id, patient_data, record))

    def extract_features(data, prefix=""):
        """Recursively extract features from nested patient data"""
        features = {}
        if isinstance(data, dict):
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    features.update(extract_features(value, full_key))
                else:
                    features[full_key] = value
        return features

    # Key medical features to focus on
    key_feature_keywords = [
        'menopausal', 'stage', 'grade', 'receptor', 'her', 'brca',
        'diagnosis', 'age', 'gender', 'tumor', 'node', 'metastasis',
        'er', 'pr', 'tnm', 'invasive', 'ductal', 'lobular',
        'lymph', 'positive', 'negative', 'laterality'
    ]

    print("="*100)
    print("CLASSIFICATION LOGIC SUMMARY")
    print("="*100)
    print(f"\nTotal Classes: {len(classes)}")
    print(f"Total Patients: {len(data)}\n")

    # Analyze each class
    class_signatures = {}

    for class_label in sorted(classes.keys()):
        patients = classes[class_label]
        print(f"\n{'='*100}")
        print(f"CLASS: {class_label}")
        print(f"Patient Count: {len(patients)}")
        print(f"{'='*100}")

        # Extract all features for this class
        feature_counts = defaultdict(lambda: defaultdict(int))

        for patient_id, patient_data, record in patients:
            features = extract_features(patient_data)
            for feature_name, feature_value in features.items():
                value_str = str(feature_value)
                feature_counts[feature_name][value_str] += 1

        # Find features that are highly consistent (>70%) in this class
        class_signature = {}
        for feature_name, value_counts in feature_counts.items():
            total = len(patients)
            for value, count in value_counts.items():
                percentage = (count / total) * 100
                if percentage >= 70:  # At least 70% of patients have this feature
                    if feature_name not in class_signature:
                        class_signature[feature_name] = []
                    class_signature[feature_name].append({
                        'value': value,
                        'percentage': percentage,
                        'count': count
                    })

        # Filter to key medical features only
        key_features = {}
        for feature_name, values in class_signature.items():
            if any(keyword in feature_name.lower() for keyword in key_feature_keywords):
                key_features[feature_name] = values

        class_signatures[class_label] = key_features

        # Display the distinguishing features
        if key_features:
            print("\nKEY DISTINGUISHING FEATURES (present in >=70% of patients):")
            for feature_name in sorted(key_features.keys()):
                for value_info in key_features[feature_name]:
                    value_str = value_info['value']
                    percentage = value_info['percentage']
                    # Truncate long values
                    display_value = value_str[:80] + "..." if len(value_str) > 80 else value_str
                    print(f"  - {feature_name}: {display_value}")
                    print(f"    Prevalence: {percentage:.1f}% ({value_info['count']}/{len(patients)} patients)")
        else:
            print("\nNo highly consistent key medical features found for this class.")

        print(f"\nSample Patient IDs: {[pid for pid, _, _ in patients[:3]]}")

    # Cross-class comparison
    print(f"\n\n{'='*100}")
    print("CROSS-CLASS FEATURE COMPARISON")
    print(f"{'='*100}\n")

    # Find features that differentiate classes
    all_feature_names = set()
    for features in class_signatures.values():
        all_feature_names.update(features.keys())

    # Focus on most important differentiating features
    important_features = [
        'medical_data.Oncology History.Current Diagnosis',
        'medical_data.GYN History.Menopausal Status',
        'medical_data.Oncology History.Menopausal Status',
        'medical_data.Oncology History.Estrogen Receptors ER - Status',
        'medical_data.Oncology History.Progesterone Receptors PR - Status',
        'medical_data.Oncology History.HER 2 NEU Receptors - Status',
        'medical_data.Oncology History.Cancer Grade',
        'medical_data.Oncology History.Malignant Breast Disease',
        'medical_data.Oncology History.Breast Cancer Laterality',
    ]

    for feature_name in important_features:
        if any(feature_name in sig for sig in class_signatures.values()):
            print(f"\n{feature_name}:")
            print("-" * 100)
            for class_label in sorted(classes.keys()):
                if feature_name in class_signatures[class_label]:
                    for value_info in class_signatures[class_label][feature_name]:
                        display_value = value_info['value'][:60]
                        print(f"  {class_label:10s}: {display_value:60s} ({value_info['percentage']:.1f}%)")

    # Generate classification rules
    print(f"\n\n{'='*100}")
    print("SUGGESTED CLASSIFICATION RULES")
    print(f"{'='*100}\n")

    for class_label in sorted(classes.keys()):
        print(f"\n{class_label}:")
        print("-" * 80)

        features = class_signatures[class_label]
        if not features:
            print("  No clear distinguishing pattern identified.")
            continue

        # Try to identify the most distinguishing features
        rules = []
        for feature_name in sorted(features.keys()):
            for value_info in features[feature_name]:
                if value_info['percentage'] >= 80:  # Very consistent
                    rules.append(f"  - {feature_name} = '{value_info['value'][:60]}' ({value_info['percentage']:.0f}%)")

        if rules:
            print("  Highly consistent features:")
            for rule in rules[:10]:  # Show top 10
                print(rule)
        else:
            print("  Less consistent class - may need more analysis")

if __name__ == "__main__":
    extract_classification_logic()
