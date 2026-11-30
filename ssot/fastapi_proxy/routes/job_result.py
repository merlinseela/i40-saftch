# Standard Library Imports
from base64 import urlsafe_b64decode
from datetime import datetime
from pathlib import Path
import shutil
# Third Party Imports
from fastapi import UploadFile
# Local Imports

class JobResult:
    async def next_job_result(self, job_id:str, result_file: UploadFile,ssot_context) -> dict:
        job_id = urlsafe_b64decode(job_id.encode('utf-8')).decode('utf-8') # immediatly overwrite to not let the base64 bleed into the proxy!
        print(f"[{datetime.now()}] [STAR-API] Daemon uploaded result for {job_id}")
        design_name = job_id.split("/")[-1]
        save_dir = Path("fpga_designs") / design_name
        save_dir.mkdir(parents=True, exist_ok=True)
        file_path = save_dir / result_file.filename # type: ignore -> Path can never be None. HilDaemon to deterministic!
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(result_file.file, buffer)
        base_url = ssot_context.ssot_environment["BASYX_AAS_ENVIRONMENT"] 
        download_url = f"{base_url}/download_fpga_design/{design_name}/{result_file.filename}"

        print(f"[{datetime.now()}] [STAR-API] Updating FPGA Deisgn ssubmodell {job_id}")
        target_sm_id = f"{job_id}/sm/FpgaDesign"
        await ssot_context.basyxclient.update_submodel_property_value_type_string(
            submodel_id=target_sm_id, 
            id_short="ResultZip", 
            new_value=download_url
        )

        print(f"[{datetime.now()}] [STAR-API] Updating Testsstatus ssubmodell to test clonluced {job_id}")
        target_sm_id = f"{job_id}/sm/TestStatus"
        await ssot_context.basyxclient.update_submodel_property_value_type_string(
            submodel_id=target_sm_id, 
            id_short="Status", 
            new_value="Test concluded"
        )

        return {"message": "Test result uploaded and AAS updated successfully!!!", "download_url": download_url}