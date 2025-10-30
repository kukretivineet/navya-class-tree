#!/usr/bin/env python3
"""
Comprehensive NAV-23 Classification Tree Verification Script (Atomic Facts Version)

This script:
1. Fetches all atomic facts for NAV-23 patients from MongoDB
2. Reconstructs patient data from atomic facts
3. Verifies entry criteria (Female, Postmenopausal, IDC, ER+/PR+/HER2-)
4. Checks all required facts from the hierarchical tree
5. Validates decision points and pathways
6. Reports missing data and discrepancies
"""

import json
from pymongo import MongoClient
from typing import Dict, List, Any, Set
from collections import defaultdict

# MongoDB connection
MONGO_URI = "mongodb://localhost:27017"
MONGO_DB = "navya_kb"
MONGO_COLLECTION = "patient_atomic_facts"

# NAV-23 Patient IDs from caseid_classes.json
NAV_23_CASE_IDS = ["57758", "59325", "60972", "61092", "62305", "67171", "73968"]


class NAV23AtomicVerifier:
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

    def get_patient_facts(self, case_id: str) -> Dict[str, List[Dict]]:
        """Fetch all atomic facts for a patient and organize by category"""
        facts = list(self.collection.find({"case_id": case_id}))

        organized = defaultdict(list)
        for fact in facts:
            category = fact.get('category', 'unknown')
            organized[category].append({
                'field_name': fact.get('field_name'),
                'value': fact.get('value')
            })

        return dict(organized)

    def get_field_value(self, facts: Dict, field_name: str, category: str = None) -> Any:
        """Get the value of a specific field from atomic facts"""
        # If category is provided, search in that category first
        if category and category in facts:
            for fact in facts[category]:
                if fact['field_name'] == field_name or \
                   fact['field_name'].replace('_', ' ') == field_name.replace('_', ' '):
                    return fact['value']

        # Search across all categories
        for cat_facts in facts.values():
            for fact in cat_facts:
                if fact['field_name'] == field_name or \
                   fact['field_name'].replace('_', ' ') == field_name.replace('_', ' '):
                    return fact['value']

        return None

    def check_entry_criteria(self, case_id: str, facts: Dict) -> Dict[str, Any]:
        """Verify NAV-23 entry criteria for a patient"""
        results = {
            "passes": True,
            "checks": {}
        }

        # Check gender
        gender = self.get_field_value(facts, "gender", "demographics")
        results["checks"]["gender"] = {
            "expected": "female",
            "actual": gender,
            "passes": gender and str(gender).lower() == "female"
        }

        # Check menopausal status
        menopausal = self.get_field_value(facts, "menopausal_status", "reproductive_history")
        results["checks"]["menopausal_status"] = {
            "expected": "postmenopausal",
            "actual": menopausal,
            "passes": menopausal and "postmenopausal" in str(menopausal).lower()
        }

        # Check histology
        histology = self.get_field_value(facts, "histology", "diagnosis")
        results["checks"]["histology"] = {
            "expected": "invasive ductal carcinoma",
            "actual": histology,
            "passes": histology and "invasive" in str(histology).lower() and "ductal" in str(histology).lower()
        }

        # Check ER status (stored as dict with 'status' key)
        er = self.get_field_value(facts, "er", "biomarkers")
        er_status = None
        if isinstance(er, dict):
            er_status = er.get('status')
        elif er:
            er_status = er
        results["checks"]["er_status"] = {
            "expected": "positive",
            "actual": er_status,
            "passes": er_status and str(er_status).lower() == "positive"
        }

        # Check PR status (stored as dict with 'status' key)
        pr = self.get_field_value(facts, "pr", "biomarkers")
        pr_status = None
        if isinstance(pr, dict):
            pr_status = pr.get('status')
        elif pr:
            pr_status = pr
        results["checks"]["pr_status"] = {
            "expected": "positive",
            "actual": pr_status,
            "passes": pr_status and str(pr_status).lower() == "positive"
        }

        # Check HER2 status (stored as dict with 'status' key)
        her2 = self.get_field_value(facts, "her2", "biomarkers")
        her2_status = None
        if isinstance(her2, dict):
            her2_status = her2.get('status')
        elif her2:
            her2_status = her2
        results["checks"]["her2_status"] = {
            "expected": "negative",
            "actual": her2_status,
            "passes": her2_status and str(her2_status).lower() == "negative"
        }

        # Overall pass status
        results["passes"] = all(check["passes"] for check in results["checks"].values())

        return results

    def check_required_fields(self, facts: Dict) -> Dict[str, Any]:
        """Check which required fields from the tree are present in patient data"""
        # Get all field names from facts
        patient_fields = set()
        for cat_facts in facts.values():
            for fact in cat_facts:
                patient_fields.add(fact['field_name'])
                patient_fields.add(fact['field_name'].replace('_', ' '))

        present_fields = set()
        missing_fields = set()

        # Check each required field
        for field in self.all_fields:
            # Normalize field name
            field_normalized = field.replace('_', ' ').lower()
            field_with_underscore = field.replace(' ', '_').lower()

            found = False
            for patient_field in patient_fields:
                patient_field_normalized = patient_field.replace('_', ' ').lower()
                if field_normalized == patient_field_normalized or \
                   field_with_underscore == patient_field.replace(' ', '_').lower():
                    present_fields.add(field)
                    found = True
                    break

            if not found:
                missing_fields.add(field)

        return {
            "present": sorted(list(present_fields)),
            "missing": sorted(list(missing_fields)),
            "present_count": len(present_fields),
            "missing_count": len(missing_fields),
            "total_required": len(self.all_fields),
            "completeness_percentage": (len(present_fields) / len(self.all_fields)) * 100 if len(self.all_fields) > 0 else 0
        }

    def check_decision_points(self, facts: Dict) -> Dict[str, Any]:
        """Verify all critical decision points are present"""
        decision_point_status = {}

        field_mappings = {
            "laterality": ("diagnosis", "laterality"),
            "grade": ("diagnosis", "grade"),
            "stage": ("diagnosis", "stage"),
            "er": ("biomarkers", "er"),
            "pr": ("biomarkers", "pr"),
            "her2": ("biomarkers", "her2"),
            "dcis_present": ("tumor_characteristics", "dcis_present"),
            "lcis_present": ("tumor_characteristics", "lcis_present"),
            "lvi": ("pathology_details", "lvi"),
            "margins": ("pathology_details", "margins"),
            "oncotype_dx_risk": ("genetic_testing", "oncotype_dx_risk"),
            "brca1": ("genetic_testing", "brca1"),
            "brca2": ("genetic_testing", "brca2")
        }

        for field, (category, field_name) in field_mappings.items():
            value = self.get_field_value(facts, field_name, category)

            # For biomarkers, extract the status from dict
            if field in ["er", "pr", "her2"] and isinstance(value, dict):
                status = value.get('status')
                decision_point_status[field] = {
                    "present": status is not None,
                    "value": status,
                    "full_value": value
                }
            else:
                decision_point_status[field] = {
                    "present": value is not None,
                    "value": value
                }

        return decision_point_status

    def verify_patient_pathway(self, facts: Dict) -> Dict[str, Any]:
        """Verify the patient follows a valid pathway through the tree"""
        # Get key decision points
        laterality = self.get_field_value(facts, "laterality", "diagnosis")
        grade = self.get_field_value(facts, "grade", "diagnosis")
        stage = self.get_field_value(facts, "stage", "diagnosis")
        dcis_present = self.get_field_value(facts, "dcis_present", "tumor_characteristics")
        oncotype_risk = self.get_field_value(facts, "oncotype_dx_risk", "genetic_testing")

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

    def get_all_facts_list(self, facts: Dict) -> List[str]:
        """Get a comprehensive list of all facts present for the patient"""
        all_facts = []
        for category, cat_facts in sorted(facts.items()):
            for fact in cat_facts:
                all_facts.append(f"{category}.{fact['field_name']}: {fact['value']}")
        return all_facts

    def verify_single_patient(self, case_id: str) -> Dict:
        """Verify a single patient"""
        print(f"\n{'='*80}")
        print(f"Verifying Patient: {case_id}")
        print(f"{'='*80}")

        # Get all facts for this patient
        facts = self.get_patient_facts(case_id)
        total_facts = sum(len(cat_facts) for cat_facts in facts.values())

        print(f"\nTotal atomic facts: {total_facts}")
        print(f"Categories: {', '.join(sorted(facts.keys()))}")

        # Entry criteria check
        entry_check = self.check_entry_criteria(case_id, facts)
        print(f"\n✓ Entry Criteria Check:")
        print(f"  Overall: {'✓ PASS' if entry_check['passes'] else '✗ FAIL'}")
        for criterion, details in entry_check['checks'].items():
            status = '✓' if details['passes'] else '✗'
            print(f"  {status} {criterion}: {details['actual']} (expected: {details['expected']})")

        # Required fields check
        fields_check = self.check_required_fields(facts)
        print(f"\n✓ Field Completeness:")
        print(f"  Present: {fields_check['present_count']}/{fields_check['total_required']} ({fields_check['completeness_percentage']:.1f}%)")
        print(f"  Missing: {fields_check['missing_count']} fields")

        if fields_check['missing_count'] > 0 and fields_check['missing_count'] <= 20:
            print(f"  Missing fields: {', '.join(fields_check['missing'])}")
        elif fields_check['missing_count'] > 20:
            print(f"  Missing fields (first 20): {', '.join(fields_check['missing'][:20])}")
            print(f"    ... and {fields_check['missing_count'] - 20} more")

        # Decision points check
        decision_check = self.check_decision_points(facts)
        print(f"\n✓ Decision Points:")
        present_decisions = sum(1 for d in decision_check.values() if d['present'])
        print(f"  Present: {present_decisions}/{len(self.decision_fields)}")
        for field, status in sorted(decision_check.items()):
            marker = '✓' if status['present'] else '✗'
            value_str = str(status['value']) if status['value'] is not None else 'MISSING'
            print(f"  {marker} {field}: {value_str}")

        # Pathway verification
        pathway_check = self.verify_patient_pathway(facts)
        print(f"\n✓ Pathway Verification:")
        print(f"  Complete: {'✓ YES' if pathway_check['is_complete'] else '✗ NO'}")
        for key, value in pathway_check['pathway'].items():
            print(f"  - {key}: {value}")
        if not pathway_check['is_complete']:
            print(f"  Missing decisions: {', '.join(pathway_check['missing_decisions'])}")

        return {
            "case_id": case_id,
            "total_facts": total_facts,
            "categories": sorted(facts.keys()),
            "entry_criteria": entry_check,
            "field_completeness": fields_check,
            "decision_points": decision_check,
            "pathway": pathway_check,
            "all_facts": self.get_all_facts_list(facts)
        }

    def generate_comprehensive_report(self) -> Dict:
        """Generate comprehensive verification report for all NAV-23 patients"""
        report = {
            "total_patients": len(NAV_23_CASE_IDS),
            "tree_completeness": {
                "total_fields": len(self.all_fields),
                "decision_fields": len(self.decision_fields),
                "all_required_fields": sorted(list(self.all_fields))
            },
            "patients": []
        }

        for case_id in NAV_23_CASE_IDS:
            patient_report = self.verify_single_patient(case_id)
            report["patients"].append(patient_report)

        return report

    def print_summary(self, report: Dict):
        """Print overall summary of verification"""
        print(f"\n\n{'='*80}")
        print(f"OVERALL VERIFICATION SUMMARY")
        print(f"{'='*80}")

        total = report["total_patients"]

        # Entry criteria summary
        entry_passes = sum(1 for p in report["patients"] if p["entry_criteria"]["passes"])
        entry_fails = total - entry_passes
        print(f"\n✓ Entry Criteria: {entry_passes}/{total} patients PASS")
        if entry_fails > 0:
            print(f"  ✗ {entry_fails} patients FAIL entry criteria")
            failing_patients = [p["case_id"] for p in report["patients"] if not p["entry_criteria"]["passes"]]
            print(f"  Failing patients: {', '.join(failing_patients)}")

        # Field completeness summary
        avg_completeness = sum(p["field_completeness"]["completeness_percentage"] for p in report["patients"]) / total
        print(f"\n✓ Average Field Completeness: {avg_completeness:.1f}%")

        # Per patient completeness
        print(f"\n✓ Per-Patient Completeness:")
        for p in sorted(report["patients"], key=lambda x: x["field_completeness"]["completeness_percentage"], reverse=True):
            print(f"  - Patient {p['case_id']}: {p['field_completeness']['completeness_percentage']:.1f}% ({p['field_completeness']['present_count']}/{p['field_completeness']['total_required']})")

        # Most common missing fields
        all_missing = defaultdict(int)
        for p in report["patients"]:
            for field in p["field_completeness"]["missing"]:
                all_missing[field] += 1

        if all_missing:
            print(f"\n✓ Most Common Missing Fields (across all patients):")
            sorted_missing = sorted(all_missing.items(), key=lambda x: x[1], reverse=True)
            for field, count in sorted_missing[:15]:
                print(f"  - {field}: missing in {count}/{total} patients ({(count/total)*100:.0f}%)")

        # Decision points summary
        decision_completeness = {}
        for field in self.decision_fields:
            present_count = sum(1 for p in report["patients"]
                              if p["decision_points"].get(field, {}).get("present", False))
            decision_completeness[field] = present_count

        print(f"\n✓ Critical Decision Point Completeness:")
        for field, count in sorted(decision_completeness.items(), key=lambda x: x[1], reverse=True):
            percentage = (count/total)*100
            status = "✓" if count == total else "✗"
            print(f"  {status} {field}: {count}/{total} patients ({percentage:.0f}%)")

        # Pathway completeness
        complete_pathways = sum(1 for p in report["patients"] if p["pathway"]["is_complete"])
        print(f"\n✓ Complete Classification Pathways: {complete_pathways}/{total} patients")
        if complete_pathways < total:
            incomplete = [p["case_id"] for p in report["patients"] if not p["pathway"]["is_complete"]]
            print(f"  Incomplete pathways: {', '.join(incomplete)}")

        # Tree structure info
        print(f"\n✓ Tree Structure Summary:")
        print(f"  Total fields in tree: {report['tree_completeness']['total_fields']}")
        print(f"  Decision/critical fields: {report['tree_completeness']['decision_fields']}")

        # Overall assessment
        print(f"\n{'='*80}")
        print(f"OVERALL ASSESSMENT")
        print(f"{'='*80}")

        if entry_passes == total:
            print(f"✓ All patients meet NAV-23 entry criteria")
        else:
            print(f"✗ {entry_fails} patients do NOT meet NAV-23 entry criteria")

        if avg_completeness >= 80:
            print(f"✓ Good average completeness ({avg_completeness:.1f}%)")
        elif avg_completeness >= 60:
            print(f"⚠ Moderate completeness ({avg_completeness:.1f}%)")
        else:
            print(f"✗ Low completeness ({avg_completeness:.1f}%)")

        if complete_pathways == total:
            print(f"✓ All patients have complete classification pathways")
        else:
            print(f"✗ {total - complete_pathways} patients have incomplete pathways")


def main():
    print("="*80)
    print("NAV-23 COMPREHENSIVE TREE VERIFICATION (ATOMIC FACTS)")
    print("="*80)

    verifier = NAV23AtomicVerifier()

    # Generate comprehensive report
    report = verifier.generate_comprehensive_report()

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
