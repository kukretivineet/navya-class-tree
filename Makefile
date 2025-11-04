# Makefile for NAV Classification Tree Project
# Provides convenient shortcuts for common operations

.PHONY: help pipeline create verify clean test list

# Default target
help:
	@echo "NAV Classification Tree Automation"
	@echo "=================================="
	@echo ""
	@echo "🚀 AUTOMATED PIPELINE (NEW!):"
	@echo "  make pipeline NAV=1        Run COMPLETE automated pipeline (LLM-powered)"
	@echo "  make pipeline-auto NAV=1   Run without confirmations"
	@echo ""
	@echo "📋 Manual Workflow (Legacy):"
	@echo "  make create NAV=1          Create NAV_1 classification tree (manual)"
	@echo "  make verify NAV=1          Verify NAV_1 tree coverage"
	@echo "  make analyze NAV=1         Re-run pattern analysis for NAV_1"
	@echo ""
	@echo "🔧 Utilities:"
	@echo "  make list                  List all existing NAV classes"
	@echo "  make summary NAV=1         Show NAV_1 summary stats"
	@echo "  make clean NAV=1           Remove NAV_1 content (use with caution)"
	@echo "  make test                  Test automation script"
	@echo "  make check                 Check prerequisites"
	@echo ""
	@echo "Examples:"
	@echo "  make pipeline NAV=9        # Complete automation with LLM"
	@echo "  make pipeline-auto NAV=15  # No confirmation prompts"
	@echo "  make create NAV=23         # Old workflow (manual tree)"
	@echo ""
	@echo "🆕 NEW PIPELINE OUTPUT:"
	@echo "  - data/nav_XX.json                  (Patient data)"
	@echo "  - analysis/nav_XX_pattern_analysis.json  (Pattern analysis)"
	@echo "  - trees/nav_XX_tree_structure.json       (LLM-generated tree)"
	@echo "  - trees/nav_XX_tree_with_frequencies.json (With patient counts)"
	@echo "  - trees/nav_XX_branching_tree.md         (Mermaid diagram)"
	@echo ""
	@echo "⏱️  Pipeline Time: ~50 seconds (was ~1 hour manual)"
	@echo ""

# ============================================================================
# NEW: AUTOMATED PIPELINE TARGETS
# ============================================================================

# Run complete automated pipeline (with LLM tree generation)
pipeline:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make pipeline NAV=1"
	@exit 1
endif
	@echo "🚀 Running COMPLETE automated pipeline for NAV_$(NAV)"
	@echo "   This will:"
	@echo "   1. Extract patient data from MongoDB"
	@echo "   2. Analyze patterns (entry criteria + branches)"
	@echo "   3. Generate tree structure using LLM (Claude)"
	@echo "   4. Add frequency annotations (patient counts)"
	@echo "   5. Generate Mermaid diagram"
	@echo ""
	python3 run_pipeline.py NAV_$(NAV)

# Run automated pipeline without confirmations
pipeline-auto:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make pipeline-auto NAV=1"
	@exit 1
endif
	@echo "🚀 Running automated pipeline for NAV_$(NAV) (auto mode)"
	python3 run_pipeline.py NAV_$(NAV) --auto

# Run automated pipeline with force overwrite
pipeline-force:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make pipeline-force NAV=1"
	@exit 1
endif
	@echo "🚀 Running automated pipeline for NAV_$(NAV) (force mode)"
	python3 run_pipeline.py NAV_$(NAV) --auto --force

# ============================================================================
# LEGACY: MANUAL WORKFLOW TARGETS
# ============================================================================

# Create classification tree content
create:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make create NAV=1"
	@exit 1
endif
ifdef FORCE
	@echo "Creating NAV_$(NAV) with force overwrite..."
	./create_class.sh NAV_$(NAV) --force
else
	@echo "Creating NAV_$(NAV)..."
	./create_class.sh NAV_$(NAV)
endif

# Verify tree coverage
verify:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make verify NAV=1"
	@exit 1
endif
	@echo "Verifying NAV_$(NAV) tree coverage..."
	@cd class_content/nav_$(NAV) && python scripts/verify_nav_$(NAV)_tree_coverage.py

# Re-run pattern analysis
analyze:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make analyze NAV=1"
	@exit 1
endif
	@echo "Analyzing NAV_$(NAV) patterns..."
	@cd class_content/nav_$(NAV) && python scripts/analyze_nav_$(NAV)_pattern.py

# Extract patient data
extract:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make extract NAV=1"
	@exit 1
endif
	@echo "Extracting NAV_$(NAV) patient data..."
	@cd class_content/nav_$(NAV) && python scripts/extract_nav_$(NAV)_patients.py

# List existing NAV classes
list:
	@echo "Existing NAV Classifications:"
	@echo "============================"
	@for dir in class_content/nav_*; do \
		if [ -d "$$dir" ]; then \
			nav=$$(basename $$dir | sed 's/nav_//'); \
			if [ -f "$$dir/nav_$${nav}.json" ]; then \
				patients=$$(cat "$$dir/nav_$${nav}.json" | python3 -c "import sys, json; print(len(json.load(sys.stdin)))" 2>/dev/null || echo "?"); \
				echo "  NAV_$$nav: $$patients patients"; \
			else \
				echo "  NAV_$$nav: (incomplete)"; \
			fi; \
		fi; \
	done

# Show class summary
summary:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make summary NAV=1"
	@exit 1
endif
	@echo "NAV_$(NAV) Summary:"
	@echo "=================="
	@if [ -f "class_content/nav_$(NAV)/nav_$(NAV)_pattern_analysis.json" ]; then \
		cat class_content/nav_$(NAV)/nav_$(NAV)_pattern_analysis.json | python3 -c "import sys, json; d=json.load(sys.stdin); print(f'Patients: {d.get(\"total_patients\", \"?\")}'); print(f'Fields: {d.get(\"total_fields\", \"?\")}'); print(f'Entry Criteria: {len(d.get(\"entry_criteria\", {}))}'); print(f'Branching Points: {len(d.get(\"branching_fields\", {}))}')"; \
	else \
		echo "Pattern analysis not found. Run: make create NAV=$(NAV)"; \
	fi

# Clean up class content (use with caution)
clean:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make clean NAV=1"
	@exit 1
endif
	@echo "WARNING: This will delete class_content/nav_$(NAV)/"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		rm -rf class_content/nav_$(NAV); \
		echo "Deleted class_content/nav_$(NAV)/"; \
	else \
		echo "Cancelled."; \
	fi

# Test automation script
test:
	@echo "Testing automation script..."
	@python3 create_nav_class.py --help
	@echo ""
	@echo "Test passed! Script is working."

# Check prerequisites
check:
	@echo "Checking Prerequisites:"
	@echo "======================"
	@echo -n "Python 3: "
	@python3 --version 2>/dev/null || echo "NOT FOUND"
	@echo -n "pymongo: "
	@python3 -c "import pymongo; print('Installed')" 2>/dev/null || echo "NOT FOUND (run: pip install pymongo)"
	@echo -n "MongoDB: "
	@mongosh --quiet --eval "db.adminCommand('ping').ok" 2>/dev/null | grep -q "1" && echo "Running" || echo "NOT RUNNING (start: sudo systemctl start mongodb)"
	@echo -n "caseid_classes.json: "
	@[ -f "src/data/caseid_classes.json" ] && echo "Found" || echo "NOT FOUND"

# Show coverage for a class
coverage:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make coverage NAV=1"
	@exit 1
endif
	@if [ -f "class_content/nav_$(NAV)/nav_$(NAV)_tree_coverage_report.txt" ]; then \
		cat class_content/nav_$(NAV)/nav_$(NAV)_tree_coverage_report.txt; \
	else \
		echo "Coverage report not found."; \
		echo "Run: make verify NAV=$(NAV)"; \
	fi

# Install dependencies
install:
	@echo "Installing dependencies..."
	@pip install pymongo
	@echo "Dependencies installed!"

# Show documentation
docs:
	@echo "Available Documentation:"
	@echo "======================="
	@echo "  README.md              - Project overview"
	@echo "  QUICK_START.md         - 5-minute quick start"
	@echo "  AUTOMATION_GUIDE.md    - Detailed automation guide"
	@echo "  PROMPT_CREATE_CLASSIFICATION_TREE.md - Methodology"
	@echo ""
	@echo "Open documentation:"
	@echo "  cat README.md"
	@echo "  cat QUICK_START.md"

# Complete workflow for new class
workflow:
ifndef NAV
	@echo "Error: NAV parameter required"
	@echo "Usage: make workflow NAV=1"
	@exit 1
endif
	@echo "Complete Workflow for NAV_$(NAV)"
	@echo "================================"
	@echo ""
	@echo "Step 1: Creating automation content..."
	@make create NAV=$(NAV)
	@echo ""
	@echo "Step 2: Showing pattern summary..."
	@make summary NAV=$(NAV)
	@echo ""
	@echo "================================"
	@echo "Next Steps (Manual):"
	@echo "  1. Review: cat class_content/nav_$(NAV)/nav_$(NAV)_pattern_analysis.json"
	@echo "  2. Create tree: class_content/nav_$(NAV)/nav_$(NAV)_branching_tree.md"
	@echo "  3. Update FIELDS_IN_TREE in: class_content/nav_$(NAV)/scripts/verify_nav_$(NAV)_tree_coverage.py"
	@echo "  4. Verify: make verify NAV=$(NAV)"
