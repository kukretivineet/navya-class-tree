#!/usr/bin/env python3
"""
Shared utilities for NAV Classification Pipeline
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import pymongo

# MongoDB configuration
MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
MONGO_DATABASE = os.getenv('MONGO_DATABASE', 'navya_kb')
MONGO_COLLECTION = os.getenv('MONGO_COLLECTION', 'patient_atomic_facts')

# Fields to EXCLUDE
EXCLUDE_FIELDS = {
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

# Clinical workflow order
CLINICAL_WORKFLOW_ORDER = [
    "demographics",
    "clinical_history",
    "clinical",
    "pathology",
    "biomarkers",
    "staging",
    "genetics",
    "treatment"
]


class PipelineConfig:
    """Pipeline configuration"""

    def __init__(self, nav_class: str, base_dir: Path = None):
        self.nav_class = nav_class.upper()
        self.nav_num = nav_class.lower().replace('nav_', '')

        # Base directory
        if base_dir is None:
            base_dir = Path(__file__).parent
        self.base_dir = base_dir

        # Main class directory
        self.class_dir = base_dir / "class_content" / f"nav_{self.nav_num}"

        # Subdirectories
        self.data_dir = self.class_dir / "data"
        self.analysis_dir = self.class_dir / "analysis"
        self.trees_dir = self.class_dir / "trees"
        self.reports_dir = self.class_dir / "reports"
        self.scripts_dir = self.class_dir / "scripts"

        # File paths
        self.patient_data_file = self.data_dir / f"nav_{self.nav_num}.json"
        self.pattern_analysis_file = self.analysis_dir / f"nav_{self.nav_num}_pattern_analysis.json"
        self.tree_structure_file = self.trees_dir / f"nav_{self.nav_num}_tree_structure.json"
        self.tree_freq_file = self.trees_dir / f"nav_{self.nav_num}_tree_with_frequencies.json"
        self.mermaid_file = self.trees_dir / f"nav_{self.nav_num}_branching_tree.md"
        self.coverage_report_file = self.reports_dir / f"nav_{self.nav_num}_tree_coverage_report.txt"
        self.readme_file = self.class_dir / "README.md"

    def create_directories(self):
        """Create all necessary directories"""
        self.class_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
        self.analysis_dir.mkdir(exist_ok=True)
        self.trees_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)
        self.scripts_dir.mkdir(exist_ok=True)


def get_case_ids_for_class(nav_class: str, caseid_file: Path) -> List[str]:
    """Extract case IDs for a specific NAV class"""
    with open(caseid_file, 'r') as f:
        data = json.load(f)

    case_ids = []
    for entry in data:
        classes = entry.get('class', [])
        if nav_class.upper() in classes:
            case_ids.append(str(entry['case_id']))

    return list(set(case_ids))


def fetch_patient_facts(case_ids: List[str]) -> List[Dict]:
    """Fetch atomic facts from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    facts = list(collection.find({
        'case_id': {'$in': case_ids},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    return facts


def organize_patient_data(facts: List[Dict]) -> Dict[str, List[Dict]]:
    """Organize facts by patient case_id"""
    from collections import defaultdict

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


def count_field_values(patient_data: Dict, field_name: str) -> Dict[str, int]:
    """
    Count how many patients have each value for a given field

    Returns:
        Dict mapping value → count
        Example: {"Negative": 11, "Positive": 7}
    """
    from collections import defaultdict

    value_counts = defaultdict(int)

    for case_id, facts in patient_data.items():
        for fact in facts:
            if fact['field_name'] == field_name:
                value = fact['value']

                # Convert to hashable string for counting
                if isinstance(value, dict):
                    value_str = json.dumps(value, sort_keys=True)
                elif isinstance(value, list):
                    value_str = str(sorted(value))
                elif isinstance(value, bool):
                    value_str = str(value)
                else:
                    value_str = str(value)

                value_counts[value_str] += 1

    return dict(value_counts)


def analyze_field_coverage(patient_data: Dict, field_name: str) -> Dict:
    """
    Analyze coverage and distribution for a field

    Returns:
        {
            'total_patients': int,
            'patients_with_field': int,
            'coverage_percentage': float,
            'value_distribution': {value: count},
            'unique_values': int
        }
    """
    total_patients = len(patient_data)
    patients_with_field = set()
    value_counts = count_field_values(patient_data, field_name)

    for case_id, facts in patient_data.items():
        for fact in facts:
            if fact['field_name'] == field_name:
                patients_with_field.add(case_id)

    return {
        'total_patients': total_patients,
        'patients_with_field': len(patients_with_field),
        'coverage_percentage': len(patients_with_field) / total_patients * 100,
        'value_distribution': value_counts,
        'unique_values': len(value_counts)
    }


def load_json_file(file_path: Path) -> Dict:
    """Load JSON file safely"""
    with open(file_path, 'r') as f:
        return json.load(f)


def save_json_file(data: Dict, file_path: Path, indent: int = 2):
    """Save JSON file safely"""
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=indent)


def get_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.utcnow().isoformat() + 'Z'


def extract_fields_from_tree(tree_structure: Dict) -> set:
    """
    Extract all field names referenced in the tree structure

    Used for coverage verification
    """
    fields = set()

    # Entry criteria
    if 'entry_criteria' in tree_structure:
        fields.update(tree_structure['entry_criteria'].keys())

    # Tree nodes
    if 'tree' in tree_structure and 'nodes' in tree_structure['tree']:
        for node in tree_structure['tree']['nodes']:
            if 'field_name' in node:
                fields.add(node['field_name'])

    return fields


def print_section_header(title: str, width: int = 80):
    """Print formatted section header"""
    print("\n" + "=" * width)
    print(title.center(width))
    print("=" * width)


def print_subsection(title: str, width: int = 80):
    """Print formatted subsection"""
    print("\n" + "-" * width)
    print(title)
    print("-" * width)


def format_percentage(value: float) -> str:
    """Format percentage with 1 decimal place"""
    return f"{value:.1f}%"


def format_count(value: int, total: int) -> str:
    """Format count with percentage"""
    pct = (value / total * 100) if total > 0 else 0
    return f"{value}/{total} ({format_percentage(pct)})"


# Export all utilities
__all__ = [
    'PipelineConfig',
    'MONGODB_URI',
    'MONGO_DATABASE',
    'MONGO_COLLECTION',
    'EXCLUDE_FIELDS',
    'CLINICAL_WORKFLOW_ORDER',
    'get_case_ids_for_class',
    'fetch_patient_facts',
    'organize_patient_data',
    'count_field_values',
    'analyze_field_coverage',
    'load_json_file',
    'save_json_file',
    'get_timestamp',
    'extract_fields_from_tree',
    'print_section_header',
    'print_subsection',
    'format_percentage',
    'format_count',
]
