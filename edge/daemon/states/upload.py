# Standard Library Imports
import time
import traceback
# Third-Party Library Imports
# Local Imports
from core.context import JobContext
from core.enums import Status
from states.base import BaseState

class UploadState(BaseState):
    def execute(self, context: JobContext) -> Status:
        print(f"[I40-SAFTCH-DAEMON] Uploading results for Job: {context.current_job_id}...")
        context.logger.info("Sending results...")
        try:
            print("[I40-SAFTCH-DAEMON] Pushing test artifact archive to Server...")
            context.api_client.upload_job_results(
                context.current_job_id,
                context.workspace.get_path_test_result_zip_archive()
                )
            print("[I40-SAFTCH-DAEMON] Upload successful.")
            return Status.SUCCESS
            
        except Exception as e:
            print(f"[I40-SAFTCH-DAEMON] Upload failed: {e}. Retrying in {context.daemon_environment['REST_RETRY_TIME']} seconds...")
            context.logger.error(f"Upload failed: {e}. Retrying...")
            context.logger.error(traceback.format_exc())
            time.sleep(int(context.daemon_environment['REST_RETRY_TIME']))
            return Status.RETRY