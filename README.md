# NAV Classification Tree Project

Automated system for creating production-ready patient classification trees for Navya's NAV classification system.

## Overview

This project provides tools to automatically generate comprehensive branching decision trees for patient classification based on atomic facts from MongoDB. Each tree represents a complete patient routing schema for a specific NAV classification class.

## Quick Start

### Create Classification Tree for Any NAV Class

```bash
./create_class.sh NAV_1
```

This single command:
- ✅ Creates folder structure
- ✅ Extracts patient data from MongoDB
- ✅ Analyzes patterns and identifies entry criteria
- ✅ Generates all necessary scripts
- ✅ Creates documentation

**Time**: ~30 seconds for automation, ~1 hour total including manual tree creation.

## Project Structure

```
class_problem/
├── create_nav_class.py                 # Main automation script
├── create_class.sh                     # Bash wrapper
├── QUICK_START.md                      # Quick reference guide
├── AUTOMATION_GUIDE.md                 # Detailed automation docs
├── PROMPT_CREATE_CLASSIFICATION_TREE.md # Methodology reference
│
├── src/
│   └── data/
│       └── caseid_classes.json         # Case ID to NAV class mappings
│
└── class_content/                      # Generated classification trees
    ├── nav_1/
    ├── nav_3/
    ├── nav_9/
    ├── nav_15/
    ├── nav_23/                         # ← Reference implementation
    └── nav_31/
```

## Documentation

| Document | Purpose | Audience |
|----------|---------|----------|
| **QUICK_START.md** | Get started in 5 minutes | Everyone |
| **AUTOMATION_GUIDE.md** | Complete automation reference | Developers |
| **PROMPT_CREATE_CLASSIFICATION_TREE.md** | Detailed methodology | Tree creators |
| **class_content/nav_XX/README.md** | Class-specific docs | Class developers |

## Features

### 🤖 Fully Automated

- **Data Extraction**: Fetches patient data from MongoDB
- **Pattern Analysis**: Identifies entry criteria and branching points
- **Script Generation**: Creates extraction, analysis, and verification scripts
- **Documentation**: Auto-generates README and reports

### 🎯 Production-Ready

- **100% Field Coverage**: Verifies all atomic facts are included
- **Clinical Workflow**: Follows diagnostic → treatment order
- **Mermaid Diagrams**: Visual tree representation
- **Verification Tools**: Ensures completeness

### 📊 Pattern Recognition

- Identifies 100% common characteristics (entry criteria)
- Finds branching decision points
- Calculates pathway complexity
- Groups fields by category

## Prerequisites

1. **MongoDB** running at `mongodb://localhost:27017`
   - Database: `navya_kb`
   - Collection: `patient_atomic_facts`

2. **Python 3.7+** with dependencies:
   ```bash
   pip install pymongo
   ```

3. **Data files**:
   - `src/data/caseid_classes.json` (case ID mappings)

## Usage

### Basic Usage

```bash
# Create new classification
./create_class.sh NAV_1

# Force overwrite existing
./create_class.sh NAV_9 --force

# Show help
./create_class.sh --help
```

### Python Script Direct Usage

```bash
# Full automation
python3 create_nav_class.py NAV_1

# Specific steps only
python3 create_nav_class.py NAV_15 --steps extract,analyze

# Force overwrite
python3 create_nav_class.py NAV_9 --force
```

### Advanced Usage

```bash
# Extract data only
python3 create_nav_class.py NAV_1 --steps extract

# Re-run analysis
cd class_content/nav_1
python scripts/analyze_nav_1_pattern.py

# Verify tree coverage
python scripts/verify_nav_1_tree_coverage.py
```

## Workflow

### Automated Steps (Done by Script)

1. **Create Folder Structure**: `class_content/nav_XX/`
2. **Identify Case IDs**: Extract from `caseid_classes.json`
3. **Fetch Patient Data**: Query MongoDB for atomic facts
4. **Analyze Patterns**: Identify entry criteria and branches
5. **Generate Scripts**: Create extraction, analysis, verification scripts
6. **Create Documentation**: Generate README and reports

### Manual Steps (You Do)

1. **Review Pattern Analysis**
   ```bash
   cd class_content/nav_1
   cat nav_1_pattern_analysis.json
   ```

2. **Create Branching Tree**
   - Create `nav_1_branching_tree.md` with Mermaid diagram
   - Use `nav_23` as reference template
   - Include ALL atomic fact fields

3. **Update Verification**
   - Edit `scripts/verify_nav_1_tree_coverage.py`
   - Add all tree fields to `FIELDS_IN_TREE` set

4. **Verify Coverage**
   ```bash
   python scripts/verify_nav_1_tree_coverage.py
   ```
   - **Target**: 🎉 100% COVERAGE

5. **Iterate**: Add missing fields until 100% coverage

## Example: Complete Workflow

```bash
# 1. Run automation
./create_class.sh NAV_1

# 2. Navigate to class folder
cd class_content/nav_1

# 3. Review pattern analysis
cat nav_1_pattern_analysis.json | jq .entry_criteria

# 4. Create tree (manual)
# Copy template: cp ../nav_23/nav_23_branching_tree.md nav_1_branching_tree.md
# Edit to match NAV_1 pattern

# 5. Update verification script
# Edit scripts/verify_nav_1_tree_coverage.py
# Add fields to FIELDS_IN_TREE

# 6. Verify coverage
python scripts/verify_nav_1_tree_coverage.py

# 7. Check report
cat nav_1_tree_coverage_report.txt
```

## Reference Implementations

Study these complete examples:

### NAV_23: Most Common Breast Cancer (ER+/PR+/HER2- IDC)
- **Pattern**: Uniform biomarker profile
- **Entry Criteria**: 6 fields (100% common)
- **Primary Branches**: Laterality, Grade, Stage, DCIS
- **Pathways**: 108 total
- **Coverage**: 106/106 fields (100%)
- **Location**: `class_content/nav_23/`

### NAV_15: Heterogeneous Biomarker Breast Cancer
- **Pattern**: Mixed biomarker profiles
- **Entry Criteria**: Gender, Primary site
- **Primary Branches**: Biomarker-driven (ER, PR, HER2)
- **Pathways**: 576 theoretical
- **Coverage**: 400/400 fields (100%)
- **Location**: `class_content/nav_15/`

### NAV_3 & NAV_31: Additional Examples
- **Location**: `class_content/nav_3/`, `class_content/nav_31/`

## Output Files

For each NAV class, the following files are generated:

| File | Description | Generated By |
|------|-------------|--------------|
| `nav_XX.json` | Patient data from MongoDB | Script |
| `nav_XX_pattern_analysis.json` | Pattern analysis results | Script |
| `nav_XX_branching_tree.md` | Mermaid branching tree | Manual |
| `nav_XX_tree_coverage_report.txt` | Coverage verification | Script |
| `README.md` | Class-specific documentation | Script |
| `scripts/extract_nav_XX_patients.py` | Data extraction script | Script |
| `scripts/analyze_nav_XX_pattern.py` | Pattern analysis script | Script |
| `scripts/verify_nav_XX_tree_coverage.py` | Coverage verification | Script |

## Pattern Analysis

The automation identifies:

### Entry Criteria (Pre-Filters)
Fields with 100% coverage and identical value across all patients.

Example (NAV_23):
```json
{
  "gender": "Female",
  "menopausal_status": "Postmenopausal",
  "histology": "IDC",
  "er": "Positive",
  "pr": "Positive",
  "her2": "Negative"
}
```

### Branching Decision Points
Fields with multiple values that split patients into pathways.

Example (NAV_23):
```json
{
  "laterality": ["Left", "Right", "Bilateral"],
  "grade": ["II", "III"],
  "stage": ["IA", "IIA", "IIIC"],
  "dcis_present": [true, false]
}
```

## Tree Creation Guidelines

When creating `nav_XX_branching_tree.md`:

1. **Entry Criteria First**: Document 100% common fields as pre-filter
2. **Clinical Workflow Order**: Demographics → History → Clinical → Pathology → Biomarkers → Genetics → Treatment
3. **Individual Fields**: Never combine fields (e.g., separate `er`, `pr`, `her2` nodes)
4. **Full Expansion**: Expand all pathways completely, no truncation
5. **Mermaid Syntax**: Use diamonds for decisions, rectangles for fields
6. **Consistent Naming**: Use pathway encoding (e.g., `L_G2_IA_T`)

## Verification

### Coverage Target: 100%

The verification script ensures ALL atomic facts from MongoDB are represented in the tree.

```bash
$ python scripts/verify_nav_1_tree_coverage.py

Found 10 NAV_1 patients
Fetched 543 facts

Coverage: 87/87 = 100.0%

🎉 100% COVERAGE!
```

### Coverage Report

Detailed report saved to `nav_XX_tree_coverage_report.txt`:
- Total patients
- Total fields
- Covered fields
- Missing fields (with samples)

## Troubleshooting

### MongoDB Connection Failed
```bash
# Check MongoDB status
sudo systemctl status mongodb

# Test connection
mongosh --eval "db.adminCommand('ping')"
```

### No Patients Found
```bash
# Verify class exists in data file
grep "NAV_1" src/data/caseid_classes.json
```

### Low Coverage
```bash
# Check missing fields
cat class_content/nav_1/nav_1_tree_coverage_report.txt

# Add missing fields to tree
# Update FIELDS_IN_TREE in verification script
# Re-run verification
```

### Import Errors
```bash
# Install dependencies
pip install pymongo

# Or with virtual environment
source .venv/bin/activate
pip install -r requirements.txt  # if exists
```

## Development

### Project Components

1. **create_nav_class.py**: Main automation script
   - `NAVClassCreator` class handles workflow
   - Modular step functions
   - Error handling and validation

2. **create_class.sh**: Bash wrapper
   - Activates virtual environment
   - Colored output
   - Error handling

3. **Generated Scripts**: Per-class automation
   - Extract: Fetch data from MongoDB
   - Analyze: Pattern recognition
   - Verify: Coverage checking

### Adding New Features

1. Edit `create_nav_class.py`
2. Update relevant step methods
3. Test with existing NAV class
4. Update documentation

### Testing

```bash
# Test script help
python3 create_nav_class.py --help

# Test on existing class (dry run)
python3 create_nav_class.py NAV_23 --steps extract

# Test full workflow on new class
./create_class.sh NAV_TEST --force
```

## Performance

| Operation | Time |
|-----------|------|
| Automation script | ~30 seconds |
| Pattern analysis | ~5 seconds |
| Manual tree creation | 30-60 minutes |
| Coverage verification | ~5 seconds |
| **Total per class** | **~1 hour** |

## Best Practices

1. **Always review pattern analysis before creating tree**
2. **Use existing trees as templates (nav_23, nav_15)**
3. **Verify coverage frequently during tree creation**
4. **Document any special cases or edge cases**
5. **Follow clinical workflow order**
6. **Never combine fields in single nodes**

## MongoDB Schema

The system expects this structure:

```javascript
// Collection: navya_kb.patient_atomic_facts
{
  case_id: "12345",
  field_name: "er",
  category: "biomarkers",
  value: "Positive",
  data_type: "string"
}
```

### Excluded Fields (Notes/Descriptions)
- `oncology_note`, `clinical_note`, `pathology_note`
- `description`, `clinical_context`, `details`
- `general_condition`, `current_plan`
- Other free-text narrative fields

## Contributing

1. Follow existing code style
2. Update documentation for changes
3. Test with existing NAV classes
4. Ensure 100% coverage in verification

## License

Internal Navya project.

## Support

For questions or issues:
1. Check documentation: `QUICK_START.md`, `AUTOMATION_GUIDE.md`
2. Review reference implementations: `class_content/nav_23/`
3. Verify prerequisites are met
4. Check MongoDB connection and data

## Version History

- **v1.0**: Initial automation system
  - Complete workflow automation
  - Pattern analysis
  - Coverage verification
  - Documentation generation

---

## Getting Started Now

**New to the project?** Start here:

1. Read `QUICK_START.md` (5 minutes)
2. Run `./create_class.sh NAV_1` (30 seconds)
3. Review generated pattern analysis (5 minutes)
4. Study `class_content/nav_23/` reference (15 minutes)
5. Create your first tree (1 hour)

**Questions?** Check `AUTOMATION_GUIDE.md` for detailed instructions.

---

**Ready to create your first classification tree?**

```bash
./create_class.sh NAV_1
```

🚀 **Let's build production-ready patient routing schemas!**
