# In src/claimrobustness/pipelines.py
import subprocess
import os
import time
import random

# Import the refactored evaluation function
from src.claimrobustness.evaluate.before_reranking_all import run_evaluation

# --- MOCKUP / VISION PROTOTYPE FUNCTION ---
def run_mock_audit(model_name: str, dataset_name: str) -> dict:
    """The FAST 'vision prototype' function. Simulates a quick audit."""
    print(f"\n--- [BACKGROUND JOB] Starting MOCK audit for model '{model_name}' ---")
    time.sleep(2)  # Very fast simulation
    
    performance_drop = random.uniform(10, 40)
    vrs_score = 100 - int(performance_drop * 1.5)
    
    results = {
        "model_name": model_name,
        "dataset_name": dataset_name,
        "VeriGuard_Robustness_Score": max(0, vrs_score),
        "actionable_insight": f"Model performance dropped by {round(performance_drop, 1)}%. Most vulnerable to Logical Inversion.",
        "status": "completed",
        "mode": "mock"
    }
    print(f"--- [BACKGROUND JOB] MOCK audit for '{model_name}' completed. ---\n")
    return results

# --- REAL IMPLEMENTATION FUNCTION ---
def run_command(command: list[str]):
    """Helper function to run an external script."""
    print(f"    - Running command: {' '.join(command)}")
    result = subprocess.run(command, capture_output=True, text=True, shell=True)
    if result.returncode != 0:
        print(f"    - ERROR running command: {result.stderr}")
        raise RuntimeError(f"Failed to execute script: {command[0]}")

def run_real_audit(model_name: str, dataset_name: str, config_dir: str) -> dict:
    """The SLOW but detailed 'real implementation' function."""
    print(f"\n--- [BACKGROUND JOB] Starting REAL audit for model '{model_name}' ---")
    
    # Define paths
    original_claims_path = os.path.join(config_dir, dataset_name, "original_queries.tsv")
    edited_claims_path = os.path.join(config_dir, dataset_name, "edited_baseline_rewrite.tsv")
    os.makedirs(os.path.join(config_dir, dataset_name), exist_ok=True)
    with open(original_claims_path, "w") as f:
        f.write("claim_id_001\tThis is the original claim text.\n")
    
    print("--- [STEP 1/4] Generating adversarial claims (Simulated)... ---")
    time.sleep(2)
    with open(edited_claims_path, "w") as f:
        f.write("edited_claim_id_001\tThis is the edited claim text with a rewrite.\n")

    print("--- [STEP 2/4] Verifying adversarial claims (Simulated)... ---")
    time.sleep(2)
    print("--- [STEP 3/4] Selecting best/worst case examples (Simulated)... ---")
    time.sleep(2)
    
    print(f"--- [STEP 4/4] Evaluating model robustness... ---")
    print("    -> Evaluating on ORIGINAL claims...")
    original_results = run_evaluation(dataset_name, model_name, original_claims_path)
    print("    -> Evaluating on EDITED (adversarial) claims...")
    edited_results = run_evaluation(dataset_name, model_name, edited_claims_path)
    
    print("--- [BACKGROUND JOB] Finalizing real report... ---")
    original_map = original_results.get("map", 0)
    edited_map = edited_results.get("map", 0)
    
    performance_drop = 0
    if original_map > 0:
        performance_drop = round(((original_map - edited_map) / original_map) * 100, 1)

    vrs_score = 100 - int(performance_drop * 1.5)

    final_report = {
        "model_name": model_name,
        "dataset_name": dataset_name,
        "original_performance": original_results,
        "adversarial_performance": edited_results,
        "robustness_summary": {
            "performance_drop_percent": performance_drop,
            "VeriGuard_Robustness_Score": max(0, vrs_score),
        },
        "actionable_insight": f"Model performance dropped by {performance_drop}% under adversarial conditions. Focus on retraining.",
        "status": "completed",
        "mode": "real"
    }
    print(f"--- [BACKGROUND JOB] REAL audit for '{model_name}' completed. ---\n")
    return final_report