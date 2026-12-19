# Standard Library Imports
from contextlib import asynccontextmanager
from typing import Optional
from pathlib import Path
from datetime import datetime
# Third Party Imports
from dotenv import dotenv_values
from fastapi import FastAPI, Depends, Request, File, UploadFile, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
import uvicorn
# Local Imports
from adapters.aas.aas_templates import AasTemplates
from adapters.aas.basyx_client import BasyxAPIClient
from entrypoints.landing_page import get_landing_page
from entrypoints.security import m2m_check
from services.register_device import RegisterDeviceService
from services.register_fpga_design import RegisterFpgaDesignService
from services.job_next import JobNext
from services.job_id_next import JobIdNext
from services.job_result import JobResult

# Bootstrapping
class SSOTContext:
    """
    Custom Data Class to house and share information across the SSOT.
    """
    def __init__(self):
        # Bootstrapping Environment Values and Core/Utility Classes
        self.ssot_environment: dict = dotenv_values(".env")
        self.basyxclient: BasyxAPIClient = BasyxAPIClient(self.ssot_environment['BASYX_AAS_ENVIRONMENT'])
        self.aas_templates: AasTemplates = AasTemplates()

@asynccontextmanager
async def lifespan(app: FastAPI):
    ssot_context = SSOTContext()
    app.state.ssot_context = ssot_context
    # --- #
    yield     
    # --- #
    await app.state.ssot_context.basyxclient.close()

app = FastAPI(title="i40-SAFTCH", version="0.1.0", lifespan=lifespan)

def get_ssot_context(request: Request) -> SSOTContext:
    return request.app.state.ssot_context

# Routing
## Standard Routes & Health Check
@app.get("/", response_class=HTMLResponse)
def root(): # no check for m2m_token -> public service
    # print(f"[{datetime.now()}] [INFO] Main Page accessed!") -> debugging!
    return HTMLResponse(content=get_landing_page())

@app.get("/health")
async def health_check(): # no check for m2m_token -> public service
    print(f"[{datetime.now()}] [INFO] Health Check accesssed!") # fine for a health check to leave in place!
    return {"status": "ok", "service": "saftch-proxy"}

## AAS-Routing
@app.post("/register")
async def register_board(
    board_id: str,
    asset_type: str,
    ssot_context = Depends(get_ssot_context),
    token: str = Depends(m2m_check)
):
    print(f"[{datetime.now()}] [STAR-API] Register Board Request! Values: board_id:{board_id}; asset_type:{asset_type}")
    service = RegisterDeviceService()
    return await service.register_board(
        board_id,
        asset_type,
        ssot_context
    )

@app.post("/register_fpga_design")
async def register_fpga_design(
    design_name: str = Form(...),
    bitstream: UploadFile = File(...),
    hardwarehandoff: UploadFile = File(...),
    hiltest: UploadFile = File(...),
    additional_payload: Optional[UploadFile] = File(None),
    ssot_context = Depends(get_ssot_context),
    token: str = Depends(m2m_check)
):
    print(f"[{datetime.now()}] [STAR-API] Attempt to register new FPGA-Design: {design_name}")
    service = RegisterFpgaDesignService()
    files = {
        "bitstream": bitstream,
        "hwh": hardwarehandoff,
        "hiltest": hiltest
    }
    if additional_payload:
        files["payload"] = additional_payload

    return await service.register_design(
        design_name=design_name,
        files=files,
        ssot_context=ssot_context
    )

########## INTERNAL ROUTES FOR SELF ACCESS WITH FASTAPI
# https://merlinseela.de/saftch/aas/download_fpga_design/simple_adder_v01/design.bit

# While issue #16 was clear about putting all business logic out of main.py, this was left in for now. The download mechanisnm has issues e.g. m2m_check is commented out -> needs more precise planning
@app.get("/saftch/aas/download_fpga_design/{design_name}/{filename}")
async def download_fpga_file(
    design_name: str,
    filename: str,
    # token: str = Depends(m2m_check)
    ):
    print(f"[{datetime.now()}] [STAR-API] DOWNLOAD FPGA-Design: {design_name}! Download file: {filename}")
    file_path = Path("fpga_designs") / design_name / filename
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail=f"File {filename} not found for design {design_name}.")
    return FileResponse(path=file_path, filename=filename)

######### JOB ROUTEN
@app.get("/jobs/next")
async def get_next_job(
    ssot_context = Depends(get_ssot_context),
    token: str = Depends(m2m_check)
    ):
    print(f"[{datetime.now()}] [STAR-API] Consumer asking for new job!")
    service = JobNext()
    return await service.next_job(ssot_context)

@app.get("/jobs/{job_id}/artifacts")
async def get_job_artifacts(
    job_id: str, 
    token: str = Depends(m2m_check),
    ssot_context = Depends(get_ssot_context)
    ):
    service = JobIdNext()
    return await service.next_job_id(job_id, ssot_context)

@app.post("/jobs/{job_id}/result")
async def upload_job_result(
    job_id: str,
    result_file: UploadFile = File(...),
    token: str = Depends(m2m_check),
    ssot_context = Depends(get_ssot_context)
):
    service = JobResult()
    return await service.next_job_result(
        job_id,
        result_file,
        ssot_context
    )

# Main
if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)