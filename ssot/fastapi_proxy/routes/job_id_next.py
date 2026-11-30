# Standard Library Imports
from datetime import datetime
from base64 import urlsafe_b64decode
import io
import os # leave in place when debugging starlette.BackgroundTask
import zipfile
# Third Party Imports
import httpx
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
# Local Imports

class JobIdNext:
    async def next_job_id(self, job_id: str, ssot_context) -> FileResponse:
        job_id = urlsafe_b64decode(job_id.encode('utf-8')).decode('utf-8') # immediatly overwrite to not let the base64 bleed into the proxy!
        print(f"[{datetime.now()}] [STAR-API] Daemon requested artifacts for {job_id}")
        target_sm_id = f"{job_id}/sm/FpgaDesign"
        sm_data = await ssot_context.basyxclient.get_submodel(target_sm_id)
        
        elements = {}
        for sme in sm_data.get("submodelElements", []):
            id_short = sme.get("idShort")
            value = sme.get("value")
            elements[id_short] = value
        
        async with httpx.AsyncClient() as client:
            with zipfile.ZipFile("/tmp/package.zip", 'w', zipfile.ZIP_DEFLATED) as zipf:
                if elements.get("FileBitstream"):
                    resp = await client.get(elements.get("FileBitstream"))  # type: ignore -> can not be None or Submodel is corrupt!
                    resp.raise_for_status()
                    zipf.writestr("design.bit", resp.content)
                if elements.get("FileHardwareHandoff"):
                    print(elements.get("FileHardwareHandoff"))
                    resp = await client.get(elements.get("FileHardwareHandoff")) # type: ignore -> can not be None or Submodel is corrupt!
                    resp.raise_for_status()
                    zipf.writestr("design.hwh", resp.content)
                if elements.get("HilTestPythonScript"):
                    resp = await client.get(elements.get("HilTestPythonScript")) # type: ignore -> can not be None or Submodel is corrupt!
                    resp.raise_for_status()
                    zipf.writestr("hil_test.py", resp.content)
                if elements.get("AdditionalPayloadZip"):
                    if elements.get("AdditionalPayloadZip") == "n/a":
                        pass
                    else:
                        resp = await client.get(elements.get("AdditionalPayloadZip")) # type: ignore -> can not be None or Submodel is corrupt!
                        resp.raise_for_status()
                        payload_zip = zipfile.ZipFile(io.BytesIO(resp.content))
                        for file_info in payload_zip.infolist():
                            extracted_content = payload_zip.read(file_info.filename)
                            zipf.writestr(f"additional_payloads/{file_info.filename}", extracted_content)

        print(f"[{datetime.now()}] [STAR-API] Updating Testsstatus ssubmodell too Running {job_id}")
        target_sm_id = f"{job_id}/sm/TestStatus"
        await ssot_context.basyxclient.update_submodel_property_value_type_string(
            submodel_id=target_sm_id, 
            id_short="Status", 
            new_value="running"
        )

        return FileResponse(
            path="/tmp/package.zip",
            media_type="application/zip",
            filename="package.zip",
            background=BackgroundTask(os.remove, "/tmp/package.zip") # comment out for inspecting the file produced -> debugging
        )