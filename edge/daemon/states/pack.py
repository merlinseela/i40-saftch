# Standard Library Imports
import traceback
# Third-Party Library Imports
# Local Imports
from core.context import JobContext
from core.enums import Status
from states.base import BaseState
from utils.ziparchives import pack

class PackState(BaseState):
    def execute(self, context: JobContext) -> Status:
        print(f"[I40-SAFTCH-DAEMON] Zipping results for Job: {context.current_job_id}...")
        context.logger.info("Zipping results...")
        try:
            files_to_pack = [context.workspace.get_path_log()]

            if context.workspace.get_path_additional_test_artifacts().exists():
                for item in context.workspace.get_path_additional_test_artifacts().rglob('*'):
                    if item.is_file():
                        files_to_pack.append(item)
            print("[I40-SAFTCH-DAEMON] Packing artifacts...")    
            pack(
                context.workspace.get_path_test_result_zip_archive(),
                files_to_pack
                )
            return Status.SUCCESS
        except Exception as e:
            print(f"[I40-SAFTCH-DAEMON] Packing failed: {e}")
            context.logger.error(f"Packing failed: {e}")
            context.logger.error(traceback.format_exc())
            return Status.RETRY