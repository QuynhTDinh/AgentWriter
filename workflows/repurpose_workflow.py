
from core.workflow_base import BaseWorkflow
from skills.file_loader_skill import FileLoaderSkill
from skills.summarizer_skill import SummarizerSkill
from skills.remix_skill import RemixSkill

class RepurposeWorkflow(BaseWorkflow):
    """
    Workflow for Content Repurposing (One source -> Many posts).
    Flow: Read -> Summarize -> Remix (Twitter, LinkedIn, FB).
    """
    def __init__(self):
        super().__init__(name="RepurposeWorkflow")
        
        # 1. Input & Summary
        self.add_step(FileLoaderSkill())
        self.add_step(SummarizerSkill())
        
        # 2. Generation
        self.add_step(RemixSkill())
