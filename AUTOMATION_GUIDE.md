# NAV Classification Tree Automation Guide

This guide explains how to use the automated scripts to create classification tree content for any NAV class following the `PROMPT_CREATE_CLASSIFICATION_TREE.md` workflow.

## Quick Start

### Create Content for a New NAV Class

```bash
# Using the bash wrapper (recommended)
./create_class.sh NAV_1

# Or directly with Python
python3 create_nav_class.py NAV_1
```

This will automatically:
1. ✅ Create folder structure (`class_content/nav_1/`)
2. ✅ Extract patient case IDs from `caseid_classes.json`
3. ✅ Fetch atomic facts from MongoDB
4. ✅ Analyze patterns and identify entry criteria
5. ✅ Generate analysis scripts
6. ✅ Create verification script
7. ✅ Generate README

## What You Get

After running the script, you'll have this folder structure:

```
class_content/nav_1/
├── nav_1.json                              # Patient data from MongoDB
├── nav_1_pattern_analysis.json             # Pattern analysis results
├── nav_1_tree_coverage_report.txt          # Coverage verification
├── README.md                                # Class-specific documentation
└── scripts/
    ├── extract_nav_1_patients.py           # Data extraction script
    ├── analyze_nav_1_pattern.py            # Pattern analysis script
    └── verify_nav_1_tree_coverage.py       # Tree verification script
```

## Usage Examples

### 1. Create Complete Content for NAV_1

```bash
./create_class.sh NAV_1
```

### 2. Force Overwrite Existing Content

```bash
./create_class.sh NAV_9 --force
```

### 3. Show Help

```bash
./create_class.sh --help
```

### 4. Run Specific Steps Only

```bash
# Only extract and analyze (skip verification)
python3 create_nav_class.py NAV_15 --steps extract,analyze
```

## Workflow Steps

### Automated Steps (Done by Script)

1. **Step 0: Create Folder Structure**
   - Creates `class_content/nav_XX/` directory
   - Creates `scripts/` subdirectory

2. **Step 1: Identify Target Class**
   - Reads `src/data/caseid_classes.json`
   - Extracts case IDs for the specified NAV class

3. **Step 2: Fetch Patient Data**
   - Creates extraction script
   - Connects to MongoDB
   - Fetches all atomic facts (excludes notes/descriptions)
   - Saves to `nav_XX.json`

4. **Step 3: Analyze Patterns**
   - Creates analysis script
   - Identifies 100% common characteristics (entry criteria)
   - Identifies branching decision points
   - Calculates pathway complexity
   - Saves to `nav_XX_pattern_analysis.json`

5. **Step 4: Create Verification Script**
   - Generates coverage verification script
   - Ready to verify tree after manual creation

6. **Step 5: Generate Documentation**
   - Creates README with overview and instructions

### Manual Steps (You Need to Do)

After the automated steps, you need to:

1. **Review Pattern Analysis**
   ```bash
   cd class_content/nav_1
   cat nav_1_pattern_analysis.json | jq .entry_criteria
   ```

2. **Create Branching Tree**
   - Create `nav_1_branching_tree.md` with Mermaid diagram
   - Follow the structure from existing examples (nav_23, nav_15)
   - Include ALL atomic fact fields identified in pattern analysis

3. **Update Verification Script**
   - Open `scripts/verify_nav_1_tree_coverage.py`
   - Add all fields from your tree to `FIELDS_IN_TREE` set

   ```python
   FIELDS_IN_TREE = {
       'age', 'gender', 'menopausal_status',
       'er', 'pr', 'her2', 'ki67_percentage',
       # ... add all your fields
   }
   ```

4. **Verify Coverage**
   ```bash
   python scripts/verify_nav_1_tree_coverage.py
   ```

   Target: **100% COVERAGE**

5. **Iterate Until Complete**
   - Add missing fields to tree
   - Update `FIELDS_IN_TREE`
   - Re-run verification
   - Repeat until 100% coverage

## Command Reference

### Main Script Options

```bash
python3 create_nav_class.py [OPTIONS] NAV_CLASS

Arguments:
  NAV_CLASS         NAV classification (e.g., NAV_1, NAV_9, NAV_15)

Options:
  --force           Force overwrite existing content
  --steps STEPS     Comma-separated steps: extract,analyze,verify
                    Default: all
  --help            Show help message
```

### Environment Setup

The script automatically:
- Checks for MongoDB connection
- Verifies `caseid_classes.json` exists
- Activates virtual environment (if using bash wrapper)

### Prerequisites

1. **MongoDB Running**
   ```bash
   # Check if MongoDB is running
   mongosh --eval "db.adminCommand('ping')"
   ```

2. **Python Dependencies**
   ```bash
   pip install pymongo
   ```

3. **Data Files**
   - `src/data/caseid_classes.json` must exist

## Examples for Different NAV Classes

### NAV_1 (Example: Primary Breast Cancer)

```bash
# Create all content
./create_class.sh NAV_1

# Review analysis
cd class_content/nav_1
python scripts/analyze_nav_1_pattern.py

# After creating tree manually
python scripts/verify_nav_1_tree_coverage.py
```

### NAV_9 (Re-create with Force)

```bash
# Force overwrite existing content
./create_class.sh NAV_9 --force
```

### NAV_15 (Heterogeneous Biomarker)

```bash
# Create content
./create_class.sh NAV_15

# Check pattern
cat class_content/nav_15/nav_15_pattern_analysis.json | jq .entry_criteria
```

### NAV_23 (ER+/PR+/HER2- IDC)

```bash
# Reference implementation already exists
cat class_content/nav_23/nav_23_pattern_summary.md
```

## Pattern Analysis Output

The pattern analysis identifies:

### 1. Entry Criteria (100% Common Fields with Same Value)

```json
{
  "entry_criteria": {
    "gender": {
      "coverage": 100.0,
      "unique_values": 1,
      "value": "Female",
      "type": "ENTRY_CRITERION"
    }
  }
}
```

### 2. Branching Points (Multiple Values)

```json
{
  "branching_fields": {
    "laterality": {
      "coverage": 100.0,
      "unique_values": 3,
      "values": {
        "Left": 3,
        "Right": 3,
        "Bilateral": 1
      }
    }
  }
}
```

### 3. Field Coverage Statistics

Shows which fields appear in what percentage of patients.

## Tree Creation Guidelines

When creating `nav_XX_branching_tree.md`:

1. **Use Entry Criteria as Pre-Filter**
   - Document all 100% common fields at the top
   - These define who enters this classification

2. **Order Fields by Clinical Workflow**
   ```
   Demographics → History → Clinical → Pathology →
   Biomarkers → TNM → Genetics → Treatment
   ```

3. **Individual Field Nodes**
   - ❌ WRONG: `[Biomarkers: ER+/PR+/HER2-]`
   - ✅ CORRECT: Separate nodes for `er`, `pr`, `her2`

4. **Full Pathway Expansion**
   - Each decision point branches completely
   - No truncation or "continue similar pattern"

5. **Mermaid Syntax**
   ```mermaid
   graph TB
       START([NAV_1: Entry Criteria])
       START --> FIELD1{Decision Point}
       FIELD1 -->|Value1| BRANCH1[Branch 1]
       FIELD1 -->|Value2| BRANCH2[Branch 2]
   ```

## Verification Process

### Initial Run (Before Tree Creation)

```bash
$ python scripts/verify_nav_1_tree_coverage.py

Found 10 NAV_1 patients
Fetched 543 facts

Coverage: 0/87 = 0.0%

❌ Missing 87 fields:
  - age
  - gender
  - menopausal_status
  ...
```

### After Tree Creation

```bash
$ python scripts/verify_nav_1_tree_coverage.py

Found 10 NAV_1 patients
Fetched 543 facts

Coverage: 87/87 = 100.0%

🎉 100% COVERAGE!
```

## Troubleshooting

### MongoDB Connection Failed

```bash
# Check if MongoDB is running
sudo systemctl status mongodb

# Or
mongosh
```

### No Patients Found

```bash
# Verify case IDs exist in caseid_classes.json
grep "NAV_1" src/data/caseid_classes.json
```

### Missing Fields Error

```bash
# Check which fields are in MongoDB but not in tree
python scripts/verify_nav_1_tree_coverage.py

# Review the missing fields list
cat nav_1_tree_coverage_report.txt
```

### Import Error: pymongo

```bash
# Install pymongo
pip install pymongo

# Or with virtual environment
source .venv/bin/activate
pip install pymongo
```

## Advanced Usage

### Extract Data Only

```bash
python3 create_nav_class.py NAV_1 --steps extract
```

### Analyze Existing Data

```bash
cd class_content/nav_1
python scripts/analyze_nav_1_pattern.py
```

### Re-verify After Tree Updates

```bash
cd class_content/nav_1
python scripts/verify_nav_1_tree_coverage.py
```

### Check Multiple Classes

```bash
for nav in NAV_1 NAV_9 NAV_15; do
    echo "Creating $nav..."
    ./create_class.sh $nav
done
```

## File Locations

```
class_problem/                              # Project root
├── create_nav_class.py                     # Main automation script
├── create_class.sh                         # Bash wrapper
├── AUTOMATION_GUIDE.md                     # This file
├── PROMPT_CREATE_CLASSIFICATION_TREE.md    # Detailed methodology
├── src/
│   └── data/
│       └── caseid_classes.json             # Case ID mappings
└── class_content/                          # Generated content
    ├── nav_1/
    ├── nav_9/
    ├── nav_15/
    ├── nav_23/                             # Reference implementation
    └── nav_31/
```

## Tips & Best Practices

1. **Always Review Pattern Analysis First**
   - Understand entry criteria before creating tree
   - Identify primary branching points
   - Note field coverage percentages

2. **Use Existing Trees as Templates**
   - `nav_23/` is a complete reference implementation
   - `nav_15/` shows heterogeneous biomarker handling
   - Copy structure and adapt to your class

3. **Incremental Tree Building**
   - Start with entry criteria and demographics
   - Add primary branches (laterality, grade, stage)
   - Expand biomarkers, pathology, genetics
   - Verify coverage frequently

4. **Maintain Consistent Naming**
   - Use pathway naming: `L_G2_IA_T` (Left, Grade 2, Stage IA, DCIS True)
   - Prefix field nodes: `ER_L_G2_IA_T`

5. **Document Decisions**
   - Add comments in tree explaining branch logic
   - Document edge cases
   - Note any fields intentionally excluded

## Next Steps After Automation

1. ✅ Run automation script
2. 📖 Review `nav_XX_pattern_analysis.json`
3. 🌳 Create `nav_XX_branching_tree.md` with Mermaid
4. 🔧 Update `FIELDS_IN_TREE` in verification script
5. ✔️ Verify coverage (target: 100%)
6. 📝 Document any special cases in README

## Reference Documentation

- **Detailed Methodology**: `PROMPT_CREATE_CLASSIFICATION_TREE.md`
- **Example Trees**:
  - `class_content/nav_23/nav_23_branching_tree.md` (complete example)
  - `class_content/nav_15/nav_15_branching_tree.md` (heterogeneous)
- **Pattern Analysis**: `class_content/nav_XX/nav_XX_pattern_analysis.json`

## Support

For issues or questions:
1. Check `PROMPT_CREATE_CLASSIFICATION_TREE.md` for detailed instructions
2. Review existing implementations in `class_content/nav_23/`
3. Verify MongoDB connection and data availability
4. Check that all prerequisites are installed

---

**Generated by NAV Classification Tree Automation System**
