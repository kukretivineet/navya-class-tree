"""
Single Class Verification Script

Usage:
    python verify_single_class.py NAV_9
    python verify_single_class.py NAV_1
    etc.

This script verifies ONLY patients assigned to the specified class.
"""

import sys
import json
from pathlib import Path
from automated_class_verification import (
    load_patient_data,
    verify_patient,
    VERIFICATION_TREES,
    VerificationResult
)


def verify_single_class(class_label: str):
    """
    Verify only patients assigned to a specific class

    Args:
        class_label: Class to verify (e.g., "NAV_9")
    """
    # Check if tree exists for this class
    if class_label not in VERIFICATION_TREES:
        print(f"✗ Error: No verification tree defined for {class_label}")
        print(f"\nAvailable trees:")
        for tree_class in sorted(VERIFICATION_TREES.keys()):
            print(f"  - {tree_class}")
        return

    print(f"Loading patient data...")
    patients = load_patient_data()

    # Filter to only patients assigned to this class
    target_patients = []
    for patient_record in patients:
        class_list = patient_record.get('class', [])
        assigned_class = class_list[0] if isinstance(class_list, list) and len(class_list) > 0 else str(class_list)

        if assigned_class == class_label:
            target_patients.append(patient_record)

    if len(target_patients) == 0:
        print(f"✗ No patients found with class {class_label}")
        return

    print(f"Found {len(target_patients)} patients assigned to {class_label}\n")

    print("="*80)
    print(f"VERIFYING CLASS: {class_label}")
    print("="*80)
    print()

    # Verify each patient
    results = {
        'verified': [],
        'failed': []
    }

    for i, patient_record in enumerate(target_patients, 1):
        verification = verify_patient(patient_record)

        patient_id = verification.patient_id
        result = verification.result

        if result == VerificationResult.VERIFIED:
            results['verified'].append(verification)
            print(f"{i}. ✓ Patient {patient_id} - VERIFIED")
        elif result == VerificationResult.FAILED:
            results['failed'].append(verification)
            print(f"{i}. ✗ Patient {patient_id} - FAILED at {verification.failure_point}")
        else:
            print(f"{i}. ⊘ Patient {patient_id} - SKIPPED")

    # Print summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    total = len(target_patients)
    verified_count = len(results['verified'])
    failed_count = len(results['failed'])

    if total > 0:
        accuracy = (verified_count / total) * 100
    else:
        accuracy = 0

    print(f"\nTotal {class_label} Patients: {total}")
    print(f"✓ Verified: {verified_count} ({verified_count/total*100:.1f}%)")
    print(f"✗ Failed: {failed_count} ({failed_count/total*100:.1f}%)")
    print(f"Accuracy: {accuracy:.1f}%")

    # Print detailed failures
    if results['failed']:
        print(f"\n\n{'='*80}")
        print("FAILED VERIFICATIONS - DETAILED ANALYSIS")
        print("="*80)

        for verification in results['failed']:
            print(f"\n{'─'*80}")
            print(f"Patient ID: {verification.patient_id}")
            print(f"Assigned Class: {verification.assigned_class}")
            print(f"Failure Point: {verification.failure_point}")
            print(f"\nCheck Results:")

            for check in verification.checks:
                status = "✓" if check.passed else "✗"
                print(f"  {status} Step {check.step}: {check.check_name}")
                print(f"     Expected: {check.expected}")
                print(f"     Actual: {check.actual}")
                if not check.passed:
                    print(f"     ⚠️  Mismatch detected!")

    # Print verified examples
    if results['verified']:
        print(f"\n\n{'='*80}")
        print("VERIFIED PATIENTS - EXAMPLES")
        print("="*80)

        for verification in results['verified'][:3]:  # Show first 3
            print(f"\n✓ Patient {verification.patient_id}")
            print(f"  All {len(verification.checks)} checks passed:")
            for check in verification.checks:
                print(f"    ✓ {check.check_name}: {check.expected}")

    # Save results to file
    output_file = f"verification_{class_label.lower()}.json"
    output_data = {
        'class': class_label,
        'total_patients': total,
        'verified': verified_count,
        'failed': failed_count,
        'accuracy': accuracy,
        'verifications': []
    }

    for v in results['verified'] + results['failed']:
        output_data['verifications'].append({
            'patient_id': v.patient_id,
            'result': v.result.value,
            'failure_point': v.failure_point,
            'checks': [
                {
                    'step': c.step,
                    'check_name': c.check_name,
                    'expected': c.expected,
                    'actual': c.actual,
                    'passed': c.passed
                }
                for c in v.checks
            ]
        })

    with open(output_file, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"\n\nResults saved to: {output_file}")
    print("\n" + "="*80)
    print("VERIFICATION COMPLETE")
    print("="*80)


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python verify_single_class.py <CLASS_LABEL>")
        print("\nExample:")
        print("\nAvailable classes with trees:")
        for tree_class in sorted(VERIFICATION_TREES.keys()):
            print(f"  - {tree_class}")
        sys.exit(1)

    class_label = sys.argv[1]
    verify_single_class(class_label)


if __name__ == "__main__":
    main()
