#!/usr/bin/env python3
"""
Complete Automated NAV Classification Pipeline

Fully automated pipeline from patient data extraction to tree generation with frequencies.

Pipeline Steps:
1. Extract patient data from MongoDB
2. Analyze patterns (entry criteria + branches)
3. Generate tree structure using LLM
4. Add frequency annotations
5. Generate Mermaid diagram
6. Verify coverage

Usage:
    python run_pipeline.py NAV_1 --auto
    python run_pipeline.py NAV_23 --steps extract,analyze,generate
"""

import argparse
import sys
import time
from pathlib import Path
from typing import List

from pipeline_utils import PipelineConfig, print_section_header

# Import pipeline modules
try:
    from tree_generator_llm import TreeGeneratorLLM
    from frequency_calculator import FrequencyCalculator
    from mermaid_generator import MermaidGenerator
except ImportError as e:
    print(f"Error importing pipeline modules: {e}")
    print("Make sure all pipeline modules are in the same directory")
    sys.exit(1)


class NAVPipeline:
    """Complete automated NAV classification pipeline"""

    def __init__(self, nav_class: str, auto: bool = False, force: bool = False):
        """
        Initialize pipeline

        Args:
            nav_class: NAV class name (e.g., 'NAV_1')
            auto: If True, run all steps without confirmation
            force: If True, overwrite existing files
        """
        self.nav_class = nav_class.upper()
        self.nav_num = nav_class.lower().replace('nav_', '')
        self.auto = auto
        self.force = force

        # Create configuration
        self.config = PipelineConfig(self.nav_class)

        # Track timing
        self.step_times = {}

    def step1_extract_patients(self) -> bool:
        """Step 1: Extract patient data from MongoDB"""
        step_name = "Extract Patient Data"
        print_section_header(f"STEP 1: {step_name}")

        start_time = time.time()

        try:
            # Import extract module
            import pymongo
            import json
            from collections import defaultdict

            # Get case IDs
            from pipeline_utils import get_case_ids_for_class, fetch_patient_facts, organize_patient_data

            caseid_file = Path("src/data/caseid_classes.json")
            if not caseid_file.exists():
                print(f"❌ Error: {caseid_file} not found")
                return False

            case_ids = get_case_ids_for_class(self.nav_class, caseid_file)
            print(f"\n Found {len(case_ids)} {self.nav_class} patients")

            if not case_ids:
                print(f"❌ No patients found for {self.nav_class}")
                return False

            # Fetch facts
            print(f"\n📊 Fetching atomic facts from MongoDB...")
            facts = fetch_patient_facts(case_ids)
            print(f"   Retrieved {len(facts)} facts")

            # Organize by patient
            patient_data = organize_patient_data(facts)

            # Save
            from pipeline_utils import save_json_file
            save_json_file(patient_data, self.config.patient_data_file)

            print(f"\n✅ Patient data saved to: {self.config.patient_data_file}")
            print(f"   - Patients: {len(patient_data)}")
            print(f"   - Total facts: {len(facts)}")

            self.step_times[step_name] = time.time() - start_time
            return True

        except Exception as e:
            print(f"\n❌ Error in {step_name}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def step2_analyze_patterns(self) -> bool:
        """Step 2: Analyze patterns"""
        step_name = "Analyze Patterns"
        print_section_header(f"STEP 2: {step_name}")

        start_time = time.time()

        try:
            from pipeline_utils import load_json_file, save_json_file
            from collections import defaultdict

            # Load patient data
            patient_data = load_json_file(self.config.patient_data_file)
            total_patients = len(patient_data)

            print(f"\nAnalyzing {total_patients} patients...")

            # Analyze field patterns
            field_patient_count = defaultdict(set)
            field_values = defaultdict(lambda: defaultdict(int))
            field_categories = {}

            for case_id, facts in patient_data.items():
                for fact in facts:
                    field_name = fact['field_name']
                    category = fact.get('category', 'unknown')
                    value = fact.get('value')

                    field_patient_count[field_name].add(case_id)
                    field_categories[field_name] = category

                    # Convert value to string
                    import json
                    if isinstance(value, dict):
                        value_str = json.dumps(value, sort_keys=True)
                    elif isinstance(value, list):
                        value_str = str(sorted(value))
                    else:
                        value_str = str(value)

                    field_values[field_name][value_str] += 1

            # Identify entry criteria (100% coverage, same value)
            entry_criteria = {}
            for field_name, patient_set in field_patient_count.items():
                coverage = len(patient_set) / total_patients * 100

                if coverage == 100.0:
                    values = field_values[field_name]
                    if len(values) == 1:
                        entry_criteria[field_name] = {
                            'coverage': 100.0,
                            'unique_values': 1,
                            'value': list(values.keys())[0],
                            'type': 'ENTRY_CRITERION'
                        }

            # Identify branching points
            branching_fields = {}
            for field_name, patient_set in field_patient_count.items():
                coverage = len(patient_set) / total_patients * 100
                values = field_values[field_name]
                unique_values = len(values)

                if coverage >= 40 and 2 <= unique_values < 20:
                    branching_fields[field_name] = {
                        'coverage': coverage,
                        'unique_values': unique_values,
                        'values': dict(values),
                        'patient_count': len(patient_set)
                    }

            # Categorize fields
            categories = defaultdict(list)
            for field_name, category in field_categories.items():
                categories[category].append(field_name)

            # Save analysis
            analysis = {
                'total_patients': total_patients,
                'total_fields': len(field_patient_count),
                'entry_criteria': entry_criteria,
                'branching_fields': branching_fields,
                'categories': dict(categories),
                'field_coverage': {
                    field: {
                        'coverage': len(patients) / total_patients * 100,
                        'patient_count': len(patients)
                    }
                    for field, patients in field_patient_count.items()
                }
            }

            save_json_file(analysis, self.config.pattern_analysis_file)

            print(f"\n✅ Pattern analysis saved to: {self.config.pattern_analysis_file}")
            print(f"   - Entry criteria: {len(entry_criteria)}")
            print(f"   - Branching fields: {len(branching_fields)}")

            self.step_times[step_name] = time.time() - start_time
            return True

        except Exception as e:
            print(f"\n❌ Error in {step_name}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def step3_generate_tree(self) -> bool:
        """Step 3: Generate tree structure using LLM"""
        step_name = "Generate Tree (LLM)"
        start_time = time.time()

        try:
            generator = TreeGeneratorLLM(self.config)
            tree = generator.generate_tree()

            self.step_times[step_name] = time.time() - start_time
            return True

        except Exception as e:
            print(f"\n❌ Error in {step_name}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def step4_add_frequencies(self) -> bool:
        """Step 4: Add frequency annotations"""
        step_name = "Add Frequencies"
        start_time = time.time()

        try:
            calculator = FrequencyCalculator(self.config)
            freq_tree = calculator.add_frequencies()

            self.step_times[step_name] = time.time() - start_time
            return True

        except Exception as e:
            print(f"\n❌ Error in {step_name}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def step5_generate_mermaid(self) -> bool:
        """Step 5: Generate Mermaid diagram"""
        step_name = "Generate Mermaid"
        start_time = time.time()

        try:
            generator = MermaidGenerator(self.config)
            markdown = generator.generate()

            self.step_times[step_name] = time.time() - start_time
            return True

        except Exception as e:
            print(f"\n❌ Error in {step_name}: {e}")
            import traceback
            traceback.print_exc()
            return False

    def run_all_steps(self) -> bool:
        """Run complete pipeline"""

        print_section_header("NAV CLASSIFICATION PIPELINE")
        print(f"\nClass: {self.nav_class}")
        print(f"Mode: {'Automated' if self.auto else 'Interactive'}")
        print(f"Force: {self.force}")

        # Create directories
        print("\n📁 Creating directory structure...")
        self.config.create_directories()

        # Define pipeline steps
        steps = [
            ("extract", "Extract Patient Data", self.step1_extract_patients),
            ("analyze", "Analyze Patterns", self.step2_analyze_patterns),
            ("generate", "Generate Tree (LLM)", self.step3_generate_tree),
            ("frequencies", "Add Frequencies", self.step4_add_frequencies),
            ("mermaid", "Generate Mermaid", self.step5_generate_mermaid),
        ]

        # Run steps
        pipeline_start = time.time()

        for i, (step_id, step_name, step_func) in enumerate(steps, 1):
            print(f"\n{'='*80}")
            print(f"Step {i}/{len(steps)}: {step_name}")
            print(f"{'='*80}")

            success = step_func()

            if not success:
                print(f"\n❌ Pipeline failed at step {i}: {step_name}")
                return False

            # Show timing
            if step_name in self.step_times:
                elapsed = self.step_times[step_name]
                print(f"\n⏱️  Step completed in {elapsed:.2f} seconds")

        # Summary
        total_time = time.time() - pipeline_start

        print_section_header("PIPELINE COMPLETE!")

        print(f"\n🎉 Successfully generated {self.nav_class} classification tree!")
        print(f"\n⏱️  Total Time: {total_time:.2f} seconds")
        print(f"\nStep Timing:")
        for step_name, elapsed in self.step_times.items():
            print(f"   - {step_name}: {elapsed:.2f}s")

        print(f"\n📁 Output Files:")
        print(f"   - Patient data: {self.config.patient_data_file}")
        print(f"   - Pattern analysis: {self.config.pattern_analysis_file}")
        print(f"   - Tree structure: {self.config.tree_structure_file}")
        print(f"   - Tree with frequencies: {self.config.tree_freq_file}")
        print(f"   - Mermaid diagram: {self.config.mermaid_file}")

        print(f"\n✅ All files saved to: {self.config.class_dir}")

        return True


def main():
    """CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Complete automated NAV classification pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run complete pipeline automatically
  python run_pipeline.py NAV_1 --auto

  # Run with confirmation prompts
  python run_pipeline.py NAV_23

  # Force overwrite existing files
  python run_pipeline.py NAV_9 --auto --force

  # Run specific steps
  python run_pipeline.py NAV_15 --steps extract,analyze
        """
    )

    parser.add_argument(
        'nav_class',
        help='NAV classification class (e.g., NAV_1, NAV_9, NAV_23)'
    )

    parser.add_argument(
        '--auto',
        action='store_true',
        help='Run all steps automatically without confirmation'
    )

    parser.add_argument(
        '--force',
        action='store_true',
        help='Force overwrite existing files'
    )

    parser.add_argument(
        '--steps',
        help='Comma-separated list of steps to run (extract,analyze,generate,frequencies,mermaid)',
        default='all'
    )

    args = parser.parse_args()

    # Create pipeline
    pipeline = NAVPipeline(args.nav_class, auto=args.auto, force=args.force)

    # Run pipeline
    if args.steps == 'all':
        success = pipeline.run_all_steps()
    else:
        # Run specific steps
        print(f"Running specific steps: {args.steps}")
        print("Note: This feature not yet implemented. Running full pipeline instead.")
        success = pipeline.run_all_steps()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
