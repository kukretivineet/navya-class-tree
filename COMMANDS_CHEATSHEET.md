# NAV Classification Tree - Commands Cheatsheet

Quick reference for all available commands.

---

## Quick Commands

### Using Make (Recommended)

```bash
make create NAV=1          # Create NAV_1 content
make verify NAV=1          # Verify NAV_1 coverage
make analyze NAV=1         # Re-run pattern analysis
make list                  # List all NAV classes
make check                 # Check prerequisites
make summary NAV=1         # Show NAV_1 summary
make workflow NAV=1        # Complete workflow
```

### Using Bash Script

```bash
./create_class.sh NAV_1           # Create NAV_1
./create_class.sh NAV_9 --force   # Force overwrite
./create_class.sh --help          # Show help
```

### Using Python Directly

```bash
python3 create_nav_class.py NAV_1                    # Full automation
python3 create_nav_class.py NAV_9 --force            # Force overwrite
python3 create_nav_class.py NAV_15 --steps extract   # Specific steps
python3 create_nav_class.py --help                   # Show help
```

---

## Command Comparison

| Task | Make | Bash | Python |
|------|------|------|--------|
| Create class | `make create NAV=1` | `./create_class.sh NAV_1` | `python3 create_nav_class.py NAV_1` |
| Force overwrite | `make create NAV=1 FORCE=1` | `./create_class.sh NAV_1 --force` | `python3 create_nav_class.py NAV_1 --force` |
| List classes | `make list` | N/A | N/A |
| Verify coverage | `make verify NAV=1` | N/A | N/A |
| Check prerequisites | `make check` | N/A | N/A |

---

## Per-Class Operations

After creating a class, work with individual scripts:

```bash
cd class_content/nav_1

# Extract patient data
python scripts/extract_nav_1_patients.py

# Analyze patterns
python scripts/analyze_nav_1_pattern.py

# Verify tree coverage
python scripts/verify_nav_1_tree_coverage.py
```

---

## Common Workflows

### 1. Create New Classification (Complete)

```bash
# Method 1: Using Make (easiest)
make workflow NAV=1

# Method 2: Using bash
./create_class.sh NAV_1
cd class_content/nav_1
cat nav_1_pattern_analysis.json
# Create tree manually
make verify NAV=1

# Method 3: Using Python
python3 create_nav_class.py NAV_1
cd class_content/nav_1
python scripts/analyze_nav_1_pattern.py
# Create tree manually
python scripts/verify_nav_1_tree_coverage.py
```

### 2. Re-run Analysis Only

```bash
# Method 1
make analyze NAV=1

# Method 2
cd class_content/nav_1
python scripts/analyze_nav_1_pattern.py
```

### 3. Verify Coverage

```bash
# Method 1
make verify NAV=1

# Method 2
cd class_content/nav_1
python scripts/verify_nav_1_tree_coverage.py
```

### 4. View Results

```bash
# Summary
make summary NAV=1

# Coverage report
make coverage NAV=1

# Or manually
cat class_content/nav_1/nav_1_pattern_analysis.json
cat class_content/nav_1/nav_1_tree_coverage_report.txt
```

---

## Data Exploration

### List All NAV Classes

```bash
make list
```

Output:
```
Existing NAV Classifications:
============================
  NAV_15: 9 patients
  NAV_23: 7 patients
  NAV_3: 5 patients
  NAV_31: 7 patients
```

### Show Class Summary

```bash
make summary NAV=23
```

Output:
```
NAV_23 Summary:
==================
Patients: 7
Fields: 106
Entry Criteria: 6
Branching Points: 15
```

### View Pattern Analysis

```bash
# Full JSON
cat class_content/nav_1/nav_1_pattern_analysis.json

# Entry criteria only (requires jq)
cat class_content/nav_1/nav_1_pattern_analysis.json | jq .entry_criteria

# Branching fields only
cat class_content/nav_1/nav_1_pattern_analysis.json | jq .branching_fields
```

---

## Verification Commands

### Check Prerequisites

```bash
make check
```

Output shows:
- Python version
- pymongo installation
- MongoDB status
- caseid_classes.json existence

### Test Automation Script

```bash
make test
```

### Manual Prerequisite Checks

```bash
# Python
python3 --version

# pymongo
python3 -c "import pymongo; print('OK')"

# MongoDB
mongosh --eval "db.adminCommand('ping')"

# Data file
ls src/data/caseid_classes.json
```

---

## File Navigation

### View Generated Files

```bash
# List all files for a class
ls -la class_content/nav_1/

# View README
cat class_content/nav_1/README.md

# View patient data
cat class_content/nav_1/nav_1.json | jq .

# View coverage report
cat class_content/nav_1/nav_1_tree_coverage_report.txt

# View branching tree
cat class_content/nav_1/nav_1_branching_tree.md
```

### Edit Files

```bash
# Edit branching tree
vim class_content/nav_1/nav_1_branching_tree.md

# Edit verification script (add fields)
vim class_content/nav_1/scripts/verify_nav_1_tree_coverage.py
```

---

## Batch Operations

### Create Multiple Classes

```bash
# Sequential
for nav in 1 9 15; do
    make create NAV=$nav
done

# Or
./create_class.sh NAV_1
./create_class.sh NAV_9
./create_class.sh NAV_15
```

### Verify All Classes

```bash
for nav in 1 9 15 23 31; do
    echo "Verifying NAV_$nav..."
    make verify NAV=$nav
done
```

### List All Coverage

```bash
for nav in 1 9 15 23 31; do
    if [ -f "class_content/nav_$nav/nav_${nav}_tree_coverage_report.txt" ]; then
        echo "NAV_$nav:"
        grep "Coverage:" class_content/nav_$nav/nav_${nav}_tree_coverage_report.txt
        echo ""
    fi
done
```

---

## MongoDB Commands

### Check Available Classes

```bash
# Using mongosh
mongosh navya_kb --eval "
  db.patient_atomic_facts.aggregate([
    { \$group: { _id: '\$case_id' } },
    { \$count: 'total_patients' }
  ])
"
```

### Check Field Names

```bash
mongosh navya_kb --eval "
  db.patient_atomic_facts.distinct('field_name')
"
```

### Count Facts by Case ID

```bash
mongosh navya_kb --eval "
  db.patient_atomic_facts.aggregate([
    { \$group: { _id: '\$case_id', count: { \$sum: 1 } } },
    { \$sort: { count: -1 } }
  ])
"
```

---

## Git Operations

### Add New Class Content

```bash
git add class_content/nav_1/
git commit -m "Add NAV_1 classification tree"
git push
```

### Update Existing Class

```bash
git add class_content/nav_1/nav_1_branching_tree.md
git commit -m "Update NAV_1 branching tree with missing fields"
git push
```

---

## Cleanup

### Remove Class Content

```bash
# Using Make (with confirmation)
make clean NAV=1

# Manual
rm -rf class_content/nav_1/
```

### Clean Python Cache

```bash
find . -type d -name __pycache__ -exec rm -rf {} +
find . -type f -name "*.pyc" -delete
```

---

## Shortcuts

### Quick Create and Verify

```bash
# Create and immediately verify
make create NAV=1 && make verify NAV=1

# Or
./create_class.sh NAV_1 && \
cd class_content/nav_1 && \
python scripts/verify_nav_1_tree_coverage.py
```

### Quick Summary

```bash
# One-liner for summary
cat class_content/nav_1/nav_1_pattern_analysis.json | \
python3 -c "import sys,json; d=json.load(sys.stdin); \
print(f'Patients: {d[\"total_patients\"]}'); \
print(f'Fields: {d[\"total_fields\"]}'); \
print(f'Entry: {len(d[\"entry_criteria\"])}'); \
print(f'Branches: {len(d[\"branching_fields\"])}')"
```

---

## Environment Setup

### Activate Virtual Environment

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
# Using Make
make install

# Or manually
pip install pymongo
```

### Start MongoDB

```bash
sudo systemctl start mongodb

# Or on macOS
brew services start mongodb-community
```

---

## Documentation Commands

### View Documentation

```bash
# Quick start
cat QUICK_START.md

# Full guide
cat AUTOMATION_GUIDE.md

# README
cat README.md

# Methodology
cat PROMPT_CREATE_CLASSIFICATION_TREE.md
```

### Show Make Targets

```bash
make help
```

---

## Most Common Commands (Top 10)

```bash
# 1. Create new class
make create NAV=1

# 2. List all classes
make list

# 3. Verify coverage
make verify NAV=1

# 4. Show summary
make summary NAV=1

# 5. Re-run analysis
make analyze NAV=1

# 6. Check prerequisites
make check

# 7. View coverage report
make coverage NAV=1

# 8. Complete workflow
make workflow NAV=1

# 9. Test script
make test

# 10. Show help
make help
```

---

## Tips

- Use **Make** for most operations (easiest)
- Use **Bash script** for simple create operations
- Use **Python directly** for advanced options
- Always run `make check` first on new environment
- Use `make list` to see what's already created
- Use `make summary NAV=X` for quick overview

---

## Need Help?

```bash
# Script help
python3 create_nav_class.py --help
./create_class.sh --help
make help

# Documentation
cat QUICK_START.md       # Quick overview
cat AUTOMATION_GUIDE.md  # Detailed guide
cat README.md            # Project overview
```

---

**Quick Start Command:**
```bash
make create NAV=1 && make summary NAV=1
```
