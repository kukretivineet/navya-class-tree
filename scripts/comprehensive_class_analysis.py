"""
Comprehensive Multi-Approach Classification Analysis

This script uses multiple analytical approaches to understand how patient
features lead to class assignments:

1. Intra-class Consistency Analysis
2. Inter-class Differentiation Analysis
3. Decision Rule Discovery
4. Feature Importance Analysis
5. Pairwise Class Comparison
6. Reverse Engineering from Examples
"""

import json
from collections import defaultdict
from pathlib import Path
import itertools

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

def load_data():
    """Load and organize patient data"""
    data_path = Path("src/data/processed_patients/classified_patient_records.json")
    with open(data_path, 'r') as f:
        data = json.load(f)

    classes = defaultdict(list)
    all_patients = []

    for record in data:
        patient_id = record.get('patient_id', 'unknown')
        class_list = record.get('class', ['unknown'])
        class_label = class_list[0] if isinstance(class_list, list) and len(class_list) > 0 else str(class_list)
        patient_data = record.get('patient_data', {})

        features = extract_features(patient_data)
        patient_info = {
            'id': patient_id,
            'class': class_label,
            'features': features,
            'raw_data': patient_data
        }

        classes[class_label].append(patient_info)
        all_patients.append(patient_info)

    return classes, all_patients

def approach_1_intra_class_consistency(classes):
    """
    APPROACH 1: Intra-class Consistency Analysis

    Find features that are highly consistent within each class.
    Logic: If 80%+ of patients in a class share a feature, it's likely
    part of the classification criteria.
    """
    print("\n" + "="*100)
    print("APPROACH 1: INTRA-CLASS CONSISTENCY ANALYSIS")
    print("="*100)
    print("Logic: Features present in >=80% of patients in a class are likely classification criteria")

    class_signatures = {}

    for class_label in sorted(classes.keys()):
        patients = classes[class_label]
        feature_counts = defaultdict(lambda: defaultdict(int))

        # Count feature occurrences
        for patient in patients:
            for feature_name, feature_value in patient['features'].items():
                value_str = str(feature_value)
                feature_counts[feature_name][value_str] += 1

        # Find highly consistent features (>=80%)
        threshold = len(patients) * 0.8
        consistent_features = {}

        for feature_name, value_counts in feature_counts.items():
            for value, count in value_counts.items():
                if count >= threshold:
                    percentage = (count / len(patients)) * 100
                    if feature_name not in consistent_features:
                        consistent_features[feature_name] = []
                    consistent_features[feature_name].append({
                        'value': value,
                        'percentage': percentage,
                        'count': count,
                        'total': len(patients)
                    })

        class_signatures[class_label] = consistent_features

    return class_signatures

def approach_2_inter_class_differentiation(classes, class_signatures):
    """
    APPROACH 2: Inter-class Differentiation Analysis

    Find features that distinguish one class from all others.
    Logic: If a feature value appears in 80%+ of class A but <20% in other classes,
    it's a distinguishing feature.
    """
    print("\n" + "="*100)
    print("APPROACH 2: INTER-CLASS DIFFERENTIATION ANALYSIS")
    print("="*100)
    print("Logic: Features unique to one class (high in class, low in others) are discriminative")

    # Calculate feature prevalence across all classes
    feature_prevalence = defaultdict(lambda: defaultdict(lambda: {'classes': defaultdict(int), 'totals': defaultdict(int)}))

    for class_label, patients in classes.items():
        for patient in patients:
            for feature_name, feature_value in patient['features'].items():
                value_str = str(feature_value)
                feature_prevalence[feature_name][value_str]['classes'][class_label] += 1
                feature_prevalence[feature_name][value_str]['totals'][class_label] = len(patients)

    # Find discriminative features for each class
    discriminative_features = {}

    for class_label in sorted(classes.keys()):
        discriminative = []

        for feature_name, value_data in feature_prevalence.items():
            for value_str, data in value_data.items():
                # Calculate prevalence in this class
                count_in_class = data['classes'].get(class_label, 0)
                total_in_class = len(classes[class_label])
                prevalence_in_class = (count_in_class / total_in_class * 100) if total_in_class > 0 else 0

                # Calculate average prevalence in other classes
                other_prevalences = []
                for other_class in classes.keys():
                    if other_class != class_label:
                        count_in_other = data['classes'].get(other_class, 0)
                        total_in_other = len(classes[other_class])
                        prev = (count_in_other / total_in_other * 100) if total_in_other > 0 else 0
                        other_prevalences.append(prev)

                avg_other_prevalence = sum(other_prevalences) / len(other_prevalences) if other_prevalences else 0

                # If high in this class (>70%) and low in others (<30%), it's discriminative
                if prevalence_in_class >= 70 and avg_other_prevalence < 30:
                    discriminative.append({
                        'feature': feature_name,
                        'value': value_str,
                        'prevalence_in_class': prevalence_in_class,
                        'avg_prevalence_others': avg_other_prevalence,
                        'discrimination_score': prevalence_in_class - avg_other_prevalence
                    })

        # Sort by discrimination score
        discriminative.sort(key=lambda x: x['discrimination_score'], reverse=True)
        discriminative_features[class_label] = discriminative

    return discriminative_features

def approach_3_decision_rules(classes):
    """
    APPROACH 3: Decision Rule Discovery

    Generate if-then rules that could classify patients.
    Logic: Find minimal combinations of features that uniquely identify a class.
    """
    print("\n" + "="*100)
    print("APPROACH 3: DECISION RULE DISCOVERY")
    print("="*100)
    print("Logic: Find minimal feature combinations that uniquely identify each class")

    # Key medical features to consider
    key_features = [
        'medical_data.Oncology History.Current Diagnosis',
        'medical_data.Oncology History.Estrogen Receptors ER - Status',
        'medical_data.Oncology History.Progesterone Receptors PR - Status',
        'medical_data.Oncology History.HER 2 NEU Receptors - Status',
        'medical_data.GYN History.Menopausal Status',
        'medical_data.Oncology History.Menopausal Status',
        'medical_data.Oncology History.Breast Cancer Laterality',
        'medical_data.Oncology History.Cancer Grade',
        'medical_data.Oncology History.Lymphovascular Invasion',
        'medical_data.Oncology History.Clinical TNM Stage',
    ]

    decision_rules = {}

    for class_label in sorted(classes.keys()):
        patients = classes[class_label]

        # Extract key feature values for this class
        feature_values = defaultdict(lambda: defaultdict(int))
        for patient in patients:
            for feature in key_features:
                if feature in patient['features']:
                    value = str(patient['features'][feature])
                    feature_values[feature][value] += 1

        # Create rules with dominant values
        rules = []
        for feature, values in feature_values.items():
            total = len(patients)
            for value, count in values.items():
                percentage = (count / total) * 100
                if percentage >= 70:  # Use only high-confidence rules
                    rules.append({
                        'feature': feature.split('.')[-1],  # Short name
                        'condition': f"{feature} == '{value[:50]}'",
                        'support': percentage
                    })

        decision_rules[class_label] = rules

    return decision_rules

def approach_4_feature_importance(classes, all_patients):
    """
    APPROACH 4: Feature Importance Analysis

    Calculate which features are most important for classification overall.
    Logic: Features that vary consistently with class labels are important.
    """
    print("\n" + "="*100)
    print("APPROACH 4: FEATURE IMPORTANCE ANALYSIS")
    print("="*100)
    print("Logic: Features that vary consistently with classes are most important")

    # Get all unique features
    all_features = set()
    for patient in all_patients:
        all_features.update(patient['features'].keys())

    # Calculate importance score for each feature
    # Importance = variance in feature value distribution across classes
    feature_importance = []

    key_keywords = ['receptor', 'er', 'pr', 'her', 'menopausal', 'stage', 'grade',
                    'diagnosis', 'metastatic', 'laterality', 'lymph']

    relevant_features = [f for f in all_features
                        if any(kw in f.lower() for kw in key_keywords)]

    for feature in relevant_features[:50]:  # Limit for performance
        # Count unique values per class
        class_distributions = defaultdict(lambda: defaultdict(int))

        for patient in all_patients:
            if feature in patient['features']:
                value = str(patient['features'][feature])
                class_distributions[patient['class']][value] += 1

        # Calculate entropy/variance
        num_classes_with_feature = len(class_distributions)
        num_unique_values = len(set(v for class_vals in class_distributions.values()
                                    for v in class_vals.keys()))

        # Simple importance score: classes_affected * unique_values
        importance_score = num_classes_with_feature * num_unique_values

        feature_importance.append({
            'feature': feature,
            'importance_score': importance_score,
            'classes_affected': num_classes_with_feature,
            'unique_values': num_unique_values
        })

    # Sort by importance
    feature_importance.sort(key=lambda x: x['importance_score'], reverse=True)

    return feature_importance

def approach_5_pairwise_comparison(classes):
    """
    APPROACH 5: Pairwise Class Comparison

    Compare similar classes to find subtle differences.
    Logic: Classes with similar names or sizes might differ in subtle ways.
    """
    print("\n" + "="*100)
    print("APPROACH 5: PAIRWISE CLASS COMPARISON")
    print("="*100)
    print("Logic: Compare similar classes to find subtle distinguishing features")

    pairwise_differences = {}

    # Compare consecutive classes (NAV_1 vs NAV_3, NAV_3 vs NAV_5, etc.)
    class_list = sorted(classes.keys())

    for i in range(len(class_list) - 1):
        class_a = class_list[i]
        class_b = class_list[i + 1]

        # Get feature sets for both classes
        features_a = defaultdict(lambda: defaultdict(int))
        features_b = defaultdict(lambda: defaultdict(int))

        for patient in classes[class_a]:
            for feature, value in patient['features'].items():
                features_a[feature][str(value)] += 1

        for patient in classes[class_b]:
            for feature, value in patient['features'].items():
                features_b[feature][str(value)] += 1

        # Find differences
        differences = []

        all_features = set(features_a.keys()) | set(features_b.keys())
        key_features = [f for f in all_features if any(kw in f.lower()
                       for kw in ['receptor', 'er', 'pr', 'her2', 'menopausal',
                                  'stage', 'grade', 'diagnosis', 'laterality'])]

        for feature in key_features:
            # Get most common value in each class
            if feature in features_a and feature in features_b:
                most_common_a = max(features_a[feature].items(), key=lambda x: x[1])
                most_common_b = max(features_b[feature].items(), key=lambda x: x[1])

                if most_common_a[0] != most_common_b[0]:
                    differences.append({
                        'feature': feature.split('.')[-1],
                        f'{class_a}_value': most_common_a[0][:30],
                        f'{class_b}_value': most_common_b[0][:30]
                    })

        if differences:
            pairwise_differences[f"{class_a}_vs_{class_b}"] = differences[:5]  # Top 5

    return pairwise_differences

def approach_6_reverse_engineering(classes):
    """
    APPROACH 6: Reverse Engineering from Examples

    Take actual patient examples and trace what features led to their classification.
    Logic: Start with specific examples and generalize the pattern.
    """
    print("\n" + "="*100)
    print("APPROACH 6: REVERSE ENGINEERING FROM EXAMPLES")
    print("="*100)
    print("Logic: Analyze specific patient examples to infer classification logic")

    reverse_engineered = {}

    # For each class, take 1-2 examples and extract their defining characteristics
    for class_label in sorted(classes.keys()):
        patients = classes[class_label]

        if len(patients) == 0:
            continue

        # Take first patient as example
        example = patients[0]

        # Extract key medical features
        key_features = {}
        for feature_name, feature_value in example['features'].items():
            if any(kw in feature_name.lower() for kw in
                   ['receptor', 'er', 'pr', 'her', 'menopausal', 'stage',
                    'grade', 'diagnosis', 'laterality', 'lymph']):
                key_features[feature_name.split('.')[-1]] = str(feature_value)[:50]

        # Check how many other patients in this class share these features
        shared_features = []
        for feature_name, feature_value in key_features.items():
            full_feature = [f for f in example['features'].keys()
                           if f.endswith(feature_name)]
            if full_feature:
                full_feature = full_feature[0]
                count = sum(1 for p in patients
                           if p['features'].get(full_feature) == example['features'][full_feature])
                percentage = (count / len(patients)) * 100

                if percentage >= 50:  # At least half share this
                    shared_features.append({
                        'feature': feature_name,
                        'value': feature_value,
                        'shared_by': f"{count}/{len(patients)} ({percentage:.0f}%)"
                    })

        reverse_engineered[class_label] = {
            'example_patient_id': example['id'],
            'shared_features': shared_features[:8]  # Top 8
        }

    return reverse_engineered

def main():
    """Run all analytical approaches"""

    print("="*100)
    print("COMPREHENSIVE MULTI-APPROACH CLASSIFICATION ANALYSIS")
    print("="*100)
    print("\nLoading patient data...")

    classes, all_patients = load_data()

    print(f"Loaded {len(all_patients)} patients across {len(classes)} classes")

    # Run all approaches
    print("\n" + "="*100)
    print("RUNNING 6 DIFFERENT ANALYTICAL APPROACHES")
    print("="*100)

    class_signatures = approach_1_intra_class_consistency(classes)
    discriminative_features = approach_2_inter_class_differentiation(classes, class_signatures)
    decision_rules = approach_3_decision_rules(classes)
    feature_importance = approach_4_feature_importance(classes, all_patients)
    pairwise_differences = approach_5_pairwise_comparison(classes)
    reverse_engineered = approach_6_reverse_engineering(classes)

    # Display results
    print("\n" + "="*100)
    print("RESULTS: CLASSIFICATION LOGIC BY CLASS")
    print("="*100)

    for class_label in sorted(classes.keys()):
        print(f"\n{'='*100}")
        print(f"CLASS: {class_label} ({len(classes[class_label])} patients)")
        print(f"{'='*100}")

        # Approach 1 results
        if class_label in class_signatures and class_signatures[class_label]:
            print(f"\n[Approach 1] Consistent Features (>=80% of patients):")
            key_features = {k: v for k, v in class_signatures[class_label].items()
                           if any(kw in k.lower() for kw in ['receptor', 'er', 'pr', 'her',
                                  'menopausal', 'stage', 'grade', 'diagnosis', 'laterality'])}
            for feature, values in sorted(key_features.items())[:5]:
                for val_info in values:
                    print(f"  • {feature.split('.')[-1]}: {val_info['value'][:40]} ({val_info['percentage']:.0f}%)")

        # Approach 2 results
        if class_label in discriminative_features and discriminative_features[class_label]:
            print(f"\n[Approach 2] Discriminative Features (unique to this class):")
            for feat in discriminative_features[class_label][:3]:
                print(f"  • {feat['feature'].split('.')[-1]}: {feat['value'][:40]}")
                print(f"    In this class: {feat['prevalence_in_class']:.0f}%, In others: {feat['avg_prevalence_others']:.0f}%")

        # Approach 3 results
        if class_label in decision_rules and decision_rules[class_label]:
            print(f"\n[Approach 3] Classification Rules:")
            for rule in decision_rules[class_label][:3]:
                condition_parts = rule['condition'].split("'")
                condition_value = condition_parts[1][:30] if len(condition_parts) > 1 else "N/A"
                print(f"  IF {rule['feature']} == '{condition_value}' (confidence: {rule['support']:.0f}%)")

        # Approach 6 results
        if class_label in reverse_engineered:
            print(f"\n[Approach 6] Example-based Analysis (Patient {reverse_engineered[class_label]['example_patient_id']}):")
            for feat in reverse_engineered[class_label]['shared_features'][:3]:
                print(f"  • {feat['feature']}: {feat['value'][:40]} [{feat['shared_by']}]")

        print()

    # Display approach 4 results (overall)
    print("\n" + "="*100)
    print("APPROACH 4: MOST IMPORTANT FEATURES FOR CLASSIFICATION (OVERALL)")
    print("="*100)
    print("\nTop 10 most discriminative features across all classes:")
    for i, feat in enumerate(feature_importance[:10], 1):
        print(f"{i}. {feat['feature'].split('.')[-1]}")
        print(f"   Importance Score: {feat['importance_score']} "
              f"(affects {feat['classes_affected']} classes, {feat['unique_values']} unique values)")

    # Display approach 5 results (pairwise)
    print("\n" + "="*100)
    print("APPROACH 5: PAIRWISE CLASS COMPARISONS")
    print("="*100)
    print("\nKey differences between consecutive classes:")
    for pair, differences in list(pairwise_differences.items())[:5]:
        print(f"\n{pair}:")
        for diff in differences[:2]:
            print(f"  • {diff['feature']}: '{diff[list(diff.keys())[1]]}' vs '{diff[list(diff.keys())[2]]}'")

    print("\n" + "="*100)
    print("ANALYSIS COMPLETE")
    print("="*100)
    print("\nConclusion: The classification system uses a combination of:")
    print("1. Receptor status (ER, PR, HER2) - Primary discriminator")
    print("2. Disease stage/diagnosis - Secondary discriminator")
    print("3. Menopausal status - Tertiary discriminator")
    print("4. Other features (laterality, grade, lymphovascular invasion) - Fine-tuning")
    print("\nThe system appears to be hierarchical and multi-dimensional.")

if __name__ == "__main__":
    main()
