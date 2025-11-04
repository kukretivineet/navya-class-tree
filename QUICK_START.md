# Quick Start Guide - NAV Classification Tree Automation

## One-Line Command

```bash
./create_class.sh NAV_1
```

That's it! This creates all the automated content for NAV_1.

---

## What Happens Automatically

✅ **Step 0**: Creates `class_content/nav_1/` folder structure
✅ **Step 1**: Identifies NAV_1 case IDs from `caseid_classes.json`
✅ **Step 2**: Fetches patient data from MongoDB → `nav_1.json`
✅ **Step 3**: Analyzes patterns → `nav_1_pattern_analysis.json`
✅ **Step 4**: Creates verification script
✅ **Step 5**: Generates README

---

## What You Need to Do Manually

### 1. Review Pattern Analysis (2 minutes)

```bash
cd class_content/nav_1
cat nav_1_pattern_analysis.json | jq .entry_criteria
```

This shows you what defines NAV_1 patients (100% common fields).

### 2. Create Branching Tree (30-60 minutes)

Create `nav_1_branching_tree.md` with Mermaid diagram.

**Template**: Copy from `class_content/nav_23/nav_23_branching_tree.md`

```bash
cp class_content/nav_23/nav_23_branching_tree.md class_content/nav_1/nav_1_branching_tree.md
# Edit to match NAV_1 pattern
```

### 3. Update Verification Script (5 minutes)

Edit `scripts/verify_nav_1_tree_coverage.py`:

```python
FIELDS_IN_TREE = {
    'age', 'gender', 'menopausal_status',
    'er', 'pr', 'her2',
    # Add ALL fields from your tree
}
```

### 4. Verify Coverage (1 minute)

```bash
python scripts/verify_nav_1_tree_coverage.py
```

**Goal**: 🎉 100% COVERAGE!

### 5. Iterate if Needed

If coverage < 100%:
- Check missing fields in report
- Add them to tree
- Update `FIELDS_IN_TREE`
- Re-verify

---

## Common Commands

```bash
# Create new class
./create_class.sh NAV_1

# Force overwrite
./create_class.sh NAV_9 --force

# Show help
./create_class.sh --help

# Run analysis again
cd class_content/nav_1
python scripts/analyze_nav_1_pattern.py

# Verify tree
python scripts/verify_nav_1_tree_coverage.py
```

---

## Folder Structure Created

```
class_content/nav_1/
├── nav_1.json                          # Patient data
├── nav_1_pattern_analysis.json         # Pattern analysis
├── nav_1_branching_tree.md             # ← YOU CREATE THIS
├── nav_1_tree_coverage_report.txt      # Coverage report
├── README.md                            # Documentation
└── scripts/
    ├── extract_nav_1_patients.py
    ├── analyze_nav_1_pattern.py
    └── verify_nav_1_tree_coverage.py   # ← UPDATE FIELDS_IN_TREE
```

---

## Prerequisites

1. **MongoDB running** at `mongodb://localhost:27017`
2. **Python 3.7+** with `pymongo` installed
3. **Data file** exists: `src/data/caseid_classes.json`

Check prerequisites:
```bash
# MongoDB
mongosh --eval "db.adminCommand('ping')"

# Python
python3 --version

# pymongo
pip install pymongo

# Data file
ls src/data/caseid_classes.json
```

---

## Example: Complete Workflow for NAV_1

```bash
# 1. Run automation (30 seconds)
./create_class.sh NAV_1

# 2. Review analysis (2 minutes)
cd class_content/nav_1
cat nav_1_pattern_analysis.json | jq .entry_criteria

# 3. Create tree from template (30 minutes)
cp ../nav_23/nav_23_branching_tree.md nav_1_branching_tree.md
# Edit nav_1_branching_tree.md to match NAV_1 pattern

# 4. Update verification (5 minutes)
# Edit scripts/verify_nav_1_tree_coverage.py
# Add all fields to FIELDS_IN_TREE

# 5. Verify (1 minute)
python scripts/verify_nav_1_tree_coverage.py

# 6. Check report
cat nav_1_tree_coverage_report.txt
```

---

## Troubleshooting

### "MongoDB connection failed"
```bash
sudo systemctl start mongodb
```

### "No patients found for NAV_X"
```bash
grep "NAV_X" src/data/caseid_classes.json
```

### "Coverage: 45/87 = 51.7%"
```bash
# Check which fields are missing
cat nav_1_tree_coverage_report.txt

# Add missing fields to tree
# Update FIELDS_IN_TREE
# Re-run verification
```

---

## Reference Implementations

- **NAV_23**: Complete reference (`class_content/nav_23/`)
- **NAV_15**: Heterogeneous biomarker example
- **NAV_3**, **NAV_31**: Additional examples

Study these for tree structure and style.

---

## Full Documentation

- **Automation Guide**: `AUTOMATION_GUIDE.md`
- **Detailed Methodology**: `PROMPT_CREATE_CLASSIFICATION_TREE.md`

---

## Time Estimate

- **Automation**: 30 seconds
- **Review analysis**: 2 minutes
- **Create tree**: 30-60 minutes (first time)
- **Verify coverage**: 5-10 minutes
- **Total**: ~1 hour per class

Subsequent classes are faster once you understand the pattern!

---

**Ready to start? Run:**

```bash
./create_class.sh NAV_1
```
