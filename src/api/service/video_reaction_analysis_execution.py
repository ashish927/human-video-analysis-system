from src import scheduler
from src.api.model.request_models import ExecutionConfiguration
from src.rules.pre_execution_rule import PreExecutionRule
from src.tasks import *
from src.cache import cache
from datetime import datetime
from src.util.file_operation import remove_files_except_final_result
from src.api.service.notify_api import notify
from src.rules.base_execution_rule import BaseExecutionRule
from src.rules.final_video_execution_rule import FinalVideoGenerationExecutionRule, FinalVideoConversionExecutionRule
from src.rules.hand_gesture_execution_rule import HandGestureExecutionRule
from src.rules.notify_execution_rule import NotifyFailedExecutionRule, NotifyCompleteExecutionRule
from src.rules.openface_execution_rule import OpenfaceExecutionRule
from src.rules.remove_files_execution_rule import RemoveFilesExecutionRule
from src.rules.speak_execution_rule import SpeakExecutionRule
from src.rules.visual_execution_rule import VisualExecutionRule
from src import logger

log = logger.get_logger(__name__)


def pre_process_execution(request_meta_data, config: ExecutionConfiguration, paths, input_video_path):
    execution_parameters = cache.get(request_meta_data['session_id'])

    log.info("Process status for status:{}".format(execution_parameters),
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

    if PreExecutionRule().should_run(config, execution_parameters):

        if execution_parameters.get('VIDEO_FRAMES_EXTRACTION_INTO_PKL_STARTED') is False:
            frame_data_extraction_and_emotion_prediction.send_with_options(
                args=(request_meta_data, config.to_dict(), paths),
                on_failure=print_error
            )

        if execution_parameters.get('PWD_IDENTIFICATION_CSV_GENERATION_STARTED') is False:
            pwd_identification_csv_generation.send_with_options(
                args=(request_meta_data, paths),
                on_failure=print_error
            )

        if (config.visual == 1 or config.speak == 1 or config.hand_gesture == 1) \
                and execution_parameters.get(PWD_IDENTIFICATION_CSV_GENERATION_COMPLETED):
            scheduler.remove_background_jobs(request_meta_data, pre_process_execution)
            mediapipe_iris_tracking_landmark_generation.send_with_options(
                args=(request_meta_data, paths),
                on_failure=print_error
            )

            mediapipe_holistic_landmark_generation.send_with_options(
                args=(request_meta_data, paths),
                on_failure=print_error
            )

            mediapipe_hand_landmark_generation.send_with_options(
                args=(request_meta_data, paths),
                on_failure=print_error
            )

        if config.openface == 1:
            openface_au_processing.send_with_options(
                args=(request_meta_data, paths),
                on_failure=print_error
            )


def processes_execution(request_meta_data, config: ExecutionConfiguration, paths):
    execution_parameters = cache.get(request_meta_data['session_id'])
    log.info("Process status for status:{}".format(execution_parameters),
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

    if BaseExecutionRule().should_run(config, execution_parameters):

        if HandGestureExecutionRule().should_run(config, execution_parameters):
            hand_gesture_prediction_processing.send_with_options(
                args=(request_meta_data, paths)
            )
            cache.update(request_meta_data['session_id'], HAND_GESTURE_PKL_GENERATION_STARTED, True)

        if VisualExecutionRule().should_run(config, execution_parameters):
            visual_prediction_processing.send_with_options(
                args=(request_meta_data, paths)
            )
            cache.update(request_meta_data['session_id'], VISUAL_PREDICTION_PKL_GENERATION_STARTED, True)

        if OpenfaceExecutionRule().should_run(config, execution_parameters):
            openface_au_final_csv.send_with_options(
                args=(request_meta_data, paths)
            )
            cache.update(request_meta_data['session_id'], OPENFACE_AU_CSV_GENERATION_STARTED, True)

        if SpeakExecutionRule().should_run(config, execution_parameters):
            speak_prediction_processing.send_with_options(
                args=(request_meta_data, paths)
            )
            cache.update(request_meta_data['session_id'], SPEAK_PREDICTION_PKL_GENERATION_STARTED, True)

        if FinalVideoGenerationExecutionRule().should_run(config, execution_parameters):
            final_video_csv_generation.send_with_options(
                args=(
                    request_meta_data, config.to_dict(), paths)
            )
            cache.update(request_meta_data['session_id'], FINAL_VIDEO_CSV_GENERATION_STARTED, True)

        if FinalVideoConversionExecutionRule().should_run(config, execution_parameters):
            final_video_processing.send_with_options(
                args=(request_meta_data, paths)
            )
            # final_audio_addition
            cache.update(request_meta_data['session_id'], FINAL_VIDEO_FORMAT_CONVERSATION_STARTED, True)

        if RemoveFilesExecutionRule().should_run(config, execution_parameters):
            remove_files_except_final_result(list(paths.values()))
            # remove_dir(open_face_output_dir)
            cache.update(request_meta_data['session_id'], REMOVE_FILES, True)
            cache.update(request_meta_data['session_id'], END_TIME, str(datetime.now()))


def post_processes_execution(request_meta_data, config):
    execution_parameters = cache.get(request_meta_data['session_id'])

    if NotifyFailedExecutionRule().should_run(execution_parameters):
        update_cache_and_scheduler(request_meta_data)
        if config.notify == 1:
            notify(request_meta_data, config.notify_url, "failed", execution_parameters)

    if NotifyCompleteExecutionRule().should_run(execution_parameters):
        update_cache_and_scheduler(request_meta_data)
        if config.notify == 1:
            notify(request_meta_data, config.notify_url, None, execution_parameters)


def update_cache_and_scheduler(request_meta_data):
    scheduler.remove_background_jobs(request_meta_data, processes_execution, post_processes_execution)
    cache.remove(request_meta_data['session_id'])
