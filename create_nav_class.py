#!/usr/bin/env python3
"""
Automated NAV Classification Tree Creator

This script automates the creation of classification tree content for any NAV class
following the PROMPT_CREATE_CLASSIFICATION_TREE.md workflow.

Usage:
    python create_nav_class.py NAV_1
    python create_nav_class.py NAV_9 --steps extract,analyze
    python create_nav_class.py NAV_15 --force
"""

import argparse
import os
import sys
import json
import subprocess
import shutil
from pathlib import Path
from typing import List, Dict, Set

# MongoDB configuration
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

# Project paths
PROJECT_ROOT = Path(__file__).parent
CLASS_CONTENT_DIR = PROJECT_ROOT / "class_content"
CASEID_CLASSES_FILE = PROJECT_ROOT / "src" / "data" / "caseid_classes.json"


class NAVClassCreator:
    """Main class for creating NAV classification content"""

    def __init__(self, nav_class: str, force: bool = False):
        """
        Initialize creator for a specific NAV class

        Args:
            nav_class: NAV class name (e.g., 'NAV_1', 'NAV_9')
            force: If True, overwrite existing content
        """
        self.nav_class = nav_class.upper()
        self.nav_num = nav_class.lower().replace('nav_', '')
        self.force = force

        # Set up paths
        self.class_dir = CLASS_CONTENT_DIR / f"nav_{self.nav_num}"
        self.scripts_dir = self.class_dir / "scripts"
        self.data_file = self.class_dir / f"nav_{self.nav_num}.json"
        self.pattern_file = self.class_dir / f"nav_{self.nav_num}_pattern_analysis.json"
        self.pattern_summary_file = self.class_dir / f"nav_{self.nav_num}_pattern_summary.md"
        self.tree_file = self.class_dir / f"nav_{self.nav_num}_branching_tree.md"
        self.coverage_report_file = self.class_dir / f"nav_{self.nav_num}_tree_coverage_report.txt"
        self.readme_file = self.class_dir / "README.md"

    def check_prerequisites(self) -> bool:
        """Check if all prerequisites are met"""
        print("🔍 Checking prerequisites...")

        # Check if caseid_classes.json exists
        if not CASEID_CLASSES_FILE.exists():
            print(f"❌ Error: {CASEID_CLASSES_FILE} not found")
            return False

        # Check if MongoDB is accessible
        try:
            import pymongo
            client = pymongo.MongoClient(MONGODB_URI, serverSelectionTimeoutMS=2000)
            client.server_info()
            print("✅ MongoDB connection successful")
        except Exception as e:
            print(f"❌ Error: Cannot connect to MongoDB: {e}")
            return False

        # Check if class folder exists (if not forcing)
        if self.class_dir.exists() and not self.force:
            print(f"⚠️  Warning: {self.class_dir} already exists. Use --force to overwrite.")
            response = input("Continue anyway? (y/N): ")
            if response.lower() != 'y':
                return False

        return True

    def step0_create_folder_structure(self):
        """Step 0: Create class folder structure"""
        print("\n" + "=" * 80)
        print("STEP 0: Creating Folder Structure")
        print("=" * 80)

        # Create directories
        self.class_dir.mkdir(parents=True, exist_ok=True)
        self.scripts_dir.mkdir(exist_ok=True)

        print(f"✅ Created: {self.class_dir}")
        print(f"✅ Created: {self.scripts_dir}")

    def step1_identify_target_class(self) -> List[str]:
        """Step 1: Identify case IDs for target class"""
        print("\n" + "=" * 80)
        print(f"STEP 1: Identifying {self.nav_class} Case IDs")
        print("=" * 80)

        with open(CASEID_CLASSES_FILE, 'r') as f:
            data = json.load(f)

        case_ids = []
        for entry in data:
            classes = entry.get('class', [])
            if self.nav_class in classes:
                case_ids.append(str(entry['case_id']))

        # Remove duplicates
        case_ids = list(set(case_ids))

        print(f"\n✅ Found {len(case_ids)} patients for {self.nav_class}:")
        for case_id in sorted(case_ids):
            print(f"  - {case_id}")

        return case_ids

    def step2_create_extraction_script(self):
        """Step 2: Create patient data extraction script"""
        print("\n" + "=" * 80)
        print("STEP 2: Creating Extraction Script")
        print("=" * 80)

        script_path = self.scripts_dir / f"extract_nav_{self.nav_num}_patients.py"

        script_content = f'''#!/usr/bin/env python3
"""
Extract {self.nav_class} Patient Data from MongoDB
"""

import pymongo
import json
from collections import defaultdict

# MongoDB configuration
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions - NOT atomic facts)
EXCLUDE_FIELDS = {{
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}}

def get_nav{self.nav_num}_case_ids():
    """Extract {self.nav_class} case IDs from caseid_classes.json"""
    with open('../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if '{self.nav_class}' in classes:
            nav_cases.append(str(entry['case_id']))

    # Remove duplicates
    nav_cases = list(set(nav_cases))
    return nav_cases

def fetch_nav{self.nav_num}_facts(case_ids):
    """Fetch all atomic facts for {self.nav_class} patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    # Fetch facts, excluding notes/descriptions
    facts = list(collection.find({{
        'case_id': {{'$in': case_ids}},
        'field_name': {{'$nin': list(EXCLUDE_FIELDS)}}
    }}))

    return facts

def organize_patient_data(facts):
    """Organize facts by patient case_id"""
    patient_data = defaultdict(list)

    for fact in facts:
        case_id = fact.get('case_id')
        patient_data[case_id].append({{
            'field_name': fact.get('field_name'),
            'category': fact.get('category'),
            'value': fact.get('value'),
            'data_type': fact.get('data_type')
        }})

    return dict(patient_data)

def main():
    print("=" * 60)
    print("{self.nav_class} Patient Data Extraction")
    print("=" * 60)

    # Step 1: Get case IDs
    case_ids = get_nav{self.nav_num}_case_ids()
    print(f"\\nFound {{len(case_ids)}} {self.nav_class} patients:")
    for case_id in sorted(case_ids):
        print(f"  - {{case_id}}")

    # Step 2: Fetch facts from MongoDB
    print(f"\\nFetching atomic facts from MongoDB...")
    facts = fetch_nav{self.nav_num}_facts(case_ids)
    print(f"Retrieved {{len(facts)}} atomic facts")

    # Step 3: Organize by patient
    patient_data = organize_patient_data(facts)

    # Step 4: Save to JSON
    output_file = 'nav_{self.nav_num}.json'
    with open(output_file, 'w') as f:
        json.dump(patient_data, f, indent=2)

    print(f"\\n✅ Patient data saved to: {{output_file}}")

    # Summary statistics
    print("\\n" + "=" * 60)
    print("Summary Statistics:")
    print("=" * 60)
    for case_id in sorted(patient_data.keys()):
        num_facts = len(patient_data[case_id])
        print(f"  Case {{case_id}}: {{num_facts}} facts")

    print(f"\\nTotal patients: {{len(patient_data)}}")
    print(f"Total facts: {{len(facts)}}")

if __name__ == '__main__':
    main()
'''

        with open(script_path, 'w') as f:
            f.write(script_content)

        # Make executable
        os.chmod(script_path, 0o755)

        print(f"✅ Created: {script_path}")

    def step2_run_extraction(self):
        """Step 2: Run the extraction script"""
        print("\n" + "=" * 80)
        print("STEP 2: Fetching Patient Data from MongoDB")
        print("=" * 80)

        script_path = self.scripts_dir / f"extract_nav_{self.nav_num}_patients.py"

        # Run the script from the class directory
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=self.class_dir,
            capture_output=True,
            text=True
        )

        print(result.stdout)
        if result.returncode != 0:
            print(f"❌ Error running extraction script:")
            print(result.stderr)
            return False

        # Verify data file was created
        if not self.data_file.exists():
            print(f"❌ Error: {self.data_file} was not created")
            return False

        return True

    def step3_create_analysis_script(self):
        """Step 3: Create pattern analysis script"""
        print("\n" + "=" * 80)
        print("STEP 3: Creating Pattern Analysis Script")
        print("=" * 80)

        script_path = self.scripts_dir / f"analyze_nav_{self.nav_num}_pattern.py"

        script_content = f'''#!/usr/bin/env python3
"""
Analyze {self.nav_class} Patient Pattern
Identifies 100% common characteristics and branching decision points
"""

import json
from collections import defaultdict, Counter

def load_patient_data():
    """Load {self.nav_class} patient data"""
    with open('nav_{self.nav_num}.json', 'r') as f:
        return json.load(f)

def analyze_field_patterns(patient_data):
    """Analyze field frequency and values across all patients"""
    total_patients = len(patient_data)

    # Track field occurrences and values per patient
    field_patient_count = defaultdict(set)  # How many patients have this field
    field_values = defaultdict(lambda: defaultdict(int))  # Field -> Value -> Count
    field_categories = {{}}  # Field -> Category

    for case_id, facts in patient_data.items():
        for fact in facts:
            field_name = fact['field_name']
            category = fact.get('category', 'unknown')
            value = fact.get('value')

            field_patient_count[field_name].add(case_id)
            field_categories[field_name] = category

            # Convert value to string for counting
            if isinstance(value, dict):
                value_str = json.dumps(value, sort_keys=True)
            elif isinstance(value, list):
                value_str = str(sorted(value))
            else:
                value_str = str(value)

            field_values[field_name][value_str] += 1

    return field_patient_count, field_values, field_categories, total_patients

def identify_common_characteristics(field_patient_count, field_values, total_patients):
    """Identify fields that are 100% common across all patients"""
    common_fields = {{}}

    for field_name, patient_set in field_patient_count.items():
        coverage = len(patient_set) / total_patients * 100

        if coverage == 100.0:
            # This field is present in all patients
            values = field_values[field_name]
            unique_values = len(values)

            # If all patients have the SAME value, it's an entry criterion
            if unique_values == 1:
                common_fields[field_name] = {{
                    'coverage': 100.0,
                    'unique_values': unique_values,
                    'value': list(values.keys())[0],
                    'type': 'ENTRY_CRITERION'
                }}
            else:
                common_fields[field_name] = {{
                    'coverage': 100.0,
                    'unique_values': unique_values,
                    'values': dict(values),
                    'type': 'BRANCHING_POINT'
                }}

    return common_fields

def identify_branching_points(field_patient_count, field_values, total_patients, min_coverage=40):
    """Identify fields that create branching decision points"""
    branching_fields = {{}}

    for field_name, patient_set in field_patient_count.items():
        coverage = len(patient_set) / total_patients * 100
        values = field_values[field_name]
        unique_values = len(values)

        # Branching points:
        # - Present in at least min_coverage% of patients
        # - Have multiple distinct values (2+)
        # - Not too many values (< 20 to be manageable)
        if coverage >= min_coverage and 2 <= unique_values < 20:
            branching_fields[field_name] = {{
                'coverage': coverage,
                'unique_values': unique_values,
                'values': dict(values),
                'patient_count': len(patient_set)
            }}

    return branching_fields

def categorize_fields(field_categories):
    """Group fields by category"""
    categories = defaultdict(list)
    for field_name, category in field_categories.items():
        categories[category].append(field_name)
    return dict(categories)

def main():
    print("=" * 80)
    print("{self.nav_class} PATTERN ANALYSIS")
    print("=" * 80)

    # Load data
    patient_data = load_patient_data()
    print(f"\\nAnalyzing {{len(patient_data)}} {self.nav_class} patients...")

    # Analyze patterns
    field_patient_count, field_values, field_categories, total_patients = analyze_field_patterns(patient_data)

    print(f"Total unique fields: {{len(field_patient_count)}}")

    # Identify 100% common characteristics
    print("\\n" + "=" * 80)
    print("100% COMMON CHARACTERISTICS (Entry Criteria)")
    print("=" * 80)

    common_fields = identify_common_characteristics(field_patient_count, field_values, total_patients)
    entry_criteria = {{k: v for k, v in common_fields.items() if v['type'] == 'ENTRY_CRITERION'}}

    if entry_criteria:
        print(f"\\nFound {{len(entry_criteria)}} entry criteria (present in ALL patients with SAME value):\\n")
        for field_name, info in sorted(entry_criteria.items()):
            print(f"  ✓ {{field_name}}: {{info['value']}}")
    else:
        print("\\nNo absolute entry criteria found (no fields with 100% same value across all patients)")

    # Identify branching points
    print("\\n" + "=" * 80)
    print("BRANCHING DECISION POINTS")
    print("=" * 80)

    branching_fields = identify_branching_points(field_patient_count, field_values, total_patients)

    # Sort by coverage (descending)
    sorted_branching = sorted(branching_fields.items(), key=lambda x: x[1]['coverage'], reverse=True)

    print(f"\\nFound {{len(sorted_branching)}} branching fields:\\n")
    for field_name, info in sorted_branching[:20]:  # Show top 20
        print(f"  • {{field_name}}:")
        print(f"      Coverage: {{info['coverage']:.1f}}% ({{info['patient_count']}}/{{total_patients}} patients)")
        print(f"      Unique values: {{info['unique_values']}}")

        # Show value distribution
        values_sorted = sorted(info['values'].items(), key=lambda x: x[1], reverse=True)
        for val, count in values_sorted[:5]:  # Show top 5 values
            val_short = val[:60] + '...' if len(val) > 60 else val
            print(f"        - {{val_short}}: {{count}} patients")

        if len(values_sorted) > 5:
            print(f"        ... and {{len(values_sorted) - 5}} more values")
        print()

    # Categorize fields
    print("\\n" + "=" * 80)
    print("FIELDS BY CATEGORY")
    print("=" * 80)

    categories = categorize_fields(field_categories)
    for category in sorted(categories.keys()):
        fields = categories[category]
        print(f"\\n{{category.upper()}}: {{len(fields)}} fields")
        for field in sorted(fields)[:10]:  # Show first 10
            coverage = len(field_patient_count[field]) / total_patients * 100
            print(f"  - {{field}} ({{coverage:.0f}}%)")
        if len(fields) > 10:
            print(f"  ... and {{len(fields) - 10}} more")

    # Calculate pathway complexity
    print("\\n" + "=" * 80)
    print("PATHWAY COMPLEXITY ESTIMATE")
    print("=" * 80)

    # Take top branching fields with high coverage
    primary_branches = [info for _, info in sorted_branching[:5] if info['coverage'] >= 60]

    if primary_branches:
        total_pathways = 1
        print("\\nPrimary branching fields (>60% coverage):")
        for i, (field_name, info) in enumerate(sorted_branching[:5]):
            if info['coverage'] >= 60:
                print(f"  {{i+1}}. {{field_name}}: {{info['unique_values']}} options")
                total_pathways *= info['unique_values']

        print(f"\\nEstimated base pathways: {{total_pathways}}")
    else:
        print("\\nLimited primary branching - this may be a more focused classification")

    # Save detailed analysis
    output = {{
        'total_patients': total_patients,
        'total_fields': len(field_patient_count),
        'entry_criteria': entry_criteria,
        'branching_fields': branching_fields,
        'categories': categories,
        'field_coverage': {{
            field: {{
                'coverage': len(patients) / total_patients * 100,
                'patient_count': len(patients)
            }}
            for field, patients in field_patient_count.items()
        }}
    }}

    with open('nav_{self.nav_num}_pattern_analysis.json', 'w') as f:
        json.dump(output, f, indent=2)

    print("\\n" + "=" * 80)
    print("✅ Detailed analysis saved to: nav_{self.nav_num}_pattern_analysis.json")
    print("=" * 80)

if __name__ == '__main__':
    main()
'''

        with open(script_path, 'w') as f:
            f.write(script_content)

        # Make executable
        os.chmod(script_path, 0o755)

        print(f"✅ Created: {script_path}")

    def step3_run_analysis(self):
        """Step 3: Run pattern analysis"""
        print("\n" + "=" * 80)
        print("STEP 3: Analyzing Patient Patterns")
        print("=" * 80)

        script_path = self.scripts_dir / f"analyze_nav_{self.nav_num}_pattern.py"

        # Run the script from the class directory
        result = subprocess.run(
            [sys.executable, script_path],
            cwd=self.class_dir,
            capture_output=True,
            text=True
        )

        print(result.stdout)
        if result.returncode != 0:
            print(f"❌ Error running analysis script:")
            print(result.stderr)
            return False

        # Verify analysis file was created
        if not self.pattern_file.exists():
            print(f"❌ Error: {self.pattern_file} was not created")
            return False

        return True

    def step4_create_verification_script(self):
        """Step 4: Create tree coverage verification script"""
        print("\n" + "=" * 80)
        print("STEP 4: Creating Verification Script")
        print("=" * 80)

        script_path = self.scripts_dir / f"verify_nav_{self.nav_num}_tree_coverage.py"

        script_content = f'''#!/usr/bin/env python3
"""
Verify {self.nav_class} Tree Coverage
Ensures all atomic facts from MongoDB are represented in the branching tree
"""

import pymongo
import json
from collections import defaultdict

# MongoDB connection
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# Fields to EXCLUDE (notes/descriptions)
EXCLUDE_FIELDS = {{
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}}

# Fields currently in the branching tree
# TODO: Update this set with ALL fields from your branching tree
FIELDS_IN_TREE = {{
    # Add your tree fields here after creating the tree
    # Example:
    # 'age', 'gender', 'menopausal_status',
    # 'er', 'pr', 'her2', 'ki67_percentage',
    # 'stage', 'grade', 'histology', 'laterality',
}}

def get_nav{self.nav_num}_case_ids():
    """Extract {self.nav_class} case IDs from caseid_classes.json"""
    with open('../../src/data/caseid_classes.json', 'r') as f:
        data = json.load(f)

    nav_cases = []
    for entry in data:
        classes = entry.get('class', [])
        if '{self.nav_class}' in classes:
            nav_cases.append(str(entry['case_id']))

    return list(set(nav_cases))

def fetch_nav{self.nav_num}_facts(case_ids):
    """Fetch all atomic facts for {self.nav_class} patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    facts = list(collection.find({{
        'case_id': {{'$in': case_ids}},
        'field_name': {{'$nin': list(EXCLUDE_FIELDS)}}
    }}))

    return facts

def analyze_coverage(facts):
    """Analyze which facts are covered in the tree"""
    field_data = defaultdict(lambda: {{
        'category': None,
        'count': 0,
        'sample_values': set(),
        'case_ids': set()
    }})

    for fact in facts:
        field_name = fact.get('field_name')
        category = fact.get('category')
        value = fact.get('value')
        case_id = fact.get('case_id')

        if field_name:
            field_data[field_name]['category'] = category
            field_data[field_name]['count'] += 1
            field_data[field_name]['case_ids'].add(case_id)

            if len(field_data[field_name]['sample_values']) < 5:
                val_str = str(value)[:100]
                field_data[field_name]['sample_values'].add(val_str)

    all_fields = set(field_data.keys())
    covered_fields = all_fields & FIELDS_IN_TREE
    missing_fields = all_fields - FIELDS_IN_TREE

    return field_data, covered_fields, missing_fields

def generate_report(field_data, covered_fields, missing_fields, total_patients):
    """Generate detailed coverage report"""
    report_lines = []

    report_lines.append("=" * 80)
    report_lines.append(f"{self.nav_class} BRANCHING TREE COVERAGE REPORT")
    report_lines.append("=" * 80)
    report_lines.append("")

    total_fields = len(field_data)
    coverage_pct = (len(covered_fields) / total_fields * 100) if total_fields > 0 else 0

    report_lines.append(f"Total Patients: {{total_patients}}")
    report_lines.append(f"Total Fields: {{total_fields}}")
    report_lines.append(f"Covered Fields: {{len(covered_fields)}}")
    report_lines.append(f"Missing Fields: {{len(missing_fields)}}")
    report_lines.append(f"Coverage: {{coverage_pct:.1f}}%")
    report_lines.append("")

    if missing_fields:
        report_lines.append("=" * 80)
        report_lines.append(f"❌ MISSING FIELDS ({{len(missing_fields)}})")
        report_lines.append("=" * 80)
        report_lines.append("")

        # Group by category
        by_category = defaultdict(list)
        for field in sorted(missing_fields):
            category = field_data[field]['category'] or 'unknown'
            by_category[category].append(field)

        for category in sorted(by_category.keys()):
            fields = by_category[category]
            report_lines.append(f"{{category.upper()}} ({{len(fields)}} fields):")
            for field in fields:
                info = field_data[field]
                report_lines.append(f"  - {{field}}")
                report_lines.append(f"      Count: {{info['count']}}, Patients: {{len(info['case_ids'])}}")
                report_lines.append(f"      Sample values: {{list(info['sample_values'])[:3]}}")
            report_lines.append("")
    else:
        report_lines.append("=" * 80)
        report_lines.append("🎉 100% COVERAGE!")
        report_lines.append("=" * 80)
        report_lines.append("")
        report_lines.append("All atomic facts from MongoDB are represented in the branching tree.")

    return "\\n".join(report_lines)

def main():
    print("Verifying {self.nav_class} Branching Tree Coverage")
    print("=" * 80)

    # Get case IDs
    case_ids = get_nav{self.nav_num}_case_ids()
    print(f"Found {{len(case_ids)}} {self.nav_class} patients")

    # Fetch facts
    facts = fetch_nav{self.nav_num}_facts(case_ids)
    print(f"Fetched {{len(facts)}} facts")

    # Analyze
    field_data, covered_fields, missing_fields = analyze_coverage(facts)

    total_fields = len(field_data)
    coverage_pct = (len(covered_fields) / total_fields * 100) if total_fields > 0 else 0

    print(f"\\nCoverage: {{len(covered_fields)}}/{{total_fields}} = {{coverage_pct:.1f}}%")

    if missing_fields:
        print(f"\\n❌ Missing {{len(missing_fields)}} fields:")
        for field in sorted(missing_fields)[:10]:
            print(f"  - {{field}}")
        if len(missing_fields) > 10:
            print(f"  ... and {{len(missing_fields) - 10}} more")
    else:
        print("\\n🎉 100% COVERAGE!")

    # Generate and save report
    report = generate_report(field_data, covered_fields, missing_fields, len(case_ids))

    report_file = 'nav_{self.nav_num}_tree_coverage_report.txt'
    with open(report_file, 'w') as f:
        f.write(report)

    print(f"\\n✅ Detailed report saved to: {{report_file}}")

    return 0 if not missing_fields else 1

if __name__ == '__main__':
    exit(main())
'''

        with open(script_path, 'w') as f:
            f.write(script_content)

        # Make executable
        os.chmod(script_path, 0o755)

        print(f"✅ Created: {script_path}")

    def step5_create_readme(self):
        """Step 5: Create README for the class"""
        print("\n" + "=" * 80)
        print("STEP 5: Creating README")
        print("=" * 80)

        # Load pattern analysis if available
        pattern_info = ""
        if self.pattern_file.exists():
            with open(self.pattern_file, 'r') as f:
                pattern_data = json.load(f)
                total_patients = pattern_data.get('total_patients', 'N/A')
                total_fields = pattern_data.get('total_fields', 'N/A')
                entry_criteria_count = len(pattern_data.get('entry_criteria', {{}}))
                branching_count = len(pattern_data.get('branching_fields', {{}}))

                pattern_info = f"""
## Pattern Summary

- **Total Patients:** {total_patients}
- **Total Unique Fields:** {total_fields}
- **Entry Criteria (100% common):** {entry_criteria_count} fields
- **Branching Decision Points:** {branching_count} fields
"""

        readme_content = f"""# {self.nav_class} Classification Tree

This directory contains the automated classification tree content for {self.nav_class}.

## Overview

This classification tree represents a production-ready patient routing schema that uses
atomic facts from MongoDB to classify patients into the {self.nav_class} category.

{pattern_info}

## Files

- **`nav_{self.nav_num}.json`** - Patient data extracted from MongoDB
- **`nav_{self.nav_num}_pattern_analysis.json`** - Detailed pattern analysis output
- **`nav_{self.nav_num}_pattern_summary.md`** - Human-readable pattern summary
- **`nav_{self.nav_num}_branching_tree.md`** - Main branching tree (Mermaid diagram)
- **`nav_{self.nav_num}_tree_coverage_report.txt`** - Coverage verification report
- **`scripts/`** - Automation scripts

## Scripts

### 1. Extract Patient Data
```bash
cd {self.class_dir}
python scripts/extract_nav_{self.nav_num}_patients.py
```

Extracts all case IDs for {self.nav_class} from `caseid_classes.json` and fetches
their atomic facts from MongoDB.

### 2. Analyze Patterns
```bash
python scripts/analyze_nav_{self.nav_num}_pattern.py
```

Analyzes patient data to identify:
- 100% common characteristics (entry criteria)
- Branching decision points
- Field coverage statistics
- Pathway complexity

### 3. Verify Tree Coverage
```bash
python scripts/verify_nav_{self.nav_num}_tree_coverage.py
```

Verifies that all atomic facts from MongoDB are represented in the branching tree.
Target: 100% coverage.

## Workflow

1. **Extract Data**: Run extraction script to fetch patient data from MongoDB
2. **Analyze Pattern**: Identify entry criteria and branching points
3. **Create Tree**: Manually create branching tree based on pattern analysis
4. **Verify Coverage**: Run verification script to ensure 100% field coverage
5. **Iterate**: Add missing fields to tree until 100% coverage is achieved

## Requirements

- Python 3.7+
- pymongo
- Access to MongoDB instance at `mongodb://localhost:27017`
- Database: `navya_kb`, Collection: `patient_atomic_facts`

## Next Steps

1. Review `nav_{self.nav_num}_pattern_analysis.json` to understand the patient cohort
2. Create `nav_{self.nav_num}_branching_tree.md` with Mermaid diagram
3. Update `FIELDS_IN_TREE` in `scripts/verify_nav_{self.nav_num}_tree_coverage.py`
4. Run verification to achieve 100% coverage

## Reference

See `PROMPT_CREATE_CLASSIFICATION_TREE.md` in project root for detailed instructions.
"""

        with open(self.readme_file, 'w') as f:
            f.write(readme_content)

        print(f"✅ Created: {self.readme_file}")

    def run_all_steps(self):
        """Run all automation steps"""
        try:
            # Check prerequisites
            if not self.check_prerequisites():
                return False

            # Step 0: Create folder structure
            self.step0_create_folder_structure()

            # Step 1: Identify target class (implicit in other steps)
            case_ids = self.step1_identify_target_class()

            if not case_ids:
                print(f"❌ No patients found for {self.nav_class}")
                return False

            # Step 2: Create and run extraction script
            self.step2_create_extraction_script()
            if not self.step2_run_extraction():
                return False

            # Step 3: Create and run analysis script
            self.step3_create_analysis_script()
            if not self.step3_run_analysis():
                return False

            # Step 4: Create verification script (tree needs to be created manually first)
            self.step4_create_verification_script()

            # Step 5: Create README
            self.step5_create_readme()

            # Final summary
            print("\n" + "=" * 80)
            print("🎉 SUCCESS! Class content created successfully")
            print("=" * 80)
            print(f"\nClass directory: {self.class_dir}")
            print(f"\nNext steps:")
            print(f"1. Review pattern analysis: {self.pattern_file}")
            print(f"2. Create branching tree: {self.tree_file}")
            print(f"3. Update FIELDS_IN_TREE in: {self.scripts_dir}/verify_nav_{self.nav_num}_tree_coverage.py")
            print(f"4. Run verification: python {self.scripts_dir}/verify_nav_{self.nav_num}_tree_coverage.py")
            print(f"\nSee README: {self.readme_file}")

            return True

        except Exception as e:
            print(f"\n❌ Error during execution: {e}")
            import traceback
            traceback.print_exc()
            return False


def main():
    parser = argparse.ArgumentParser(
        description='Automated NAV Classification Tree Creator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create complete class content for NAV_1
  python create_nav_class.py NAV_1

  # Force overwrite existing content
  python create_nav_class.py NAV_9 --force

  # Run specific steps only
  python create_nav_class.py NAV_15 --steps extract,analyze
        """
    )

    parser.add_argument(
        'nav_class',
        help='NAV classification class (e.g., NAV_1, NAV_9, NAV_15)'
    )

    parser.add_argument(
        '--force',
        action='store_true',
        help='Force overwrite existing content'
    )

    parser.add_argument(
        '--steps',
        help='Comma-separated list of steps to run (extract,analyze,verify)',
        default='all'
    )

    args = parser.parse_args()

    # Create the creator instance
    creator = NAVClassCreator(args.nav_class, force=args.force)

    # Run all steps
    if args.steps == 'all':
        success = creator.run_all_steps()
    else:
        # Run specific steps
        steps = [s.strip() for s in args.steps.split(',')]
        success = True

        if 'extract' in steps:
            creator.step0_create_folder_structure()
            creator.step2_create_extraction_script()
            success = success and creator.step2_run_extraction()

        if 'analyze' in steps:
            creator.step3_create_analysis_script()
            success = success and creator.step3_run_analysis()

        if 'verify' in steps:
            creator.step4_create_verification_script()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
