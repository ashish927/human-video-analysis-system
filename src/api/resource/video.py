import re
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Header
from pydantic import Required

from src import scheduler
from src.api.model.request_models import RequestMetaData, VideoRequest
from src.api.service.video_reaction_analysis_execution import pre_process_execution, processes_execution, \
    post_processes_execution
from src.tasks import *
from src.util.file_operation import get_required_paths

log = logger.get_logger(__name__)
video_format_list = ['.webm', '.mp4']

video = APIRouter(
    prefix="/video",
    tags=["video"],
    responses={404: {"description": "Not found"}},
)


@video.get("/get-cache-status")
async def get_cache_status():
    return {'success': True, 'has_active_process': True if cache.get_key() else False}

@video.post("/start-analysis-process")
async def process(video_request: VideoRequest, request_id: str = Header(Required), session_id: str = Header(Required),
                  pwd_id: str = Header(Required)):
    request_meta_data = RequestMetaData(request_id=request_id, session_id=session_id, pwd_id=pwd_id).to_dict()
    log.info("Request data: {}, {}".format(request_meta_data, VideoRequest),
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

    cache.initialize(session_id)
    cache.update(session_id, "REQUEST_ID", request_meta_data['request_id'])
    submit_jobs(request_meta_data, video_request.input_video_path, video_request.output_dir_path,
                video_request.configuration)
    return {"message": "video:{} has been successfully submitted for processing".format(video_request.input_video_path)}


def submit_jobs(request_meta_data, input_video_path, output_dir_path, config):
    log.info("Video processing started...",
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    video_name = re.sub(r"\.[^.]+$", "", Path(input_video_path).name)

    paths = get_required_paths(output_dir_path, video_name, request_meta_data['request_id'])

    cache.update(request_meta_data['session_id'], 'START_TIME', str(datetime.now()))

    # video pre processing
    video_pre_processing.send_with_options(
        args=(request_meta_data, paths, input_video_path),
        on_failure=print_error
    )

    scheduler.add_background_jobs(request_meta_data, pre_process_execution, request_meta_data, config.execution,
                                  paths, input_video_path)
    scheduler.add_background_jobs(request_meta_data, processes_execution, request_meta_data, config.execution, paths)
    scheduler.add_background_jobs(request_meta_data, post_processes_execution, request_meta_data, config.notification)


