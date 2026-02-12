
from core.workflow_base import BaseWorkflow
from skills.file_loader_skill import FileLoaderSkill
from skills.visual_analysis_skill import VisualAnalysisSkill
from skills.intent_parser_skill import IntentParserSkill
from skills.insight_miner_skill import InsightMinerSkill
from skills.drafting_skill import DraftingSkill
from skills.polishing_skill import PolishingSkill
from skills.final_audit_skill import FinalAuditSkill
from skills.visual_prompter_skill import VisualPrompterSkill
from skills.input_audit_skill import InputAuditSkill
from skills.outline_check_skill import OutlineCheckSkill
from skills.story_retrieval_skill import StoryRetrievalSkill

class ViralPostWorkflow(BaseWorkflow):
    """
    Standard workflow for creating viral Facebook posts.
    Flow: InputAudit -> Read -> Parse -> Mine Insight -> Outline Check (Loop) -> Draft -> Polish -> Final Audit -> Visual Concept.
    """
    def __init__(self):
        super().__init__(name="ViralPostWorkflow")
        
        # 1. Input Processing & Audit
        self.add_step(InputAuditSkill()) # GATE 1
        self.add_step(FileLoaderSkill())
        self.add_step(VisualAnalysisSkill())
        
        # 2. Intelligence & Retrieval
        self.add_step(IntentParserSkill())
        self.add_step(InsightMinerSkill())
        self.add_step(StoryRetrievalSkill()) # Inject Personal Story
        
        # 3. Process Control (Loop)
        self.add_step(OutlineCheckSkill()) # GATE 2
        
        # 4. Creation
        self.add_step(DraftingSkill())
        self.add_step(PolishingSkill())
        
        # 5. Quality Control
        self.add_step(FinalAuditSkill()) # GATE 3
        
        # 6. Visual Concept
        self.add_step(VisualPrompterSkill())
