#!/usr/bin/env python3
"""
Comprehensive NAV-23 Classification Tree Verification Script

This script:
1. Fetches all NAV-23 patients from MongoDB
2. Verifies entry criteria (Female, Postmenopausal, IDC, ER+/PR+/HER2-)
3. Checks all required facts from the hierarchical tree
4. Validates decision points and pathways
5. Reports missing data and discrepancies
"""

import os
import json
from pymongo import MongoClient
from typing import Dict, List, Any, Set
from collections import defaultdict

# MongoDB connection (default values)
MONGO_URI = "mongodb://localhost:27017"
MONGO_DB = "navya_kb"
MONGO_COLLECTION = "patient_atomic_facts"

# NAV-23 Entry Criteria
ENTRY_CRITERIA = {
    "gender": "female",
    "menopausal_status": "postmenopausal",
    "histology": "invasive ductal carcinoma",
    "er_status": "positive",
    "pr_status": "positive",
    "her2_status": "negative"
}

# NAV-23 Patient IDs from caseid_classes.json
NAV_23_CASE_IDS = [57758, 59325, 60972, 61092, 62305, 67171, 73968]


class NAV23Verifier:
    def __init__(self):
        self.client = MongoClient(MONGO_URI)
        self.db = self.client[MONGO_DB]
        self.collection = self.db[MONGO_COLLECTION]

        # Load the hierarchical tree
        tree_path = "/home/vineet/Desktop/southguild/Navya/class_problem/class_content/nav_23/nav_23_proper_hierarchical_tree.json"
        with open(tree_path, 'r') as f:
            self.tree_structure = json.load(f)

        # Extract all required fields from tree
        self.all_fields = self._extract_all_fields(self.tree_structure)
        self.decision_fields = self.tree_structure['metadata']['decision_fields']

        print(f"Loaded tree with {len(self.all_fields)} total fields")
        print(f"Decision points: {len(self.decision_fields)}")

    def _extract_all_fields(self, node: Dict, fields: Set[str] = None) -> Set[str]:
        """Recursively extract all field names from the tree structure"""
        if fields is None:
            fields = set()

        if node.get('type') == 'field' or node.get('type') == 'decision':
            field_name = node.get('name')
            if field_name:
                fields.add(field_name)

        if 'children' in node:
            for child in node['children']:
                self._extract_all_fields(child, fields)

        return fields

    def get_nav23_patients(self) -> List[Dict]:
        """Fetch all NAV-23 patients from MongoDB"""
        patients = []
        for case_id in NAV_23_CASE_IDS:
            patient = self.collection.find_one({"case_id": case_id})
            if patient:
                patients.append(patient)
            else:
                print(f"⚠️  WARNING: Case ID {case_id} not found in MongoDB!")

        return patients

    def check_entry_criteria(self, patient: Dict) -> Dict[str, Any]:
        """Verify NAV-23 entry criteria for a patient"""
        results = {
            "passes": True,
            "checks": {}
        }

        # Check gender
        gender = self._get_nested_value(patient, "demographics.gender")
        results["checks"]["gender"] = {
            "expected": "female",
            "actual": gender,
            "passes": gender and gender.lower() == "female"
        }

        # Check menopausal status
        menopausal = self._get_nested_value(patient, "patient_history.reproductive_history.menopausal_status")
        results["checks"]["menopausal_status"] = {
            "expected": "postmenopausal",
            "actual": menopausal,
            "passes": menopausal and "postmenopausal" in str(menopausal).lower()
        }

        # Check histology
        histology = self._get_nested_value(patient, "diagnosis.histology")
        results["checks"]["histology"] = {
            "expected": "invasive ductal carcinoma",
            "actual": histology,
            "passes": histology and "invasive ductal carcinoma" in str(histology).lower()
        }

        # Check ER status
        er_status = self._get_nested_value(patient, "biomarkers.er.status")
        results["checks"]["er_status"] = {
            "expected": "positive",
            "actual": er_status,
            "passes": er_status and str(er_status).lower() == "positive"
        }

        # Check PR status
        pr_status = self._get_nested_value(patient, "biomarkers.pr.status")
        results["checks"]["pr_status"] = {
            "expected": "positive",
            "actual": pr_status,
            "passes": pr_status and str(pr_status).lower() == "positive"
        }

        # Check HER2 status
        her2_status = self._get_nested_value(patient, "biomarkers.her2.status")
        results["checks"]["her2_status"] = {
            "expected": "negative",
            "actual": her2_status,
            "passes": her2_status and str(her2_status).lower() == "negative"
        }

        # Overall pass status
        results["passes"] = all(check["passes"] for check in results["checks"].values())

        return results

    def check_required_fields(self, patient: Dict) -> Dict[str, Any]:
        """Check which required fields from the tree are present in patient data"""
        present_fields = set()
        missing_fields = set()

        # Flatten patient data to extract all field names
        patient_fields = self._flatten_dict(patient)

        # Check each required field
        for field in self.all_fields:
            # Try multiple variations of field names
            field_variations = [
                field,
                field.replace('_', ' '),
                field.replace(' ', '_')
            ]

            found = False
            for variation in field_variations:
                if any(variation.lower() in key.lower() for key in patient_fields.keys()):
                    present_fields.add(field)
                    found = True
                    break

            if not found:
                missing_fields.add(field)

        return {
            "present": list(present_fields),
            "missing": list(missing_fields),
            "present_count": len(present_fields),
            "missing_count": len(missing_fields),
            "total_required": len(self.all_fields),
            "completeness_percentage": (len(present_fields) / len(self.all_fields)) * 100
        }

    def check_decision_points(self, patient: Dict) -> Dict[str, Any]:
        """Verify all critical decision points are present"""
        decision_point_status = {}

        field_mappings = {
            "laterality": "diagnosis.laterality",
            "grade": "diagnosis.grade",
            "stage": "diagnosis.stage",
            "er": "biomarkers.er.status",
            "pr": "biomarkers.pr.status",
            "her2": "biomarkers.her2.status",
            "dcis_present": "tumor_characteristics.dcis_present",
            "lcis_present": "tumor_characteristics.lcis_present",
            "lvi": "pathology_details.lvi",
            "margins": "pathology_details.margins",
            "oncotype_dx_risk": "genetic_testing.oncotype_dx_risk",
            "brca1": "genetic_testing.brca1",
            "brca2": "genetic_testing.brca2"
        }

        for field in self.decision_fields:
            path = field_mappings.get(field, field)
            value = self._get_nested_value(patient, path)

            decision_point_status[field] = {
                "present": value is not None,
                "value": value
            }

        return decision_point_status

    def verify_patient_pathway(self, patient: Dict) -> Dict[str, Any]:
        """Verify the patient follows a valid pathway through the tree"""
        pathway = []

        # Get key decision points
        laterality = self._get_nested_value(patient, "diagnosis.laterality")
        grade = self._get_nested_value(patient, "diagnosis.grade")
        stage = self._get_nested_value(patient, "diagnosis.stage")
        dcis_present = self._get_nested_value(patient, "tumor_characteristics.dcis_present")
        oncotype_risk = self._get_nested_value(patient, "genetic_testing.oncotype_dx_risk")

        pathway = {
            "laterality": laterality,
            "grade": grade,
            "stage": stage,
            "dcis_present": dcis_present,
            "oncotype_dx_risk": oncotype_risk
        }

        # Check if pathway is complete
        complete = all(v is not None for v in pathway.values())

        return {
            "pathway": pathway,
            "is_complete": complete,
            "missing_decisions": [k for k, v in pathway.items() if v is None]
        }

    def _get_nested_value(self, obj: Dict, path: str) -> Any:
        """Get nested dictionary value using dot notation path"""
        keys = path.split('.')
        current = obj

        for key in keys:
            if isinstance(current, dict):
                current = current.get(key)
                if current is None:
                    return None
            else:
                return None

        return current

    def _flatten_dict(self, d: Dict, parent_key: str = '', sep: str = '.') -> Dict:
        """Flatten nested dictionary"""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep=sep).items())
            else:
                items.append((new_key, v))
        return dict(items)

    def generate_comprehensive_report(self, patients: List[Dict]) -> Dict:
        """Generate comprehensive verification report for all patients"""
        report = {
            "total_patients": len(patients),
            "tree_completeness": {
                "total_fields": len(self.all_fields),
                "decision_fields": len(self.decision_fields)
            },
            "patients": []
        }

        for patient in patients:
            case_id = patient.get("case_id")
            print(f"\n{'='*80}")
            print(f"Verifying Patient: {case_id}")
            print(f"{'='*80}")

            # Entry criteria check
            entry_check = self.check_entry_criteria(patient)
            print(f"\n✓ Entry Criteria Check:")
            print(f"  Overall: {'✓ PASS' if entry_check['passes'] else '✗ FAIL'}")
            for criterion, details in entry_check['checks'].items():
                status = '✓' if details['passes'] else '✗'
                print(f"  {status} {criterion}: {details['actual']} (expected: {details['expected']})")

            # Required fields check
            fields_check = self.check_required_fields(patient)
            print(f"\n✓ Field Completeness:")
            print(f"  Present: {fields_check['present_count']}/{fields_check['total_required']} ({fields_check['completeness_percentage']:.1f}%)")
            print(f"  Missing: {fields_check['missing_count']} fields")
            if fields_check['missing_count'] > 0:
                print(f"  Missing fields: {', '.join(sorted(fields_check['missing'][:10]))}")
                if len(fields_check['missing']) > 10:
                    print(f"    ... and {len(fields_check['missing']) - 10} more")

            # Decision points check
            decision_check = self.check_decision_points(patient)
            print(f"\n✓ Decision Points:")
            present_decisions = sum(1 for d in decision_check.values() if d['present'])
            print(f"  Present: {present_decisions}/{len(self.decision_fields)}")
            for field, status in decision_check.items():
                marker = '✓' if status['present'] else '✗'
                print(f"  {marker} {field}: {status['value']}")

            # Pathway verification
            pathway_check = self.verify_patient_pathway(patient)
            print(f"\n✓ Pathway Verification:")
            print(f"  Complete: {'✓ YES' if pathway_check['is_complete'] else '✗ NO'}")
            print(f"  Pathway: {pathway_check['pathway']}")
            if not pathway_check['is_complete']:
                print(f"  Missing decisions: {pathway_check['missing_decisions']}")

            # Add to report
            report["patients"].append({
                "case_id": case_id,
                "entry_criteria": entry_check,
                "field_completeness": fields_check,
                "decision_points": decision_check,
                "pathway": pathway_check
            })

        return report

    def print_summary(self, report: Dict):
        """Print overall summary of verification"""
        print(f"\n\n{'='*80}")
        print(f"OVERALL VERIFICATION SUMMARY")
        print(f"{'='*80}")

        total = report["total_patients"]

        # Entry criteria summary
        entry_passes = sum(1 for p in report["patients"] if p["entry_criteria"]["passes"])
        print(f"\n✓ Entry Criteria: {entry_passes}/{total} patients pass")

        # Field completeness summary
        avg_completeness = sum(p["field_completeness"]["completeness_percentage"] for p in report["patients"]) / total
        print(f"\n✓ Average Field Completeness: {avg_completeness:.1f}%")

        # Most common missing fields
        all_missing = defaultdict(int)
        for p in report["patients"]:
            for field in p["field_completeness"]["missing"]:
                all_missing[field] += 1

        if all_missing:
            print(f"\n✓ Most Common Missing Fields (across all patients):")
            sorted_missing = sorted(all_missing.items(), key=lambda x: x[1], reverse=True)
            for field, count in sorted_missing[:10]:
                print(f"  - {field}: missing in {count}/{total} patients")

        # Decision points summary
        decision_completeness = {}
        for field in report["tree_completeness"]["decision_fields"]:
            present_count = sum(1 for p in report["patients"]
                              if p["decision_points"].get(field, {}).get("present", False))
            decision_completeness[field] = present_count

        print(f"\n✓ Decision Point Completeness:")
        for field, count in sorted(decision_completeness.items(), key=lambda x: x[1], reverse=True):
            print(f"  {field}: {count}/{total} patients ({(count/total)*100:.0f}%)")

        # Pathway completeness
        complete_pathways = sum(1 for p in report["patients"] if p["pathway"]["is_complete"])
        print(f"\n✓ Complete Pathways: {complete_pathways}/{total} patients")

        # Tree structure info
        print(f"\n✓ Tree Structure:")
        print(f"  Total fields in tree: {report['tree_completeness']['total_fields']}")
        print(f"  Decision fields: {report['tree_completeness']['decision_fields']}")


def main():
    print("="*80)
    print("NAV-23 COMPREHENSIVE TREE VERIFICATION")
    print("="*80)

    verifier = NAV23Verifier()

    # Fetch patients
    print("\nFetching NAV-23 patients from MongoDB...")
    patients = verifier.get_nav23_patients()
    print(f"Found {len(patients)} patients")

    # Generate comprehensive report
    report = verifier.generate_comprehensive_report(patients)

    # Print summary
    verifier.print_summary(report)

    # Save report to file
    output_path = "/home/vineet/Desktop/southguild/Navya/class_problem/nav23_verification_report.json"
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2, default=str)

    print(f"\n\n✓ Full report saved to: {output_path}")
    print("="*80)


if __name__ == "__main__":
    main()
