# Standard Imports
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol
# Third Party Imports
from basyx.aas import model
# Local Imports

class SubmodelTemplates(StrEnum):
    DIGITAL_NAMEPLATE = "digital_nameplate"
    BOARD_STATUS = "board_status"
    FPGA_DESIGN = "fpga_design"
    TEST_STATUS = "test_status"

@dataclass(frozen=True)
class SubmodelTemplateSpecification:
    filename: str
    template_submodel_id: str

class SubmodelTemplateRepository(Protocol):
    def instantiate(self, template: SubmodelTemplates, instance_id: str) -> model.Submodel:
        ...

class AasJsonTemplateRepository:
    def __init__(self) -> None:
        self.template_repository: dict = {
            # https://github.com/admin-shell-io/submodel-templates/tree/main/published/Digital%20nameplate/3/0/1
            SubmodelTemplates.DIGITAL_NAMEPLATE: SubmodelTemplateSpecification(
                filename = "idta_02006_3_0_1_template_digital_nameplate.json",
                template_submodel_id = "https://admin-shell.io/idta/SubmodelTemplate/DigitalNameplate/3/0"
            ),
            # i40-saftch BoardStatus
            SubmodelTemplates.BOARD_STATUS: SubmodelTemplateSpecification(
                filename = "",
                template_submodel_id = "https://example.com/ids/sm/4593_1170_1162_0355"
            ),
            # i40-saftch FPGADesign
            SubmodelTemplates.FPGA_DESIGN: SubmodelTemplateSpecification(
                filename = "",
                template_submodel_id = "https://example.com/ids/sm/2200_2170_1162_1095"
            ),
            # saftch TestStatus
            SubmodelTemplates.TEST_STATUS: SubmodelTemplateSpecification(
                filename = "",
                template_submodel_id = "https://example.com/ids/sm/4472_5170_1162_0073" 
            )
        }
