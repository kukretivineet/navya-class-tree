#!/usr/bin/env python3
"""
Build Proper Hierarchical Tree for NAV_23 Breast Cancer Patients

This script creates a properly structured hierarchical tree (not sequential chains)
based on clinical workflow, with decision points creating branches and related
fields organized as siblings.
"""

import pymongo
from collections import defaultdict
import json
from typing import Dict, List, Set, Any

# MongoDB connection
MONGODB_URI = 'mongodb://localhost:27017'
MONGO_DATABASE = 'navya_kb'
MONGO_COLLECTION = 'patient_atomic_facts'

# NAV_23 case IDs
NAV_23_CASE_IDS = ['57758', '59325', '60972', '61092', '62305', '67171', '73968']

# Fields to EXCLUDE (notes/descriptions - not atomic facts)
EXCLUDE_FIELDS = {
    # Explicit notes
    'oncology_note', 'clinical_note', 'pathology_note', 'note', 'smoking_note',
    # Descriptions and free text
    'clinical_context', 'description', 'oncotype_dx_description', 'details',
    'general_condition', 'abnormal_ipsilateral_mammogram', 'current_plan',
    'dcis_description'
}

# Decision point fields (create branches)
DECISION_FIELDS = {
    'laterality': {'type': 'categorical', 'values': ['left', 'right', 'bilateral']},
    'grade': {'type': 'categorical', 'values': ['I', 'II', 'III']},
    'stage': {'type': 'categorical', 'values': ['IA', 'IB', 'IIA', 'IIB', 'IIIA', 'IIIB', 'IIIC', 'IV']},
    'er': {'type': 'status', 'field': 'status', 'values': ['positive', 'negative']},
    'pr': {'type': 'status', 'field': 'status', 'values': ['positive', 'negative']},
    'her2': {'type': 'status', 'field': 'status', 'values': ['positive', 'negative', 'equivocal']},
    'dcis_present': {'type': 'boolean', 'values': [True, False]},
    'lcis_present': {'type': 'boolean', 'values': [True, False]},
    'lvi': {'type': 'boolean', 'values': [True, False]},
    'margins': {'type': 'categorical', 'values': ['negative', 'positive', 'close']},
    'oncotype_dx_risk': {'type': 'categorical', 'values': ['low', 'intermediate', 'high']},
    'brca1': {'type': 'categorical', 'values': ['negative', 'positive']},
    'brca2': {'type': 'categorical', 'values': ['negative', 'positive']},
}


class TreeNode:
    """Represents a node in the hierarchical tree"""

    def __init__(self, name: str, node_type: str = 'field', level: int = 0):
        self.name = name
        self.node_type = node_type  # 'root', 'group', 'field', 'decision'
        self.level = level
        self.children = []
        self.metadata = {}
        self.is_decision_point = False
        self.branch_values = []

    def add_child(self, child: 'TreeNode'):
        """Add a child node"""
        self.children.append(child)
        return child

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation"""
        result = {
            'name': self.name,
            'type': self.node_type,
            'level': self.level,
            'is_decision_point': self.is_decision_point,
        }

        if self.branch_values:
            result['branch_values'] = self.branch_values

        if self.metadata:
            result['metadata'] = self.metadata

        if self.children:
            result['children'] = [child.to_dict() for child in self.children]

        return result


def fetch_nav23_facts():
    """Fetch all atomic facts for NAV_23 patients from MongoDB"""
    client = pymongo.MongoClient(MONGODB_URI)
    db = client[MONGO_DATABASE]
    collection = db[MONGO_COLLECTION]

    # Fetch facts, excluding note/description fields
    facts = list(collection.find({
        'case_id': {'$in': NAV_23_CASE_IDS},
        'field_name': {'$nin': list(EXCLUDE_FIELDS)}
    }))

    print(f"Fetched {len(facts)} atomic facts for {len(NAV_23_CASE_IDS)} NAV_23 patients")

    # Organize by field_name
    field_data = defaultdict(lambda: {'category': None, 'values': set(), 'count': 0})

    for fact in facts:
        field_name = fact.get('field_name')
        category = fact.get('category')
        value = fact.get('value')

        if field_name:
            field_data[field_name]['category'] = category
            field_data[field_name]['count'] += 1
            # Store sample values (limit to 20)
            if len(field_data[field_name]['values']) < 20:
                field_data[field_name]['values'].add(str(value)[:100])

    return dict(field_data)


def build_hierarchical_tree(field_data: Dict) -> TreeNode:
    """Build the proper hierarchical tree structure"""

    # Create root
    root = TreeNode("Breast Cancer Patient", node_type='root', level=0)

    # LEVEL 1: Demographics Group (siblings)
    demographics = root.add_child(TreeNode("Demographics", node_type='group', level=1))
    demographics.add_child(TreeNode("age", node_type='field', level=2))
    demographics.add_child(TreeNode("gender", node_type='field', level=2))

    # LEVEL 2: Clinical Presentation Group (siblings)
    clinical_pres = root.add_child(TreeNode("Clinical Presentation", node_type='group', level=1))

    # Add available fields
    pres_fields = ['complaints', 'ecog', 'birads', 'primary_diagnosis']
    for field in pres_fields:
        if field in field_data:
            clinical_pres.add_child(TreeNode(field, node_type='field', level=2))

    # LEVEL 3: Diagnosis Group with laterality decision
    diagnosis = root.add_child(TreeNode("Diagnosis", node_type='group', level=1))

    # ICD10 code
    if 'code' in field_data:
        diagnosis.add_child(TreeNode("code", node_type='field', level=2))

    # Laterality - DECISION POINT
    if 'laterality' in field_data:
        laterality_node = diagnosis.add_child(TreeNode("laterality", node_type='decision', level=2))
        laterality_node.is_decision_point = True
        laterality_node.branch_values = ['left', 'right', 'bilateral']

    # Histology, Grade, Stage (siblings)
    diag_fields = ['histology', 'grade', 'stage']
    for field in diag_fields:
        if field in field_data:
            node = diagnosis.add_child(TreeNode(field, node_type='field', level=2))
            if field in DECISION_FIELDS:
                node.is_decision_point = True
                node.branch_values = DECISION_FIELDS[field]['values']

    # LEVEL 4: Tumor Characteristics Group (siblings)
    tumor_char = root.add_child(TreeNode("Tumor Characteristics", node_type='group', level=1))

    tumor_fields = [
        'primary_site', 'location', 'tumor_site', 'size_cm', 'dimensions_cm',
        'pathological_tumor_site', 'pathological_tumor_site_2',
        'pathological_tumor_size_cm', 'pathological_tumor_size1_cm',
        'pathological_tumor_size2_cm', 'pathological_tumor_size3_cm',
        'focality', 'dcis_present', 'lcis_present',
        'necrosis_present', 'microcalcification_present',
        'additional_tumors'
    ]

    for field in tumor_fields:
        if field in field_data:
            node = tumor_char.add_child(TreeNode(field, node_type='field', level=2))
            if field in DECISION_FIELDS:
                node.is_decision_point = True
                node.branch_values = DECISION_FIELDS[field]['values']

    # LEVEL 5: Biomarkers Group with status branches
    biomarkers = root.add_child(TreeNode("Biomarkers", node_type='group', level=1))

    # ER Status - DECISION POINT with sub-fields
    if 'er' in field_data:
        er_node = biomarkers.add_child(TreeNode("er", node_type='decision', level=2))
        er_node.is_decision_point = True
        er_node.branch_values = ['positive', 'negative']
        er_node.metadata = {'note': 'Contains status, percentage, ihc sub-fields in a dict'}

    # PR Status - DECISION POINT with sub-fields
    if 'pr' in field_data:
        pr_node = biomarkers.add_child(TreeNode("pr", node_type='decision', level=2))
        pr_node.is_decision_point = True
        pr_node.branch_values = ['positive', 'negative']
        pr_node.metadata = {'note': 'Contains status, percentage, ihc sub-fields in a dict'}

    # HER2 Status - DECISION POINT with sub-fields
    if 'her2' in field_data:
        her2_node = biomarkers.add_child(TreeNode("her2", node_type='decision', level=2))
        her2_node.is_decision_point = True
        her2_node.branch_values = ['positive', 'negative', 'equivocal']
        her2_node.metadata = {'note': 'Contains status, fish, ihc sub-fields in a dict'}

    # Other biomarkers
    other_bio = ['ki67_percentage', 'modified_bloom_richardson_score', 'mrbs',
                 'cancer_grade', 'ihc_negative']
    for field in other_bio:
        if field in field_data:
            biomarkers.add_child(TreeNode(field, node_type='field', level=2))

    # LEVEL 6: TNM Staging Group (siblings)
    tnm = root.add_child(TreeNode("TNM Staging", node_type='group', level=1))

    tnm_fields = [
        'clinical_tnm', 'pathological_tnm', 't', 'n', 'm',
        'pathological_prognostic_stage', 'pathological_prognostic_tnm_stage'
    ]

    for field in tnm_fields:
        if field in field_data:
            tnm.add_child(TreeNode(field, node_type='field', level=2))

    # LEVEL 7: Pathology Details Group (siblings)
    pathology = root.add_child(TreeNode("Pathology Details", node_type='group', level=1))

    path_fields = [
        'diagnosis_method', 'diagnosis_made_by', 'malignant_disease',
        'margins', 'margin_distance_mm', 'final_margins_surgery',
        'lvi', 'extranodal_extension',
        'skin_involvement', 'nipple_involvement',
        'muscle_involvement', 'skeletal_muscle_involvement',
        'dermal_lymphovascular_invasion',
        'microcalcification',
        'her2_neu_average_copy_number'
    ]

    for field in path_fields:
        if field in field_data:
            node = pathology.add_child(TreeNode(field, node_type='field', level=2))
            if field in DECISION_FIELDS:
                node.is_decision_point = True
                node.branch_values = DECISION_FIELDS[field]['values']

    # Lymph nodes (grouped as siblings)
    ln_group = pathology.add_child(TreeNode("Lymph Nodes", node_type='group', level=2))
    ln_fields = [
        'lymph_nodes_positive', 'lymph_nodes_resected',
        'lymph_node_location',
        'number_of_pathological_regional_lymph_nodes_positive',
        'number_of_pathological_regional_lymph_nodes_resected',
        'number_of_pathological_left_sentinel_lymph_nodes_positive_resected',
        'pathological_regional_lymph_nodes_size_cm',
        'pathological_right_axillary_lymph_node_size_cm',
        'pathological_right_axillary_lymph_nodes_positive',
        'pathological_right_axillary_lymph_nodes_resected',
        'pathological_right_axillary_sentinel_lymph_nodes_positive',
        'pathological_right_axillary_sentinel_lymph_nodes_resected'
    ]

    for field in ln_fields:
        if field in field_data:
            ln_group.add_child(TreeNode(field, node_type='field', level=3))

    # LEVEL 8: Genetic Testing Group (siblings)
    genetic = root.add_child(TreeNode("Genetic Testing", node_type='group', level=1))

    if 'panel_name' in field_data:
        genetic.add_child(TreeNode("panel_name", node_type='field', level=2))

    # Germline genes - DECISION POINTS
    gene_fields = ['brca1', 'brca2', 'tp53', 'chek2', 'palb2', 'other_genes']
    for field in gene_fields:
        if field in field_data:
            node = genetic.add_child(TreeNode(field, node_type='field', level=2))
            if field in DECISION_FIELDS:
                node.is_decision_point = True
                node.branch_values = DECISION_FIELDS[field]['values']

    # Oncotype Dx
    onco_fields = ['oncotype_dx_score', 'oncotype_dx_risk',
                   'oncotype_dx_chemotherapy_benefit_percentage',
                   'oncotype_dx_recurrence_risk_9yr_with_hormone_therapy_alone']
    for field in onco_fields:
        if field in field_data:
            node = genetic.add_child(TreeNode(field, node_type='field', level=2))
            if field in DECISION_FIELDS:
                node.is_decision_point = True
                node.branch_values = DECISION_FIELDS[field]['values']

    # LEVEL 9: Patient History Group (grouped siblings)
    history = root.add_child(TreeNode("Patient History", node_type='group', level=1))

    # Family History subgroup
    fam_hist = history.add_child(TreeNode("Family History", node_type='group', level=2))
    fam_fields = ['cancer_history', 'first_degree_breast_cancer']
    for field in fam_fields:
        if field in field_data:
            fam_hist.add_child(TreeNode(field, node_type='field', level=3))

    # Reproductive History subgroup
    repro_hist = history.add_child(TreeNode("Reproductive History", node_type='group', level=2))
    repro_fields = [
        'menopausal_status', 'gravida', 'para',
        'age_at_menarche', 'age_at_first_pregnancy',
        'oral_contraceptive_use', 'hrt_use'
    ]
    for field in repro_fields:
        if field in field_data:
            repro_hist.add_child(TreeNode(field, node_type='field', level=3))

    # Social History subgroup
    social_hist = history.add_child(TreeNode("Social History", node_type='group', level=2))
    social_fields = ['smoking', 'alcohol', 'alcohol_units_per_week', 'drug_use']
    for field in social_fields:
        if field in field_data:
            social_hist.add_child(TreeNode(field, node_type='field', level=3))

    # Medical History subgroup
    med_hist = history.add_child(TreeNode("Medical History", node_type='group', level=2))
    med_fields = ['past_medical', 'past_surgical', 'prior_history_of_cancer']
    for field in med_fields:
        if field in field_data:
            med_hist.add_child(TreeNode(field, node_type='field', level=3))

    # LEVEL 10: Laboratory Group (siblings)
    lab = root.add_child(TreeNode("Laboratory", node_type='group', level=1))

    lab_fields = ['cbc', 'chem_7', 'lft', 'rft', 'ef_percentage', 'hemoglobin']
    for field in lab_fields:
        if field in field_data:
            lab.add_child(TreeNode(field, node_type='field', level=2))

    # LEVEL 11: Treatment Group (workflow sequence)
    treatment = root.add_child(TreeNode("Treatment", node_type='group', level=1))

    treatment_fields = [
        'surgery_intent_timing', 'intent_timing',
        'surgery_name', 'surgery_date',
        'therapy_regimen', 'treatment_start_date', 'treatment_end_date'
    ]

    for field in treatment_fields:
        if field in field_data:
            treatment.add_child(TreeNode(field, node_type='field', level=2))

    return root


def count_fields_in_tree(node: TreeNode) -> Set[str]:
    """Recursively count all field names in the tree"""
    fields = set()

    if node.node_type == 'field' or node.node_type == 'decision':
        fields.add(node.name)

    for child in node.children:
        fields.update(count_fields_in_tree(child))

    return fields


def main():
    """Main execution"""
    print("="*80)
    print("Building Proper Hierarchical Tree for NAV_23 Breast Cancer Patients")
    print("="*80)

    # Fetch data
    print("\n1. Fetching atomic facts from MongoDB...")
    field_data = fetch_nav23_facts()
    print(f"   Found {len(field_data)} unique atomic fact fields")

    # Build tree
    print("\n2. Building hierarchical tree structure...")
    tree = build_hierarchical_tree(field_data)

    # Validate
    print("\n3. Validating tree structure...")
    fields_in_tree = count_fields_in_tree(tree)
    fields_in_data = set(field_data.keys())

    # Check coverage
    missing_fields = fields_in_data - fields_in_tree
    extra_fields = fields_in_tree - fields_in_data

    print(f"   Fields in MongoDB: {len(fields_in_data)}")
    print(f"   Fields in tree: {len(fields_in_tree)}")
    print(f"   Coverage: {len(fields_in_tree)/len(fields_in_data)*100:.1f}%")

    if missing_fields:
        print(f"\n   ⚠️  Missing {len(missing_fields)} fields from tree:")
        for field in sorted(missing_fields):
            print(f"      - {field} (category: {field_data[field]['category']})")
    else:
        print("\n   ✅ All fields included in tree!")

    if extra_fields:
        print(f"\n   ⚠️  Extra {len(extra_fields)} fields in tree (not in data):")
        for field in sorted(extra_fields):
            print(f"      - {field}")

    # Save JSON
    print("\n4. Saving tree to JSON...")
    tree_dict = tree.to_dict()
    tree_dict['metadata'] = {
        'description': 'Proper hierarchical tree for NAV_23 breast cancer patients',
        'total_patients': len(NAV_23_CASE_IDS),
        'total_fields': len(fields_in_tree),
        'excluded_fields': list(EXCLUDE_FIELDS),
        'decision_fields': list(DECISION_FIELDS.keys())
    }

    output_file = '../nav_23_proper_hierarchical_tree.json'
    with open(output_file, 'w') as f:
        json.dump(tree_dict, f, indent=2)

    print(f"   ✅ Saved to {output_file}")

    print("\n" + "="*80)
    print("✅ Tree building complete!")
    print("="*80)

    return tree, field_data, missing_fields


if __name__ == '__main__':
    main()
