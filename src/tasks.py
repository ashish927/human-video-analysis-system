import traceback

import dramatiq
from dramatiq.brokers.rabbitmq import RabbitmqBroker

from src import logger
from src.cache import cache
from src.data_preparation.strategy.identification.pwd_identification import pwd_identification_csv
from src.data_preparation.strategy.mediapipe.execution import IrisTracking, HolisticTracking
from src.data_preparation.strategy.mediapipe.execution import IrisTracking, HolisticTracking, HandTracking
from src.data_preparation.strategy.openface.execution import au_processing
from src.data_preparation.strategy.video.conversion import ffmpeg_audio_extraction, ffmpeg_video_conversion, final_ffmpeg_video_conversion, final_ffmpeg_audio_addition
from src.processor.emotion_processor import process as emotion_processor
from src.processor.frames_extraction_processor import process as video_frame_extraction
from src.processor.hand_gesture_processor import process as hand_gesture_processor
from src.processor.lip_processor import LipProcessor
from src.processor.openface_processor import process as au_final_csv
from src.processor.video_and_csv_generation_processor import process as video_and_csv_generation
from src.processor.visual_reaction_processor import process as visual_processor
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)

rabbitmq_broker = RabbitmqBroker(
    host="rabbit-mq",
    port=5672,
    heartbeat=1800,
    connection_attempts=5,
    blocked_connection_timeout=30,
)
dramatiq.set_broker(rabbitmq_broker)


@dramatiq.actor
def print_result(message_data, result):
    print(f"The result of message {message_data['message_id']} was {result}.")


@dramatiq.actor
def print_error(message_data, exception_data):
    print("message_data: " + str(message_data))
    print("exception_data: " + str(exception_data))


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def video_pre_processing(request_meta_data, paths, input_video_path):
    try:
        ffmpeg_video_conversion(request_meta_data, input_video_path, paths['converted_video_path'])
        # extract audio from converted_video_path
        ffmpeg_audio_extraction(request_meta_data, paths['converted_video_path'], paths['extracted_audio_path'])
    except Exception as err:
        log.error("Error occurred during video_conversion: {}".format(err),
                  extra={"request_id": cache.get(cache.get_key()).get('REQUEST_ID')})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def pwd_identification_csv_generation(request_meta_data, paths):
    try:
        pwd_identification_csv(request_meta_data, paths)
    except Exception as err:
        log.error("Error occurred during pwd identification csv generation: {}".format(err),
                  extra={"request_id": cache.get(cache.get_key()).get('REQUEST_ID')})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="post-process-q")
def final_video_processing(request_meta_data, paths):
    try:
        final_ffmpeg_video_conversion(request_meta_data, paths)
        # Add audio to final video
        final_ffmpeg_audio_addition(request_meta_data, paths)

    except Exception as err:
        cache.update(request_meta_data['session_id'], FINAL_VIDEO_FORMAT_CONVERSATION_FAILED, True)
        traceback.print_exc()
        log.error(
            "Error occurred during final_video_conversion: {}".format(err),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def mediapipe_iris_tracking_landmark_generation(request_meta_data, paths):
    try:
        IrisTracking().run(request_meta_data, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_FAILED, True)
        traceback.print_exc()
        log.error(
            "Error occurred during mediapipe_iris_tracking_landmark_generation: {}".format(err),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def mediapipe_holistic_landmark_generation(request_meta_data, paths):
    try:
        HolisticTracking().run(request_meta_data, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], MEDIAPIPE_HOLISTIC_CSV_LANDMARK_GENERATION_FAILED, True)
        traceback.print_exc()
        log.error(
            "Error occurred during mediapipe_holistic_landmark_generation: {}".format(err),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def mediapipe_hand_landmark_generation(request_meta_data, paths):
    try:
        HandTracking().run(request_meta_data, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_FAILED, True)
        traceback.print_exc()
        log.error(
            "Error occurred during mediapipe_hand_landmark_generation: {}".format(err),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def openface_au_processing(request_meta_data, paths):
    try:
        au_processing(request_meta_data, paths)
    except Exception as err:
        log.error("Error occurred during openface_au_processing: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="process-q")
def openface_au_final_csv(request_meta_data, paths):
    try:
        au_final_csv(request_meta_data, paths)
    except Exception as err:
        log.error("Error occurred during openface_au_final_csv: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="pre-process-q")
def frame_data_extraction_and_emotion_prediction(request_meta_data, config, paths):
    try:
        video_frame_extraction(request_meta_data, config, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], VIDEO_FRAMES_EXTRACTION_INTO_PKL_FAILED, True)
        log.error("Error occurred during video_frame_extraction: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="process-q")
def emotion_prediction_processing(request_meta_data, output_pkl_path, video_frames_pkl_file_path):
    try:
        emotion_processor(request_meta_data, output_pkl_path, video_frames_pkl_file_path)
    except Exception as err:
        cache.update(request_meta_data['session_id'], EMOTION_PREDICTION_PKL_GENERATION_FAILED, True)
        log.error("Error occurred for during emotion_prediction_processing: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="process-q")
def hand_gesture_prediction_processing(request_meta_data, paths):
    try:
        hand_gesture_processor(request_meta_data, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], HAND_GESTURE_PKL_GENERATION_FAILED, True)
        log.error("Error occurred during hand_gesture_prediction_processing: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="process-q")
def visual_prediction_processing(request_meta_data, paths):
    try:
        visual_processor(request_meta_data, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], VISUAL_PREDICTION_PKL_GENERATION_FAILED, True)
        log.error("Error occurred during visual_prediction_processing: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="process-q")
def speak_prediction_processing(request_meta_data, paths):
    try:
        LipProcessor().process(request_meta_data, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], SPEAK_PREDICTION_PKL_GENERATION_FAILED, True)
        log.error("Error occurred during speak_prediction_processing: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="post-process-q")
def final_video_csv_generation(request_meta_data, config, paths):
    try:
        video_and_csv_generation(request_meta_data, config, paths)
    except Exception as err:
        cache.update(request_meta_data['session_id'], FINAL_VIDEO_CSV_GENERATION_FAILED, True)
        log.error("Error occurred during final_video_csv_generation: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


@dramatiq.actor(max_retries=0, time_limit=18000000, queue_name="process-q")
def update_process_status(key, execution_parameters_key, execution_parameters_value):
    try:
        cache.update(key, execution_parameters_key, execution_parameters_value)
    except Exception as err:
        log.error("Error occurred during update_process_status: {}".format(err),
                  extra={"request_id": cache.get(cache.get_key()).get('REQUEST_ID')})
