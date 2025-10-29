"""
Automated Patient Classification Verification System

This script implements the decision trees from CLASS_VERIFICATION_TREES_MANUAL.md
as executable code. It verifies if patients match their assigned class.

Usage:
    python automated_class_verification.py

Output:
    - Verification results for each patient
    - Summary statistics
    - Failed verification details
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# ============================================================================
# Data Structures
# ============================================================================

class VerificationResult(Enum):
    """Verification outcome"""
    VERIFIED = "✓ VERIFIED"
    FAILED = "✗ FAILED"
    SKIP = "⊘ SKIPPED"


@dataclass
class CheckResult:
    """Result of a single check in the tree"""
    step: int
    check_name: str
    expected: Any
    actual: Any
    passed: bool
    message: str


@dataclass
class PatientVerification:
    """Complete verification result for a patient"""
    patient_id: str
    assigned_class: str
    result: VerificationResult
    checks: List[CheckResult]
    failure_point: Optional[str] = None


# ============================================================================
# Feature Extraction
# ============================================================================

def extract_features(data: Dict, prefix: str = "") -> Dict[str, Any]:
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


def get_feature(features: Dict[str, Any], feature_path: str) -> Optional[Any]:
    """Get feature value by path, handling missing features"""
    # Try exact match
    if feature_path in features:
        return features[feature_path]

    # Try partial match (last component of path)
    feature_name = feature_path.split('.')[-1]
    for key, value in features.items():
        if key.endswith(feature_name):
            return value

    return None


# ============================================================================
# Decision Tree Nodes
# ============================================================================

class TreeNode:
    """Base class for decision tree nodes"""

    def check(self, features: Dict[str, Any]) -> Tuple[bool, CheckResult]:
        """Check if patient passes this node"""
        raise NotImplementedError


class FeatureCheck(TreeNode):
    """Check if a feature matches expected value"""

    def __init__(self, step: int, feature_path: str, expected_value: Any,
                 check_name: str = None, partial_match: bool = False):
        self.step = step
        self.feature_path = feature_path
        self.expected_value = expected_value
        self.check_name = check_name or feature_path.split('.')[-1]
        self.partial_match = partial_match

    def check(self, features: Dict[str, Any]) -> Tuple[bool, CheckResult]:
        """Check if feature matches expected value"""
        actual = get_feature(features, self.feature_path)

        # Handle missing feature
        if actual is None:
            return False, CheckResult(
                step=self.step,
                check_name=self.check_name,
                expected=self.expected_value,
                actual="<MISSING>",
                passed=False,
                message=f"Feature '{self.check_name}' not found"
            )

        # Convert to strings for comparison
        actual_str = str(actual).strip()
        expected_str = str(self.expected_value).strip()

        # Check match (exact or partial)
        if self.partial_match:
            passed = expected_str.lower() in actual_str.lower()
        else:
            passed = actual_str.lower() == expected_str.lower()

        return passed, CheckResult(
            step=self.step,
            check_name=self.check_name,
            expected=expected_str,
            actual=actual_str,
            passed=passed,
            message=f"Expected '{expected_str}', got '{actual_str}'"
        )


class DefaultCheck(TreeNode):
    """Always passes - for catch-all classes"""

    def __init__(self, step: int, message: str = "Default/Catch-all class"):
        self.step = step
        self.message = message

    def check(self, features: Dict[str, Any]) -> Tuple[bool, CheckResult]:
        """Always returns True"""
        return True, CheckResult(
            step=self.step,
            check_name="Default",
            expected="Any",
            actual="N/A",
            passed=True,
            message=self.message
        )


# ============================================================================
# Verification Trees
# ============================================================================

class VerificationTree:
    """Represents a verification tree for a class"""

    def __init__(self, class_label: str, nodes: List[TreeNode],
                 description: str = ""):
        self.class_label = class_label
        self.nodes = nodes
        self.description = description

    def verify(self, features: Dict[str, Any]) -> PatientVerification:
        """
        Traverse the tree and verify patient
        Returns PatientVerification with complete results
        """
        checks = []

        # Traverse each node in sequence
        for node in self.nodes:
            passed, check_result = node.check(features)
            checks.append(check_result)

            # If any check fails, stop traversal
            if not passed:
                return PatientVerification(
                    patient_id="",  # Will be set by caller
                    assigned_class=self.class_label,
                    result=VerificationResult.FAILED,
                    checks=checks,
                    failure_point=f"Step {check_result.step}: {check_result.check_name}"
                )

        # All checks passed - verified!
        return PatientVerification(
            patient_id="",
            assigned_class=self.class_label,
            result=VerificationResult.VERIFIED,
            checks=checks,
            failure_point=None
        )


# ============================================================================
# Tree Definitions (from CLASS_VERIFICATION_TREES_MANUAL.md)
# ============================================================================

def create_nav1_tree() -> VerificationTree:
    """NAV_1: Triple Negative, Left-Sided"""
    return VerificationTree(
        class_label="NAV_1",
        description="Left-sided Triple Negative (ER-/PR-/HER2-) breast cancer",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.HER 2 NEU Receptors - Status",
                expected_value="Negative",
                check_name="HER2 Status"
            ),
            FeatureCheck(
                step=2,
                feature_path="medical_data.Oncology History.Estrogen Receptors ER - Status",
                expected_value="Negative",
                check_name="ER Status"
            ),
            FeatureCheck(
                step=3,
                feature_path="medical_data.Oncology History.Breast Cancer Laterality",
                expected_value="Left",
                check_name="Breast Cancer Laterality"
            )
        ]
    )


def create_nav3_tree() -> VerificationTree:
    """NAV_3: Triple Negative, Right-Sided, Early Stage"""
    return VerificationTree(
        class_label="NAV_3",
        description="Right-sided Triple Negative Early breast cancer",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.Current Diagnosis",
                expected_value="Early Breast Cancer",
                check_name="Current Diagnosis"
            ),
            FeatureCheck(
                step=2,
                feature_path="medical_data.Oncology History.Estrogen Receptors ER - Status",
                expected_value="Negative",
                check_name="ER Status"
            ),
            FeatureCheck(
                step=3,
                feature_path="medical_data.Oncology History.HER 2 NEU Receptors - Status",
                expected_value="Negative",
                check_name="HER2 Status"
            ),
            FeatureCheck(
                step=4,
                feature_path="medical_data.Oncology History.Breast Cancer Laterality",
                expected_value="Right",
                check_name="Breast Cancer Laterality"
            ),
            FeatureCheck(
                step=5,
                feature_path="medical_data.Oncology History.Lymphovascular Invasion",
                expected_value="Negative",
                check_name="Lymphovascular Invasion"
            )
        ]
    )


def create_nav5_tree() -> VerificationTree:
    """NAV_5: Default/Catch-All Class"""
    return VerificationTree(
        class_label="NAV_5",
        description="Default/Catch-all category",
        nodes=[
            DefaultCheck(
                step=1,
                message="NAV_5 is a catch-all class with no specific discriminating features"
            )
        ]
    )


def create_nav7_tree() -> VerificationTree:
    """NAV_7: Locally Advanced, High Grade"""
    return VerificationTree(
        class_label="NAV_7",
        description="Locally Advanced Stage IIB, Grade III",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.Current Diagnosis",
                expected_value="Locally Advanced Breast Cancer",
                check_name="Current Diagnosis"
            ),
            FeatureCheck(
                step=2,
                feature_path="medical_data.Oncology History.Clinical Anatomic TNM Stage",
                expected_value="Stage IIB",
                check_name="TNM Stage",
                partial_match=True  # "Stage IIB - T2 N1 M0"
            ),
            FeatureCheck(
                step=3,
                feature_path="medical_data.Oncology History.Cancer Grade",
                expected_value="III",
                check_name="Cancer Grade"
            ),
            FeatureCheck(
                step=4,
                feature_path="medical_data.Oncology History.Estrogen Receptors ER - Status",
                expected_value="Low Positive",
                check_name="ER Status"
            ),
            FeatureCheck(
                step=5,
                feature_path="medical_data.Oncology History.Progesterone Receptors PR - Status",
                expected_value="Low Positive",
                check_name="PR Status"
            ),
            FeatureCheck(
                step=6,
                feature_path="medical_data.Oncology History.HER 2 NEU Receptors - Status",
                expected_value="Negative",
                check_name="HER2 Status"
            )
        ]
    )


def create_nav9_tree() -> VerificationTree:
    """NAV_9: Hormone Receptor Positive (ER+/PR+/HER2-)"""
    return VerificationTree(
        class_label="NAV_9",
        description="Luminal subtype (ER+ and/or PR+, HER2-)",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.Estrogen Receptors ER - Status",
                expected_value="Positive",
                check_name="ER Status"
            ),
            FeatureCheck(
                step=2,
                feature_path="medical_data.Oncology History.Progesterone Receptors PR - Status",
                expected_value="Positive",
                check_name="PR Status"
            ),
            FeatureCheck(
                step=3,
                feature_path="medical_data.Oncology History.HER 2 NEU Receptors - Status",
                expected_value="Negative",
                check_name="HER2 Status"
            )
        ]
    )


def create_nav11_tree() -> VerificationTree:
    """NAV_11: Metastatic Breast Cancer"""
    return VerificationTree(
        class_label="NAV_11",
        description="Metastatic breast cancer",
        nodes=[
            FeatureCheck(
                step=1,
                feature_path="medical_data.Oncology History.Current Diagnosis",
                expected_value="Metastatic Breast Cancer",
                check_name="Current Diagnosis"
            )
        ]
    )


# ============================================================================
# Tree Registry
# ============================================================================

VERIFICATION_TREES = {
    "NAV_1": create_nav1_tree(),
    "NAV_3": create_nav3_tree(),
    "NAV_5": create_nav5_tree(),
    "NAV_7": create_nav7_tree(),
    "NAV_9": create_nav9_tree(),
    "NAV_11": create_nav11_tree(),
}


# ============================================================================
# Main Verification Engine
# ============================================================================

def load_patient_data() -> List[Dict]:
    """Load patient records from JSON"""
    data_path = Path("src/data/processed_patients/classified_patient_records.json")

    if not data_path.exists():
        raise FileNotFoundError(f"Patient data not found at {data_path}")

    with open(data_path, 'r') as f:
        return json.load(f)


def verify_patient(patient_record: Dict) -> PatientVerification:
    """
    Verify a single patient against their assigned class tree

    Args:
        patient_record: Patient record with 'patient_id', 'class', 'patient_data'

    Returns:
        PatientVerification with results
    """
    patient_id = patient_record.get('patient_id', 'unknown')
    class_list = patient_record.get('class', [])

    # Get assigned class
    if isinstance(class_list, list):
        assigned_class = class_list[0] if len(class_list) > 0 else "UNCLASSIFIED"
    else:
        assigned_class = str(class_list)

    # Check if we have a tree for this class
    if assigned_class not in VERIFICATION_TREES:
        return PatientVerification(
            patient_id=patient_id,
            assigned_class=assigned_class,
            result=VerificationResult.SKIP,
            checks=[],
            failure_point=f"No verification tree defined for {assigned_class}"
        )

    # Extract features
    patient_data = patient_record.get('patient_data', {})
    features = extract_features(patient_data)

    # Get tree and verify
    tree = VERIFICATION_TREES[assigned_class]
    verification = tree.verify(features)
    verification.patient_id = patient_id

    return verification


def verify_all_patients() -> Dict[str, Any]:
    """
    Verify all patients in the dataset

    Returns:
        Dictionary with verification results and statistics
    """
    print("Loading patient data...")
    patients = load_patient_data()
    print(f"Loaded {len(patients)} patients\n")

    print("="*80)
    print("AUTOMATED PATIENT CLASSIFICATION VERIFICATION")
    print("="*80)
    print()

    # Track results
    verifications = []
    stats = {
        'total': 0,
        'verified': 0,
        'failed': 0,
        'skipped': 0,
        'by_class': {}
    }

    # Verify each patient
    for i, patient_record in enumerate(patients, 1):
        verification = verify_patient(patient_record)
        verifications.append(verification)

        # Update stats
        stats['total'] += 1

        if verification.result == VerificationResult.VERIFIED:
            stats['verified'] += 1
        elif verification.result == VerificationResult.FAILED:
            stats['failed'] += 1
        else:
            stats['skipped'] += 1

        # Track by class
        class_label = verification.assigned_class
        if class_label not in stats['by_class']:
            stats['by_class'][class_label] = {
                'verified': 0, 'failed': 0, 'skipped': 0, 'total': 0
            }

        stats['by_class'][class_label]['total'] += 1
        if verification.result == VerificationResult.VERIFIED:
            stats['by_class'][class_label]['verified'] += 1
        elif verification.result == VerificationResult.FAILED:
            stats['by_class'][class_label]['failed'] += 1
        else:
            stats['by_class'][class_label]['skipped'] += 1

        # Print progress
        if i % 10 == 0:
            print(f"Progress: {i}/{len(patients)} patients verified...")

    return {
        'verifications': verifications,
        'stats': stats
    }


def print_results(results: Dict[str, Any]):
    """Print verification results in a readable format"""
    verifications = results['verifications']
    stats = results['stats']

    print("\n" + "="*80)
    print("VERIFICATION RESULTS")
    print("="*80)

    # Overall statistics
    print(f"\nOverall Statistics:")
    print(f"  Total Patients: {stats['total']}")
    print(f"  ✓ Verified: {stats['verified']} ({stats['verified']/stats['total']*100:.1f}%)")
    print(f"  ✗ Failed: {stats['failed']} ({stats['failed']/stats['total']*100:.1f}%)")
    print(f"  ⊘ Skipped: {stats['skipped']} ({stats['skipped']/stats['total']*100:.1f}%)")

    # By class statistics
    print(f"\n\nResults by Class:")
    print(f"{'Class':<15} {'Total':<10} {'Verified':<12} {'Failed':<12} {'Skipped':<12} {'Accuracy':<10}")
    print("-"*80)

    for class_label in sorted(stats['by_class'].keys()):
        class_stats = stats['by_class'][class_label]
        total = class_stats['total']
        verified = class_stats['verified']
        failed = class_stats['failed']
        skipped = class_stats['skipped']

        if total - skipped > 0:
            accuracy = (verified / (total - skipped)) * 100
        else:
            accuracy = 0

        print(f"{class_label:<15} {total:<10} {verified:<12} {failed:<12} {skipped:<12} {accuracy:.1f}%")

    # Failed verifications details
    failed_verifications = [v for v in verifications if v.result == VerificationResult.FAILED]

    if failed_verifications:
        print(f"\n\nFailed Verifications Details:")
        print("="*80)

        for verification in failed_verifications[:20]:  # Show first 20
            print(f"\nPatient: {verification.patient_id}")
            print(f"Assigned Class: {verification.assigned_class}")
            print(f"Failure Point: {verification.failure_point}")
            print(f"Checks:")

            for check in verification.checks:
                status = "✓" if check.passed else "✗"
                print(f"  {status} Step {check.step}: {check.check_name}")
                print(f"     Expected: {check.expected}")
                print(f"     Actual: {check.actual}")

        if len(failed_verifications) > 20:
            print(f"\n... and {len(failed_verifications) - 20} more failed verifications")

    # Success examples
    verified_patients = [v for v in verifications if v.result == VerificationResult.VERIFIED]

    if verified_patients:
        print(f"\n\nExample Verified Patients:")
        print("="*80)

        for verification in verified_patients[:5]:  # Show first 5
            print(f"\n✓ Patient: {verification.patient_id} → {verification.assigned_class}")
            print(f"  All {len(verification.checks)} checks passed:")
            for check in verification.checks:
                print(f"    ✓ {check.check_name}: {check.expected}")


def save_results_to_file(results: Dict[str, Any], output_path: str = "verification_results.json"):
    """Save detailed results to JSON file"""
    # Convert to serializable format
    output = {
        'stats': results['stats'],
        'verifications': []
    }

    for v in results['verifications']:
        output['verifications'].append({
            'patient_id': v.patient_id,
            'assigned_class': v.assigned_class,
            'result': v.result.value,
            'failure_point': v.failure_point,
            'checks': [
                {
                    'step': c.step,
                    'check_name': c.check_name,
                    'expected': c.expected,
                    'actual': c.actual,
                    'passed': c.passed,
                    'message': c.message
                }
                for c in v.checks
            ]
        })

    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)

    print(f"\nDetailed results saved to: {output_path}")


# ============================================================================
# Main Entry Point
# ============================================================================

def main():
    """Main execution"""
    try:
        # Run verification
        results = verify_all_patients()

        # Print results
        print_results(results)

        # Save to file
        save_results_to_file(results)

        print("\n" + "="*80)
        print("VERIFICATION COMPLETE")
        print("="*80)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
