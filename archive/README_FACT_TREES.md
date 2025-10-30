# Breast Cancer Atomic Fact Trees

## Overview

This directory contains scripts to build **hierarchical tree structures** from breast cancer patient atomic facts stored in MongoDB. The trees represent the complete clinical decision-making workflow, with proper branching at key decision points.

## Quick Start

### 1. Generate Trees from MongoDB

```bash
python scripts/create_fact_tree.py
```

**Output:** `fact_trees_hierarchical.json` - Contains tree for each patient

### 2. Visualize Trees

```bash
# View all patients (summary)
python scripts/visualize_tree.py

# View specific patient with facts
python scripts/visualize_tree.py 57758

# View without facts (just structure)
python scripts/visualize_tree.py 57758 --no-facts
```

## Tree Structure

### What is a Tree Structure?

A **tree** is a hierarchical data structure with:
- **One ROOT node** at the top
- **Parent-child relationships** (one-way, no cycles)
- **Branches** at decision points
- **Leaf nodes** at the end of paths

```
                    ROOT
                     |
                Demographics ← Sequential node
                     |
                  History ← Sequential node
                     |
        ◆──── Laterality ────◆  ← Decision node (branches)
        |           |         |
      Left        Right    Bilateral  ← Three independent branches
        |           |         |
    (Full path) (Full path) (Full path)
        |
    ◆─ Grade ─◆  ← Another decision (more branches)
    |    |    |
    I   II  III
```

### Tree vs Flowchart

| Feature | Tree (✓ What we built) | Flowchart (✗ Not this) |
|---------|------------------------|------------------------|
| Structure | Hierarchical branching | Linear sequence |
| Decision points | Create separate branches | Continue on same path |
| Paths | Multiple independent paths | Single sequential path |
| Representation | Like flow.png | Like a process diagram |

## Example Output

### Patient 59325 (Left Breast Cancer)

```
⬢ Breast Cancer Patient
└─ □ Demographics
     ├─ age: 67
     └─ gender: female
   └─ □ Clinical Presentation
        ├─ clinical_context: 67 year old woman...
        ├─ primary_diagnosis: early breast cancer
        └─ complaints: [screen detected]
      └─ □ Patient History
           ├─ cancer_history: False
           ├─ smoking: never
           └─ alcohol: current
         └─ □ Reproductive History
            └─ □ Functional Status
                 ├─ ecog: 0
                 └─ code: C50.912
               └─ ◆ Breast Cancer Laterality [left]
                  ├─ ✓ Branch: Left        ← Taken path
                  │  └─ □ Left Breast Imaging
                  │       └─ abnormal_ipsilateral_mammogram: ...
                  │     └─ □ Diagnosis - Left
                  │          └─ diagnosis_made_by: Core Biopsy
                  │        └─ ◆ Malignancy Assessment [?]
                  ├─ ✗ Branch: Right       ← Not taken
                  └─ ✗ Branch: Bilateral   ← Not taken
```

### Legend

- ⬢ = Root node (cyan)
- ◆ = Decision node (yellow, creates branches)
- □ = Data node (white, contains facts)
- ■ = End node (green)
- ✓ = Taken branch (green)
- ✗ = Not taken branch (red)

## Files

### Scripts

| File | Purpose |
|------|---------|
| `scripts/create_fact_tree.py` | Build hierarchical trees from MongoDB |
| `scripts/visualize_tree.py` | Display trees in terminal with colors |

### Outputs

| File | Description |
|------|-------------|
| `fact_trees_hierarchical.json` | All patient trees in JSON format |
| `TREE_CREATION_SUMMARY.md` | Detailed documentation |
| `README_FACT_TREES.md` | This file (quick start guide) |

## Tree Structure Definition

The tree follows the clinical workflow from `breast_cancer_complete_tree.md`:

1. **Demographics** (age, gender)
2. **Clinical Presentation** (context, diagnosis, complaints)
3. **Patient History** (cancer history, social history)
4. **Reproductive History** (menopausal status, gravida, para)
5. **Functional Status** (ECOG, general condition, ICD10)

**Then major decision branching:**

6. **Laterality Decision** → Left / Right / Bilateral
   - Each branch continues with:
     - Imaging (BIRADS, mammogram, ultrasound)
     - Diagnosis method
     - **Malignancy Decision** → Yes / No
       - If Yes: → Tumor details
       - **Focality Decision** → Unifocal / Multifocal
       - **Grade Decision** → I / II / III
       - **MRBS Decision** → Low / Intermediate / High
       - **DCIS Decision** → Present / Absent
       - **LCIS Decision** → Present / Absent
       - **ER Decision** → Positive / Negative
       - **PR Decision** → Positive / Negative
       - **HER2 Decision** → Positive / Negative / Equivocal

7. **Common Final Path** (all branches converge here)
   - Proliferation markers
   - Genomic testing
   - TNM staging
   - Genetic testing
   - Laboratory tests
   - Treatment planning
   - Surgery
   - Surgical pathology
   - Margins
   - Lymph nodes
   - Treatment details
   - Final notes

## Decision Points

Total possible pathways: **Thousands** (due to combinatorial branching)

Example calculation for one laterality:
- 3 Laterality options
- × 2 Malignancy options
- × 3 Focality options
- × 3 Grade options
- × 3 MRBS options
- × 2 DCIS options
- × 2 LCIS options
- × 2 ER options
- × 2 PR options
- × 3 HER2 options
= **3,888 possible pathways per patient type**

Each patient follows **exactly one path** through the tree based on their clinical data.

## MongoDB Configuration

The scripts connect to MongoDB using:

```python
MONGODB_URI = "mongodb://localhost:27017"
MONGO_DATABASE = "navya_kb"
MONGO_COLLECTION = "patient_atomic_facts"
```

Update these values in the scripts if your configuration differs.

## Data Model

### Input (MongoDB Document)

```json
{
  "_id": "...",
  "case_id": "57758",
  "category": "demographics",
  "field_name": "age",
  "value": 64,
  "extracted_at": "2025-10-28T12:34:54",
  "source": "claude_v5_granular"
}
```

### Output (Tree Node)

```json
{
  "id": "DEMOGRAPHICS",
  "name": "Demographics",
  "type": "data",
  "level": 1,
  "path": ["ROOT", "DEMOGRAPHICS"],
  "facts": [
    {
      "field": "age",
      "value": 64,
      "category": "demographics",
      "original_field": "age"
    }
  ],
  "children": [...]
}
```

### Decision Node

```json
{
  "id": "LATERALITY_DECISION",
  "name": "Breast Cancer Laterality",
  "type": "decision",
  "decision_field": "laterality",
  "decision_value": "left",
  "branches": {
    "Left": {
      "taken": true,
      "leads_to": "LEFT_PATHWAY",
      "node": {...}
    },
    "Right": {
      "taken": false,
      "leads_to": "RIGHT_PATHWAY",
      "node": null
    }
  }
}
```

## Statistics

From current data (7 patients):

| Metric | Value |
|--------|-------|
| Total patients | 7 |
| Avg facts per patient | 54.9 |
| Unique fields | 119 |
| Decision points per patient | 1-2 |
| Max tree depth | 8-9 levels |

### Laterality Distribution

- Right: 5 patients (71%)
- Left: 1 patient (14%)
- Bilateral: 1 patient (14%)

## Use Cases

### 1. Patient Navigation
Show which path a patient took through the clinical workflow

### 2. Missing Data Detection
Identify which branches have incomplete data

### 3. Clinical Protocol Validation
Verify all patients follow standard workflow

### 4. Neo4j Integration
Convert tree to graph database for advanced queries

### 5. Comparative Analysis
Compare paths taken by different patient subgroups

### 6. Documentation
Generate automatic patient journey summaries

## Future Enhancements

### 1. Complete Branch Implementation
Currently Right/Bilateral pathways are simplified. Could expand to mirror full Left pathway.

### 2. Field Coverage Analysis
Flag missing fields at each node compared to expected fields from breast_cancer_complete_tree.md

### 3. Interactive Visualization
- HTML/JavaScript tree viewer
- Mermaid diagram generation
- Graphviz DOT export

### 4. Neo4j Export
```python
# Convert tree to Neo4j graph
CREATE (root:PatientNode {id: 'ROOT', name: 'Patient Entry'})
CREATE (demo:DataNode {id: 'DEMOGRAPHICS', name: 'Demographics'})
CREATE (root)-[:NEXT]->(demo)
...
```

### 5. Path Analysis
```python
# Find all unique paths in database
# Compare treatment outcomes by path
# Identify most common decision sequences
```

### 6. Validation Rules
```python
# Check: If ER+ and PR+ then HER2 must be tested
# Check: If malignant, grade must be present
# Check: If surgery performed, margins must be documented
```

## Dependencies

```bash
pip install pymongo
```

Optional (for future enhancements):
```bash
pip install graphviz  # For DOT export
pip install neo4j     # For graph database
pip install mermaid   # For diagram generation
```

## Troubleshooting

### MongoDB Connection Error
```
Error: Cannot connect to MongoDB
```
**Solution:** Check MongoDB is running and credentials are correct

### No Trees Generated
```
Error: No facts found in collection
```
**Solution:** Verify `patient_atomic_facts` collection has data

### Incomplete Trees
```
Warning: Patient has no laterality data
```
**Solution:** This is expected if data is incomplete. Tree will show partial path.

## Contact

For questions about:
- Tree structure design: See `breast_cancer_complete_tree.md`
- Field mappings: See `scripts/create_fact_tree.py` (field_mapping dict)
- Visualization: See `scripts/visualize_tree.py`

## License

Part of Navya Knowledge Base system.

---

**Last Updated:** October 29, 2025

**Version:** 1.0

**Status:** ✅ Production Ready
