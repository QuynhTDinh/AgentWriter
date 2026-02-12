
from core.workflow_base import BaseWorkflow
from skills.file_loader_skill import FileLoaderSkill
from skills.brand_analyzer_skill import BrandAnalyzerSkill
from skills.brand_saver_skill import BrandSaverSkill

class BrandOnboardingWorkflow(BaseWorkflow):
    """
    Workflow to onboard a new Brand.
    Flow: Read Files -> Analyze Voice -> Save Profile.
    """
    def __init__(self):
        super().__init__(name="BrandOnboardingWorkflow")
        
        # 1. Input
        self.add_step(FileLoaderSkill())
        
        # 2. Analysis
        self.add_step(BrandAnalyzerSkill())
        
        # 3. Save
        self.add_step(BrandSaverSkill())
