
import argparse
import sys
import os
import importlib
from typing import Dict, Any

# Ensure we can import from local modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def load_workflow(workflow_name: str):
    """
    Dynamically loads a workflow class from the workflows/ directory.
    Naming convention: workflows.<name>_workflow.<Name>Workflow
    """
    try:
        module_name = f"workflows.{workflow_name}_workflow"
        class_name = "".join(x.title() for x in workflow_name.split("_")) + "Workflow"
        
        module = importlib.import_module(module_name)
        workflow_class = getattr(module, class_name)
        return workflow_class()
    except ImportError as e:
        print(f"Error: Could not load workflow module '{workflow_name}'. {e}")
        return None
    except AttributeError:
        print(f"Error: Could not find class '{class_name}' in module '{module_name}'.")
        return None

def main():
    parser = argparse.ArgumentParser(description="Workflow Engine for Agent Copywriter")
    parser.add_argument("--workflow", required=True, help="Name of the workflow to run (snake_case)")
    parser.add_argument("--prompt", help="Initial user prompt")
    parser.add_argument("--files", nargs="*", help="List of files")
    
    parser.add_argument("--format", help="Override content format (Analytical, Storytelling, etc.)")
    
    args = parser.parse_args()
    
    # Initialize Context
    initial_context = {
        "user_prompt": args.prompt,
        "file_paths": args.files or [],
        "plan": {
            "format": args.format
        }
    }
    
    # Load Workflow
    # Note: This part will fail until we actually create a workflow file.
    # For Phase 1 validation, we might just print "Engine Ready".
    
    print(f"Engine initializing workflow: {args.workflow}")
    workflow = load_workflow(args.workflow)
    if workflow:
        workflow.set_context(initial_context)
        workflow.execute()
    else:
        print("Workflow load failed.")

if __name__ == "__main__":
    main()
