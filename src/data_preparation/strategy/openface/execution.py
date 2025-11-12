import subprocess

from src import logger
from src.cache import cache
from src.configuration.settings import settings
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


def au_processing(request_meta_data, paths):
    log.info("Openface processing started ...",
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    face_landmark_vid_multi_path = settings.OPENFACE_EXECUTION_APP_LOCATION

    process_result = subprocess.run(
        [face_landmark_vid_multi_path, "-f", paths['converted_video_path'], "-out_dir", paths['open_face_output_dir']])
    cache.update(request_meta_data['session_id'], OPENFACE_LANDMARK_CSV_GENERATION_COMPLETED, True)
    log.info("Openface processing completed successfully",
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
