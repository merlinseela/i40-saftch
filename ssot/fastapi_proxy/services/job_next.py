# Standard Library Imports
from datetime import datetime
from base64 import urlsafe_b64encode
# Third Party Imports
# Local Imports

class JobNext:
    async def next_job(self, ssot_context) -> dict:
        all_shells = await ssot_context.basyxclient.get_all_shells()
        # print(all_shells) -> debugging
        for shell in all_shells:
            asset_type = shell.get("assetInformation", {}).get("assetType", "")
            if asset_type != "FPGA Design SAFTCH":
                continue
            aas_id = shell.get("id")
            target_sm_id = f"{aas_id}/sm/TestStatus"
            sm_data = await ssot_context.basyxclient.get_submodel(target_sm_id)
            # print(sm_data) -> debugging
            current_status = None
            for sme in sm_data.get("submodelElements", []):
                # print(sme) -> debugging
                # print(sme.get("idShort")) -> debugging
                if sme.get("idShort") == "Status":
                    current_status = sme.get("value")
                    break
            if current_status == "n/a":
                print(f"[{datetime.now()}] [STAR-API] Job available! with id: {aas_id}")
                aas_id_base64 = urlsafe_b64encode(aas_id.encode('utf-8')).decode('utf-8') # encode to safe_base64 for safe M2M-Communitcation!
                return {"job_id": aas_id_base64, "message": "Pending job found"}
        print(f"[{datetime.now()}] [STAR-API] No Job available!!")
        return {"message": "No pending jobs available", "job_id": None}