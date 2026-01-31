# orchestrator.py
"""
Orchestrator - The Central Coordinator (Hierarchical Version).
Manages the flow between Initiator, Analyst, Creator, and Validator layers.
"""

import os
import sys
import json
import argparse
from typing import Dict, Any, List

# Add current directory to path so agents can import llm_client
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.initiator_agent import InitiatorAgent
from agents.analyst_agent import AnalystAgent
from agents.creator_agent import CreatorAgent
from agents.validator_agent import ValidatorAgent

def main():
    parser = argparse.ArgumentParser(description="Hierarchical AI Copywriter Pipeline")
    parser.add_argument("--prompt", help="Natural language prompt for the post")
    parser.add_argument("--ideal", help="Core idea (if not using --prompt)")
    parser.add_argument("--event", help="Context/Event (if not using --prompt)")
    parser.add_argument("--discover", help="Autonomous niche scouting (e.g., 'Phụ nữ phát triển bản thân')")
    parser.add_argument("--format", help="Override content format (e.g., storytelling, opinion)")
    parser.add_argument("--framework", help="Override copywriting framework (e.g., PAS, AIDA)")
    parser.add_argument("--brand", help="Specify brand file name (default: brand)")
    parser.add_argument("--verbose", action="store_true", help="Print verbose output")
    parser.add_argument("--output", default="final_result.json", help="Output JSON file path")
    
    args = parser.parse_args()

    # 1. Initialize Department Agents
    initiator = InitiatorAgent()
    analyst = AnalystAgent()
    creator = CreatorAgent()
    validator = ValidatorAgent()

    final_ideal = args.ideal or "Chưa xác định"
    final_event = args.event or "Chia sẻ quan điểm cá nhân"
    final_brand = "brand"
    final_framework = "Tự do"
    final_format = "Bài post Facebook"
    brand_data = {}
    voice_dna = {}
    pillars = []

    try:
        # --- LAYER 1: STRATEGIC PLANNING ---
        if args.discover:
            if args.verbose:
                print(f"--- [LAYER 1] Discovery: Scouting niche '{args.discover}' ---")
            discovered = initiator.discover_niche(args.discover)
            final_ideal = discovered.get("ideal")
            final_event = discovered.get("event")
        elif args.prompt:
            if args.verbose:
                print(f"--- [LAYER 1] Planning: Parsing user prompt ---")
            parsed = initiator.parse_prompt(args.prompt)
            final_ideal = parsed.get("ideal") or final_ideal
            final_event = parsed.get("event") or final_event
            final_brand = parsed.get("brand") or final_brand
            final_framework = parsed.get("framework") or final_framework
            final_format = parsed.get("format") or final_format

        # Override with manual CLI flags if provided
        if args.format: final_format = str(args.format)
        if args.framework: final_framework = str(args.framework)
        if args.brand: final_brand = str(args.brand)
        if args.event: final_event = str(args.event)
        if args.ideal: final_ideal = str(args.ideal)

        if not final_ideal or not final_event:
            print("Error: Missing input. Provide --ideal/--event, --prompt, or --discover.")
            sys.exit(1)

        if args.verbose:
            print(f"Target Ideal: {final_ideal}")
            print(f"Target Event: {final_event}\n")

        # --- LAYER 2: INTELLIGENCE & INSIGHT ---
        if args.verbose:
            print(f"--- [LAYER 2] Analyst: Researching and extracting insights ---")
        analyst_data = analyst.perform_research_and_insights(final_ideal, final_event, pillars=pillars)
        
        # --- LAYER 3: CREATIVE FOUNDRY ---
        if args.verbose:
            print(f"--- [LAYER 3] Creator: Processing insights into polished content ---")
        
        # Load brand data
        brand_path = f"data/brands/{final_brand}"
        
        if os.path.isdir(brand_path):
            # Load Identity
            identity_file = os.path.join(brand_path, "identity.json")
            if os.path.exists(identity_file):
                with open(identity_file, "r", encoding="utf-8") as f:
                    brand_data = json.load(f)
            
            # Load Voice DNA
            voice_file = os.path.join(brand_path, "voice_dna.json")
            if os.path.exists(voice_file):
                with open(voice_file, "r", encoding="utf-8") as f:
                    voice_dna = json.load(f)
            
            # Load Pillars
            pillars_file = os.path.join(brand_path, "pillars.json")
            if os.path.exists(pillars_file):
                with open(pillars_file, "r", encoding="utf-8") as f:
                    pillars = json.load(f)
        else:
            # Fallback to old behavior if directory doesn't exist
            old_brand_path = f"data/{final_brand}.json"
            if os.path.exists(old_brand_path):
                with open(old_brand_path, "r", encoding="utf-8") as f:
                    brand_data = json.load(f)

        content_result = creator.create_content(
            insights_data=analyst_data,
            brand_data=brand_data,
            voice_dna=voice_dna,
            pillars=pillars,
            ideal=final_ideal,
            event=final_event,
            framework=final_framework,
            content_format=final_format
        )
        final_post = content_result.get("final_post", "")

        # --- LAYER 4: QUALITY ASSURANCE ---
        if args.verbose:
            print(f"--- [LAYER 4] Validator: Final review and visualization ---")
        
        # Prepare mock brief for validator
        brief_data = {
            "ideal": final_ideal,
            "event": final_event,
            "analyst_data": analyst_data
        }
        
        validation_data = validator.validate_and_visualize(
            draft_text=final_post, 
            brief_data=brief_data,
            brand_identity=brand_data,
            voice_dna=voice_dna
        )

        # Output Results
        print("\n" + "="*50)
        print("FINAL FACEBOOK POST")
        print("="*50)
        print(final_post)
        print("\n" + "="*50)
        print(f"Review Score: {validation_data.get('score')}/10")
        print(f"Approved: {validation_data.get('approved')}")
        print(f"Visual Concept: {validation_data.get('visual_concept_vn')}")
        print("="*50)

        # Save to file
        full_result = {
            "input": {"ideal": final_ideal, "event": final_event},
            "analyst": analyst_data,
            "creator": content_result,
            "validator": validation_data
        }
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(full_result, f, ensure_ascii=False, indent=2)
        
        if args.verbose:
            print(f"\n[System] Results saved to {args.output}")

        # --- LOG TO HISTORY ---
        history_path = "data/history.json"
        history = []
        if os.path.exists(history_path):
            with open(history_path, "r", encoding="utf-8") as f:
                try:
                    history = json.load(f)
                except:
                    history = []
        
        # Add metadata for dashboard
        import datetime
        record = {
            "id": datetime.datetime.now().strftime("%Y%m%d%H%M%S"),
            "timestamp": datetime.datetime.now().isoformat(),
            "brand": final_brand,
            "brand_name": brand_data.get("brand_name", final_brand),
            "ideal": final_ideal,
            "event": final_event,
            "format": final_format,
            "score": validation_data.get("score"),
            "final_post": final_post,
            "visual_concept": validation_data.get("visual_concept_vn"),
            "full_data_path": args.output
        }
        history.insert(0, record) # Newest first
        
        with open(history_path, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

    except Exception as e:
        print(f"\n[Error] Pipeline failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
