# Standard Imports
from pathlib import Path
# Third Party Imports
# Local Imports

class AasTemplates:

    def __init__(self):
        self._path_templates_dir = (Path(__file__).resolve().parent) / "static_aas_templates"
        
        # IDTA 02006-3-0-1_Template_Digital Nameplate
        # https://github.com/admin-shell-io/submodel-templates/tree/main/published/Digital%20nameplate/3/0/1
        self._nameplate_id = "https://admin-shell.io/idta/SubmodelTemplate/DigitalNameplate/3/0"
        self._nameplate_json = "idta_02006_3_0_1_template_digital_nameplate.json"

        # saftch BoardStatus
        self._boardstatus_id = "https://example.com/ids/sm/4593_1170_1162_0355"
        
        # saftch FPGADesign
        self._fpgadesign_id = "https://example.com/ids/sm/2200_2170_1162_1095"

        # saftch TestStatus
        self._teststatus_id = "https://example.com/ids/sm/4472_5170_1162_0073"

# VALIDATOR
    def _get_validated_path(self, filename: str) -> Path:
        absolute_path = self._path_templates_dir / filename
        if not absolute_path.exists():
            raise FileNotFoundError(f"AAS-Template missing at guaranteed absolute path: {absolute_path}")
        return absolute_path

# GETTER - IDTA 02006-3-0-1_Template_Digital Nameplate
    def get_id_sm_nameplate(self) -> str:
        return self._nameplate_id
    def get_json_nameplate_path(self) -> Path:
        return self._get_validated_path(self._nameplate_json)

# GETTER - saftch BoardStatus
    def get_id_sm_boardstatus(self) -> str:
        return self._boardstatus_id

# GETTER - saftch FPGADesign
    def get_id_sm_fpgadesign(self) -> str:
        return self._fpgadesign_id

# GETTER - saftch TestStatus
    def get_id_sm_teststatus(self) -> str:
        return self._teststatus_id