"""
Create proper hierarchical tree structure from MongoDB atomic facts
Aligned with flow.png and breast_cancer_complete_tree.md structure

This creates a TREE structure (not a flowchart):
- ROOT node at top
- Branches split at decision points (diamonds in flow.png)
- Each branch is independent and complete
- Multiple paths through the tree based on patient data
"""

from pymongo import MongoClient
import json
from collections import defaultdict
from datetime import datetime


class PatientFactTree:
    """Build hierarchical tree from atomic facts"""

    def __init__(self):
        self.tree_structure = self._define_tree_structure()
        self.field_mapping = self._define_field_mapping()

    def _define_tree_structure(self):
        """
        Define the complete tree structure based on flow.png
        Each node can have:
        - fields: list of data fields at this node
        - children: list of next nodes (sequential)
        - branches: dict of decision branches (branching)
        """
        return {
            "ROOT": {
                "name": "Breast Cancer Patient",
                "type": "root",
                "children": ["DEMOGRAPHICS"]
            },

            # ===== LEVEL 1: DEMOGRAPHICS =====
            "DEMOGRAPHICS": {
                "name": "Demographics",
                "type": "data",
                "fields": ["age", "gender"],
                "children": ["CLINICAL_PRESENTATION"]
            },

            # ===== LEVEL 2: CLINICAL PRESENTATION =====
            "CLINICAL_PRESENTATION": {
                "name": "Clinical Presentation",
                "type": "data",
                "fields": [
                    "clinical_context",
                    "primary_diagnosis",
                    "complaints"
                ],
                "children": ["HISTORY"]
            },

            # ===== LEVEL 3-7: PATIENT HISTORY (Sequential) =====
            "HISTORY": {
                "name": "Patient History",
                "type": "data",
                "fields": [
                    "prior_history_of_cancer",
                    "cancer_history",
                    "first_degree_breast_cancer",
                    "smoking",
                    "smoking_note",
                    "alcohol",
                    "alcohol_units_per_week",
                    "drug_use",
                    "past_medical",
                    "past_surgical"
                ],
                "children": ["REPRODUCTIVE_HISTORY"]
            },

            "REPRODUCTIVE_HISTORY": {
                "name": "Reproductive History",
                "type": "data",
                "fields": [
                    "menopausal_status",
                    "gravida",
                    "para",
                    "age_at_menarche",
                    "age_at_first_pregnancy",
                    "oral_contraceptive_use",
                    "hrt_use"
                ],
                "children": ["FUNCTIONAL_STATUS"]
            },

            "FUNCTIONAL_STATUS": {
                "name": "Functional Status",
                "type": "data",
                "fields": [
                    "ecog",
                    "general_condition",
                    "code"
                ],
                "children": ["LATERALITY_DECISION"]
            },

            # ===== FIRST MAJOR BRANCHING POINT: LATERALITY =====
            "LATERALITY_DECISION": {
                "name": "Breast Cancer Laterality",
                "type": "decision",
                "decision_field": "laterality",
                "branches": {
                    "Left": "LEFT_PATHWAY",
                    "Right": "RIGHT_PATHWAY",
                    "Bilateral": "BILATERAL_PATHWAY"
                }
            },

            # ===== LEFT BREAST PATHWAY =====
            "LEFT_PATHWAY": {
                "name": "Left Breast Imaging",
                "type": "data",
                "fields": [
                    "birads",
                    "abnormal_ipsilateral_mammogram"
                ],
                "children": ["LEFT_DIAGNOSIS"]
            },

            "LEFT_DIAGNOSIS": {
                "name": "Diagnosis - Left",
                "type": "data",
                "fields": [
                    "diagnosis_made_by",
                    "diagnosis_method"
                ],
                "children": ["MALIGNANCY_DECISION"]
            },

            # ===== MALIGNANCY BRANCHING =====
            "MALIGNANCY_DECISION": {
                "name": "Malignancy Assessment",
                "type": "decision",
                "decision_field": "malignant_disease",
                "branches": {
                    "Yes": "MALIGNANT_PATHWAY",
                    "No": "BENIGN_PATHWAY"
                }
            },

            "MALIGNANT_PATHWAY": {
                "name": "Malignant Disease Details",
                "type": "data",
                "fields": [
                    "malignant_disease",
                    "histology",
                    "tumor_site",
                    "pathological_tumor_site",
                    "pathological_tumor_site_2",
                    "primary_site",
                    "location"
                ],
                "children": ["FOCALITY_DECISION"]
            },

            "BENIGN_PATHWAY": {
                "name": "Benign Disease Management",
                "type": "data",
                "fields": ["note"],
                "children": ["END"]
            },

            # ===== FOCALITY BRANCHING =====
            "FOCALITY_DECISION": {
                "name": "Tumor Focality",
                "type": "decision",
                "decision_field": "focality",
                "branches": {
                    "Unifocal": "UNIFOCAL_PATHWAY",
                    "Multifocal": "MULTIFOCAL_PATHWAY",
                    "Multicentric": "MULTICENTRIC_PATHWAY"
                }
            },

            "UNIFOCAL_PATHWAY": {
                "name": "Unifocal Tumor",
                "type": "data",
                "fields": [],
                "children": ["GRADE_DECISION"]
            },

            "MULTIFOCAL_PATHWAY": {
                "name": "Multifocal Tumor",
                "type": "data",
                "fields": ["additional_tumors"],
                "children": ["GRADE_DECISION"]
            },

            "MULTICENTRIC_PATHWAY": {
                "name": "Multicentric Tumor",
                "type": "data",
                "fields": ["additional_tumors"],
                "children": ["GRADE_DECISION"]
            },

            # ===== GRADE BRANCHING =====
            "GRADE_DECISION": {
                "name": "Cancer Grade",
                "type": "decision",
                "decision_field": "cancer_grade",
                "branches": {
                    "Grade I": "GRADE_1_PATHWAY",
                    "Grade II": "GRADE_2_PATHWAY",
                    "Grade III": "GRADE_3_PATHWAY",
                    "I": "GRADE_1_PATHWAY",
                    "II": "GRADE_2_PATHWAY",
                    "III": "GRADE_3_PATHWAY"
                }
            },

            "GRADE_1_PATHWAY": {
                "name": "Grade I Cancer",
                "type": "data",
                "fields": ["grade"],
                "children": ["MRBS_DECISION"]
            },

            "GRADE_2_PATHWAY": {
                "name": "Grade II Cancer",
                "type": "data",
                "fields": ["grade"],
                "children": ["MRBS_DECISION"]
            },

            "GRADE_3_PATHWAY": {
                "name": "Grade III Cancer",
                "type": "data",
                "fields": ["grade"],
                "children": ["MRBS_DECISION"]
            },

            # ===== MRBS BRANCHING =====
            "MRBS_DECISION": {
                "name": "Modified Bloom Richardson Score",
                "type": "decision",
                "decision_field": "modified_bloom_richardson_score",
                "branches": {
                    "Low": "MRBS_LOW_PATHWAY",
                    "Intermediate": "MRBS_INT_PATHWAY",
                    "High": "MRBS_HIGH_PATHWAY"
                }
            },

            "MRBS_LOW_PATHWAY": {
                "name": "MRBS Low Risk",
                "type": "data",
                "fields": ["mrbs"],
                "children": ["DCIS_DECISION"]
            },

            "MRBS_INT_PATHWAY": {
                "name": "MRBS Intermediate Risk",
                "type": "data",
                "fields": ["mrbs"],
                "children": ["DCIS_DECISION"]
            },

            "MRBS_HIGH_PATHWAY": {
                "name": "MRBS High Risk",
                "type": "data",
                "fields": ["mrbs"],
                "children": ["DCIS_DECISION"]
            },

            # ===== DCIS BRANCHING =====
            "DCIS_DECISION": {
                "name": "Ductal Carcinoma In Situ",
                "type": "decision",
                "decision_field": "dcis_present",
                "branches": {
                    "Yes": "DCIS_PRESENT_PATHWAY",
                    "No": "DCIS_ABSENT_PATHWAY",
                    "Present": "DCIS_PRESENT_PATHWAY",
                    "Absent": "DCIS_ABSENT_PATHWAY",
                    "true": "DCIS_PRESENT_PATHWAY",
                    "false": "DCIS_ABSENT_PATHWAY"
                }
            },

            "DCIS_PRESENT_PATHWAY": {
                "name": "DCIS Present",
                "type": "data",
                "fields": [
                    "dcis_description",
                    "necrosis_present",
                    "microcalcification",
                    "microcalcification_present"
                ],
                "children": ["LCIS_DECISION"]
            },

            "DCIS_ABSENT_PATHWAY": {
                "name": "DCIS Absent",
                "type": "data",
                "fields": [],
                "children": ["LCIS_DECISION"]
            },

            # ===== LCIS BRANCHING =====
            "LCIS_DECISION": {
                "name": "Lobular Carcinoma In Situ",
                "type": "decision",
                "decision_field": "lcis_present",
                "branches": {
                    "Yes": "LCIS_PRESENT_PATHWAY",
                    "No": "LCIS_ABSENT_PATHWAY",
                    "Present": "LCIS_PRESENT_PATHWAY",
                    "Absent": "LCIS_ABSENT_PATHWAY",
                    "true": "LCIS_PRESENT_PATHWAY",
                    "false": "LCIS_ABSENT_PATHWAY"
                }
            },

            "LCIS_PRESENT_PATHWAY": {
                "name": "LCIS Present",
                "type": "data",
                "fields": [],
                "children": ["ER_DECISION"]
            },

            "LCIS_ABSENT_PATHWAY": {
                "name": "LCIS Absent",
                "type": "data",
                "fields": [],
                "children": ["ER_DECISION"]
            },

            # ===== ER STATUS BRANCHING =====
            "ER_DECISION": {
                "name": "Estrogen Receptor Status",
                "type": "decision",
                "decision_field": "er",
                "branches": {
                    "Positive": "ER_POSITIVE_PATHWAY",
                    "Negative": "ER_NEGATIVE_PATHWAY"
                }
            },

            "ER_POSITIVE_PATHWAY": {
                "name": "ER Positive",
                "type": "data",
                "fields": ["er"],
                "children": ["PR_DECISION_ER_POS"]
            },

            "ER_NEGATIVE_PATHWAY": {
                "name": "ER Negative",
                "type": "data",
                "fields": ["er"],
                "children": ["PR_DECISION_ER_NEG"]
            },

            # ===== PR STATUS BRANCHING (ER Positive) =====
            "PR_DECISION_ER_POS": {
                "name": "Progesterone Receptor Status (ER+)",
                "type": "decision",
                "decision_field": "pr",
                "branches": {
                    "Positive": "ER_POS_PR_POS_PATHWAY",
                    "Negative": "ER_POS_PR_NEG_PATHWAY"
                }
            },

            "ER_POS_PR_POS_PATHWAY": {
                "name": "ER+ PR+",
                "type": "data",
                "fields": ["pr"],
                "children": ["HER2_DECISION_ER_POS_PR_POS"]
            },

            "ER_POS_PR_NEG_PATHWAY": {
                "name": "ER+ PR-",
                "type": "data",
                "fields": ["pr"],
                "children": ["HER2_DECISION_ER_POS_PR_NEG"]
            },

            # ===== PR STATUS BRANCHING (ER Negative) =====
            "PR_DECISION_ER_NEG": {
                "name": "Progesterone Receptor Status (ER-)",
                "type": "decision",
                "decision_field": "pr",
                "branches": {
                    "Positive": "ER_NEG_PR_POS_PATHWAY",
                    "Negative": "ER_NEG_PR_NEG_PATHWAY"
                }
            },

            "ER_NEG_PR_POS_PATHWAY": {
                "name": "ER- PR+",
                "type": "data",
                "fields": ["pr"],
                "children": ["HER2_DECISION_ER_NEG_PR_POS"]
            },

            "ER_NEG_PR_NEG_PATHWAY": {
                "name": "ER- PR- (Triple Negative)",
                "type": "data",
                "fields": ["pr"],
                "children": ["HER2_DECISION_ER_NEG_PR_NEG"]
            },

            # ===== HER2 BRANCHING (ER+ PR+) =====
            "HER2_DECISION_ER_POS_PR_POS": {
                "name": "HER2 Status (ER+ PR+)",
                "type": "decision",
                "decision_field": "her2",
                "branches": {
                    "Positive": "HER2_POS_ER_POS_PR_POS",
                    "Negative": "HER2_NEG_ER_POS_PR_POS",
                    "Equivocal": "HER2_EQU_ER_POS_PR_POS"
                }
            },

            "HER2_POS_ER_POS_PR_POS": {
                "name": "ER+ PR+ HER2+",
                "type": "data",
                "fields": ["her2", "her2_neu_average_copy_number"],
                "children": ["PROLIFERATION"]
            },

            "HER2_NEG_ER_POS_PR_POS": {
                "name": "ER+ PR+ HER2-",
                "type": "data",
                "fields": ["her2", "her2_neu_average_copy_number"],
                "children": ["PROLIFERATION"]
            },

            "HER2_EQU_ER_POS_PR_POS": {
                "name": "ER+ PR+ HER2 Equivocal",
                "type": "data",
                "fields": ["her2", "her2_neu_average_copy_number"],
                "children": ["PROLIFERATION"]
            },

            # ===== HER2 BRANCHING (ER+ PR-) =====
            "HER2_DECISION_ER_POS_PR_NEG": {
                "name": "HER2 Status (ER+ PR-)",
                "type": "decision",
                "decision_field": "her2",
                "branches": {
                    "Positive": "HER2_POS_ER_POS_PR_NEG",
                    "Negative": "HER2_NEG_ER_POS_PR_NEG",
                    "Equivocal": "HER2_EQU_ER_POS_PR_NEG"
                }
            },

            "HER2_POS_ER_POS_PR_NEG": {
                "name": "ER+ PR- HER2+",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            "HER2_NEG_ER_POS_PR_NEG": {
                "name": "ER+ PR- HER2-",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            "HER2_EQU_ER_POS_PR_NEG": {
                "name": "ER+ PR- HER2 Equivocal",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            # ===== HER2 BRANCHING (ER- PR+) =====
            "HER2_DECISION_ER_NEG_PR_POS": {
                "name": "HER2 Status (ER- PR+)",
                "type": "decision",
                "decision_field": "her2",
                "branches": {
                    "Positive": "HER2_POS_ER_NEG_PR_POS",
                    "Negative": "HER2_NEG_ER_NEG_PR_POS",
                    "Equivocal": "HER2_EQU_ER_NEG_PR_POS"
                }
            },

            "HER2_POS_ER_NEG_PR_POS": {
                "name": "ER- PR+ HER2+",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            "HER2_NEG_ER_NEG_PR_POS": {
                "name": "ER- PR+ HER2-",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            "HER2_EQU_ER_NEG_PR_POS": {
                "name": "ER- PR+ HER2 Equivocal",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            # ===== HER2 BRANCHING (ER- PR-) Triple Negative =====
            "HER2_DECISION_ER_NEG_PR_NEG": {
                "name": "HER2 Status (ER- PR-)",
                "type": "decision",
                "decision_field": "her2",
                "branches": {
                    "Positive": "HER2_POS_ER_NEG_PR_NEG",
                    "Negative": "HER2_NEG_ER_NEG_PR_NEG",
                    "Equivocal": "HER2_EQU_ER_NEG_PR_NEG"
                }
            },

            "HER2_POS_ER_NEG_PR_NEG": {
                "name": "ER- PR- HER2+",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            "HER2_NEG_ER_NEG_PR_NEG": {
                "name": "ER- PR- HER2- (Triple Negative)",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            "HER2_EQU_ER_NEG_PR_NEG": {
                "name": "ER- PR- HER2 Equivocal",
                "type": "data",
                "fields": ["her2"],
                "children": ["PROLIFERATION"]
            },

            # ===== COMMON PATHWAYS (All merge here) =====
            "PROLIFERATION": {
                "name": "Proliferation Markers",
                "type": "data",
                "fields": [
                    "ki67_percentage",
                    "ihc_negative"
                ],
                "children": ["ONCOTYPE"]
            },

            "ONCOTYPE": {
                "name": "Oncotype DX",
                "type": "data",
                "fields": [
                    "oncotype_dx_score",
                    "oncotype_dx_risk",
                    "oncotype_dx_recurrence_risk_9yr_with_hormone_therapy_alone",
                    "oncotype_dx_chemotherapy_benefit_percentage",
                    "oncotype_dx_description"
                ],
                "children": ["TNM_STAGING"]
            },

            "TNM_STAGING": {
                "name": "TNM Staging",
                "type": "data",
                "fields": [
                    "clinical_tnm",
                    "pathological_tnm",
                    "pathological_prognostic_tnm_stage",
                    "pathological_prognostic_stage",
                    "t",
                    "n",
                    "m",
                    "stage"
                ],
                "children": ["GENETIC_TESTING"]
            },

            "GENETIC_TESTING": {
                "name": "Genetic Testing",
                "type": "data",
                "fields": [
                    "brca1",
                    "brca2",
                    "tp53",
                    "palb2",
                    "chek2",
                    "other_genes",
                    "panel_name"
                ],
                "children": ["LABORATORY"]
            },

            "LABORATORY": {
                "name": "Laboratory Tests",
                "type": "data",
                "fields": [
                    "cbc",
                    "chem_7",
                    "lft",
                    "rft",
                    "ef_percentage",
                    "hemoglobin"
                ],
                "children": ["TREATMENT_PLAN"]
            },

            "TREATMENT_PLAN": {
                "name": "Treatment Planning",
                "type": "data",
                "fields": [
                    "current_plan",
                    "clinical_note",
                    "oncology_note"
                ],
                "children": ["SURGERY"]
            },

            "SURGERY": {
                "name": "Surgical Management",
                "type": "data",
                "fields": [
                    "intent_timing",
                    "surgery_intent_timing",
                    "surgery_name",
                    "surgery_date"
                ],
                "children": ["SURGICAL_PATHOLOGY"]
            },

            "SURGICAL_PATHOLOGY": {
                "name": "Surgical Pathology",
                "type": "data",
                "fields": [
                    "pathological_tumor_size_cm",
                    "size_cm",
                    "dimensions_cm"
                ],
                "children": ["MARGINS"]
            },

            "MARGINS": {
                "name": "Surgical Margins",
                "type": "data",
                "fields": [
                    "final_margins_surgery",
                    "margins",
                    "margin_distance_mm"
                ],
                "children": ["LYMPH_NODES"]
            },

            "LYMPH_NODES": {
                "name": "Lymph Node Assessment",
                "type": "data",
                "fields": [
                    "number_of_pathological_left_sentinel_lymph_nodes_positive_resected",
                    "number_of_pathological_regional_lymph_nodes_positive",
                    "number_of_pathological_regional_lymph_nodes_resected",
                    "pathological_right_axillary_lymph_node_size_cm",
                    "pathological_right_axillary_lymph_nodes_positive",
                    "pathological_right_axillary_lymph_nodes_resected",
                    "pathological_right_axillary_sentinel_lymph_nodes_positive",
                    "pathological_right_axillary_sentinel_lymph_nodes_resected",
                    "pathological_regional_lymph_nodes_size_cm",
                    "lymph_nodes_positive",
                    "lymph_nodes_resected",
                    "lymph_node_location"
                ],
                "children": ["INVASION"]
            },

            "INVASION": {
                "name": "Invasion Assessment",
                "type": "data",
                "fields": [
                    "lvi",
                    "extranodal_extension"
                ],
                "children": ["TISSUE_INVOLVEMENT"]
            },

            "TISSUE_INVOLVEMENT": {
                "name": "Tissue Involvement",
                "type": "data",
                "fields": [
                    "skin_involvement",
                    "nipple_involvement",
                    "skeletal_muscle_involvement",
                    "muscle_involvement"
                ],
                "children": ["PATHOLOGY_NOTE"]
            },

            "PATHOLOGY_NOTE": {
                "name": "Pathology Notes",
                "type": "data",
                "fields": ["pathology_note"],
                "children": ["TREATMENT"]
            },

            "TREATMENT": {
                "name": "Treatment",
                "type": "data",
                "fields": [
                    "treatment_start_date",
                    "treatment_end_date",
                    "therapy_regimen"
                ],
                "children": ["FINAL_NOTES"]
            },

            "FINAL_NOTES": {
                "name": "Final Notes",
                "type": "data",
                "fields": [
                    "note",
                    "description",
                    "details"
                ],
                "children": ["END"]
            },

            # ===== RIGHT & BILATERAL PATHWAYS =====
            "RIGHT_PATHWAY": {
                "name": "Right Breast - mirrors Left pathway",
                "type": "data",
                "fields": ["birads"],
                "children": ["END"]
            },

            "BILATERAL_PATHWAY": {
                "name": "Bilateral - mirrors Left pathway",
                "type": "data",
                "fields": ["birads"],
                "children": ["END"]
            },

            "END": {
                "name": "Patient Record Complete",
                "type": "end",
                "fields": []
            }
        }

    def _define_field_mapping(self):
        """Map MongoDB field names to tree field names"""
        return {
            # Keep all existing mappings as-is
            "age": "age",
            "gender": "gender",
            "clinical_context": "clinical_context",
            "primary_diagnosis": "primary_diagnosis",
            "complaints": "complaints",
            "prior_history_of_cancer": "prior_history_of_cancer",
            "cancer_history": "cancer_history",
            "first_degree_breast_cancer": "first_degree_breast_cancer",
            "smoking": "smoking",
            "smoking_note": "smoking_note",
            "alcohol": "alcohol",
            "alcohol_units_per_week": "alcohol_units_per_week",
            "drug_use": "drug_use",
            "past_medical": "past_medical",
            "past_surgical": "past_surgical",
            "menopausal_status": "menopausal_status",
            "gravida": "gravida",
            "para": "para",
            "age_at_menarche": "age_at_menarche",
            "age_at_first_pregnancy": "age_at_first_pregnancy",
            "oral_contraceptive_use": "oral_contraceptive_use",
            "hrt_use": "hrt_use",
            "ecog": "ecog",
            "general_condition": "general_condition",
            "code": "code",
            "laterality": "laterality",
            "birads": "birads",
            "abnormal_ipsilateral_mammogram": "abnormal_ipsilateral_mammogram",
            "diagnosis_made_by": "diagnosis_made_by",
            "diagnosis_method": "diagnosis_method",
            "malignant_disease": "malignant_disease",
            "histology": "histology",
            "tumor_site": "tumor_site",
            "pathological_tumor_site": "pathological_tumor_site",
            "pathological_tumor_site_2": "pathological_tumor_site_2",
            "primary_site": "primary_site",
            "location": "location",
            "focality": "focality",
            "additional_tumors": "additional_tumors",
            "cancer_grade": "cancer_grade",
            "grade": "grade",
            "modified_bloom_richardson_score": "modified_bloom_richardson_score",
            "mrbs": "mrbs",
            "dcis_present": "dcis_present",
            "dcis_description": "dcis_description",
            "lcis_present": "lcis_present",
            "necrosis_present": "necrosis_present",
            "microcalcification": "microcalcification",
            "microcalcification_present": "microcalcification_present",
            "er": "er",
            "pr": "pr",
            "her2": "her2",
            "her2_neu_average_copy_number": "her2_neu_average_copy_number",
            "ki67_percentage": "ki67_percentage",
            "ihc_negative": "ihc_negative",
            "oncotype_dx_score": "oncotype_dx_score",
            "oncotype_dx_risk": "oncotype_dx_risk",
            "oncotype_dx_recurrence_risk_9yr_with_hormone_therapy_alone": "oncotype_dx_recurrence_risk_9yr_with_hormone_therapy_alone",
            "oncotype_dx_chemotherapy_benefit_percentage": "oncotype_dx_chemotherapy_benefit_percentage",
            "oncotype_dx_description": "oncotype_dx_description",
            "clinical_tnm": "clinical_tnm",
            "pathological_tnm": "pathological_tnm",
            "pathological_prognostic_tnm_stage": "pathological_prognostic_tnm_stage",
            "pathological_prognostic_stage": "pathological_prognostic_stage",
            "t": "t",
            "n": "n",
            "m": "m",
            "stage": "stage",
            "brca1": "brca1",
            "brca2": "brca2",
            "tp53": "tp53",
            "palb2": "palb2",
            "chek2": "chek2",
            "other_genes": "other_genes",
            "panel_name": "panel_name",
            "cbc": "cbc",
            "chem_7": "chem_7",
            "lft": "lft",
            "rft": "rft",
            "ef_percentage": "ef_percentage",
            "hemoglobin": "hemoglobin",
            "current_plan": "current_plan",
            "clinical_note": "clinical_note",
            "oncology_note": "oncology_note",
            "intent_timing": "intent_timing",
            "surgery_intent_timing": "surgery_intent_timing",
            "surgery_name": "surgery_name",
            "surgery_date": "surgery_date",
            "pathological_tumor_size_cm": "pathological_tumor_size_cm",
            "size_cm": "size_cm",
            "dimensions_cm": "dimensions_cm",
            "final_margins_surgery": "final_margins_surgery",
            "margins": "margins",
            "margin_distance_mm": "margin_distance_mm",
            "number_of_pathological_left_sentinel_lymph_nodes_positive_resected": "number_of_pathological_left_sentinel_lymph_nodes_positive_resected",
            "number_of_pathological_regional_lymph_nodes_positive": "number_of_pathological_regional_lymph_nodes_positive",
            "number_of_pathological_regional_lymph_nodes_resected": "number_of_pathological_regional_lymph_nodes_resected",
            "pathological_right_axillary_lymph_node_size_cm": "pathological_right_axillary_lymph_node_size_cm",
            "pathological_right_axillary_lymph_nodes_positive": "pathological_right_axillary_lymph_nodes_positive",
            "pathological_right_axillary_lymph_nodes_resected": "pathological_right_axillary_lymph_nodes_resected",
            "pathological_right_axillary_sentinel_lymph_nodes_positive": "pathological_right_axillary_sentinel_lymph_nodes_positive",
            "pathological_right_axillary_sentinel_lymph_nodes_resected": "pathological_right_axillary_sentinel_lymph_nodes_resected",
            "pathological_regional_lymph_nodes_size_cm": "pathological_regional_lymph_nodes_size_cm",
            "lymph_nodes_positive": "lymph_nodes_positive",
            "lymph_nodes_resected": "lymph_nodes_resected",
            "lymph_node_location": "lymph_node_location",
            "lvi": "lvi",
            "extranodal_extension": "extranodal_extension",
            "skin_involvement": "skin_involvement",
            "nipple_involvement": "nipple_involvement",
            "skeletal_muscle_involvement": "skeletal_muscle_involvement",
            "muscle_involvement": "muscle_involvement",
            "pathology_note": "pathology_note",
            "treatment_start_date": "treatment_start_date",
            "treatment_end_date": "treatment_end_date",
            "therapy_regimen": "therapy_regimen",
            "note": "note",
            "description": "description",
            "details": "details"
        }

    def build_tree(self, case_id, facts):
        """Build hierarchical tree for a patient"""
        # Create facts lookup
        facts_dict = {}
        for fact in facts:
            field_name = fact["field_name"]
            if field_name in self.field_mapping:
                mapped_name = self.field_mapping[field_name]
                facts_dict[mapped_name] = {
                    "value": fact["value"],
                    "category": fact["category"],
                    "original_field": field_name
                }

        # Build tree starting from ROOT
        tree = {
            "case_id": case_id,
            "created_at": datetime.now().isoformat(),
            "structure_type": "hierarchical_tree",
            "total_facts": len(facts),
            "root": self._build_node("ROOT", facts_dict, level=0, path=[])
        }

        return tree

    def _build_node(self, node_id, facts_dict, level, path):
        """Recursively build tree node"""
        if node_id not in self.tree_structure:
            return None

        node_def = self.tree_structure[node_id]

        node = {
            "id": node_id,
            "name": node_def["name"],
            "type": node_def["type"],
            "level": level,
            "path": path + [node_id],
            "facts": []
        }

        # Collect facts for this node
        if "fields" in node_def:
            for field in node_def["fields"]:
                if field in facts_dict:
                    node["facts"].append({
                        "field": field,
                        "value": facts_dict[field]["value"],
                        "category": facts_dict[field]["category"],
                        "original_field": facts_dict[field]["original_field"]
                    })

        # Handle decision branching
        if node_def["type"] == "decision":
            decision_field = node_def.get("decision_field")
            if decision_field in facts_dict:
                decision_value = str(facts_dict[decision_field]["value"])
                branches = node_def.get("branches", {})

                node["decision_field"] = decision_field
                node["decision_value"] = decision_value
                node["branches"] = {}

                # Create all possible branches
                for branch_name, next_node_id in branches.items():
                    is_taken = (decision_value == branch_name or
                                decision_value.lower() == branch_name.lower())

                    branch_node = None
                    if is_taken:
                        branch_node = self._build_node(
                            next_node_id,
                            facts_dict,
                            level + 1,
                            path + [node_id, f"branch:{branch_name}"]
                        )

                    node["branches"][branch_name] = {
                        "taken": is_taken,
                        "leads_to": next_node_id,
                        "node": branch_node
                    }

        # Handle sequential children
        elif "children" in node_def:
            node["children"] = []
            for child_id in node_def["children"]:
                child_node = self._build_node(
                    child_id,
                    facts_dict,
                    level + 1,
                    path + [node_id]
                )
                if child_node:
                    node["children"].append(child_node)

        return node


def main():
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017')
    db = client['navya_kb']
    collection = db['patient_atomic_facts']

    # Get all facts grouped by case_id
    pipeline = [
        {"$group": {
            "_id": "$case_id",
            "facts": {"$push": "$$ROOT"}
        }}
    ]

    patients = list(collection.aggregate(pipeline))

    print(f"\n{'='*70}")
    print(f"Building Hierarchical Tree Structure (like flow.png)")
    print(f"{'='*70}\n")

    tree_builder = PatientFactTree()
    all_trees = []

    for patient in patients:
        case_id = patient["_id"]
        facts = patient["facts"]

        tree = tree_builder.build_tree(case_id, facts)
        all_trees.append(tree)

        print(f"✓ Built tree for case_id: {case_id}")
        print(f"  - Total facts: {len(facts)}")
        print(f"  - Structure: Hierarchical with branching")

    # Save trees
    output_file = "fact_trees_hierarchical.json"
    with open(output_file, 'w') as f:
        json.dump(all_trees, f, indent=2)

    print(f"\n{'='*70}")
    print(f"SUMMARY")
    print(f"{'='*70}")
    print(f"✓ Created {len(all_trees)} patient trees")
    print(f"✓ Saved to: {output_file}")
    print(f"✓ Structure: Hierarchical tree with decision branches")
    print(f"✓ Format: Matches flow.png structure")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
