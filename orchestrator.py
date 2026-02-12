# orchestrator.py
"""
Orchestrator - Entry point for the Agent Copywriter System.
Now powered by the modular Workflow & Skill architecture.
"""

import sys
import os
import argparse
import json
from core.engine import load_workflow

def main():
    parser = argparse.ArgumentParser(description="Agent Copywriter (Workflow Engine)")
    parser.add_argument("--prompt", help="Natural language prompt for the post")
    parser.add_argument("--files", nargs="*", help="List of file paths")
    parser.add_argument("--no-story", action="store_true", help="Disable story retrieval")
    parser.add_argument("--workflow", default="viral_post", help="Workflow to run (default: viral_post)")
    
    # Legacy arguments (kept for compatibility, though workflow might not use all yet)
    parser.add_argument("--ideal", help="Core idea (optional)")
    parser.add_argument("--event", help="Context/Event (optional)")
    parser.add_argument("--brand", help="Specify brand file name")
    parser.add_argument("--format", help="Override content format: [Analytical, Storytelling, Tutorial, Opinion]")
    parser.add_argument("--framework", help="Override copywriting framework")
    parser.add_argument("--verbose", action="store_true", help="Print verbose output")
    parser.add_argument("--output", default="final_result.json", help="Output JSON file path")

    args = parser.parse_args()

    # Initialize Context with all possible arguments
    initial_context = {
        "user_prompt": args.prompt or "",
        "file_paths": args.files or [],
        "no_story": args.no_story,
        "brand_name_hint": args.brand, # For BrandOnboarding
        "plan": { # Pre-fill plan if legacy args are used
            "ideal": args.ideal,
            "event": args.event,
            "brand": args.brand,
            "format": args.format,
            "framework": args.framework
        }
    }

    print(f"\n🚀 Agent Copywriter starting workflow: '{args.workflow}'")
    print("="*50)

    try:
        # Load and Execute Workflow
        workflow = load_workflow(args.workflow)
        if not workflow:
            print(f"Error: Workflow '{args.workflow}' not found.")
            sys.exit(1)

        workflow.set_context(initial_context)
        final_context = workflow.execute()
        
        # Extract Final Result
        final_post = final_context.get("final_post", "")
        review_data = final_context.get("review_data", {})
        visual_concept = final_context.get("visual_concept", "")
        remixed_content = final_context.get("remixed_content", {}) # For RepurposeWorkflow
        
        # Output to Console
        print("\n" + "="*50)
        print("FINAL RESULT")
        print("="*50)
        
        if remixed_content:
            for channel, content in remixed_content.items():
                print(f"\n--- {channel.upper()} ---")
                print(content)
        else:
            print(final_post)
            
        print("\n" + "-"*20)
        if visual_concept:
            print("🎨 VISUAL CONCEPT:")
            print(visual_concept)
            print("-"*20 + "\n")
        print("="*50)
        if review_data:
            print(f"Review Score: {review_data.get('score')}")
            print(f"Status: {review_data.get('status')}")
            print(f"Critique: {review_data.get('critique')}")
        print("="*50)

        # Save to File
        output_data = {
            "final_post": final_post,
            "visual_concept": visual_concept,
            "review": review_data,
            "full_context": str(final_context) 
        }
        
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
            print(f"\n[System] Result saved to {args.output}")

        # --- LOG TO HISTORY (for Dashboard) ---
        history_path = "data/history.json"
        history = []
        if os.path.exists(history_path):
            with open(history_path, "r", encoding="utf-8") as f:
                try:
                    history = json.load(f)
                except:
                    history = []
        
        import datetime
        record = {
            "id": datetime.datetime.now().strftime("%Y%m%d%H%M%S"),
            "timestamp": datetime.datetime.now().isoformat(),
            "brand": initial_context.get("brand_name_hint") or initial_context["plan"].get("brand", ""),
            "brand_name": initial_context.get("brand_name_hint") or initial_context["plan"].get("brand", ""),
            "ideal": initial_context["plan"].get("ideal", ""),
            "event": initial_context["plan"].get("event", ""),
            "format": initial_context["plan"].get("format", "General"),
            "score": review_data.get("score", 0) if review_data else 0,
            "final_post": final_post,
            "visual_concept": visual_concept,
            "review": review_data
        }
        history.insert(0, record) # Newest first
        
        with open(history_path, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
            print(f"[System] History updated in {history_path}")

    except Exception as e:
        print(f"\n❌ Execution Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
