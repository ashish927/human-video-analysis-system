import requests
from src.cache import cache
from src import logger
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


def notify(request_meta_data, notify_url, status, execution_parameters):
    cache_status, process_status = get_process_status(execution_parameters)

    if status is None:
        status = cache_status
    notify_request = {'pwd_id': request_meta_data['pwd_id'], 'session_id': request_meta_data['session_id'],
                      'request_id': request_meta_data['request_id'], 'status': status, 'process_status': process_status}
    result = requests.post(url=notify_url, json=notify_request)
    log.info("Notify to node sever with request:{}  response_status_code:{}".format(notify_request, result.status_code),
             extra={"request_id": cache.get(request_meta_data['session_id']).get('REQUEST_ID')})


def get_process_status(execution_parameters):
    complete_count, failed_count, speak, emotion, visual, hand_gesture = get_process_status_and_count(
        execution_parameters)

    process_status = {
        'speak': speak,
        'emotion': emotion,
        'visual': visual,
        'hand_gesture': hand_gesture,
    }

    if failed_count == 0 and complete_count == 0:
        status = "failed"
    elif failed_count == 4 and complete_count == 0:
        status = "failed"
    elif failed_count == 0 and complete_count == 4:
        status = "complete"
    elif (0 < failed_count < 4) and (0 < complete_count < 4):
        status = "partial"
    else:
        status = "failed"

    return status, process_status


def get_process_status_and_count(execution_parameters):
    failed_count, complete_count = 0, 0
    speak, emotion, visual, hand_gesture = None, None, None, None

    if execution_parameters.get(SPEAK_PREDICTION_PKL_GENERATION_FAILED):
        speak = 'failed'
        failed_count = failed_count + 1
    if execution_parameters.get(SPEAK_PREDICTION_PKL_GENERATION_COMPLETED):
        speak = 'complete'
        complete_count = complete_count + 1
    if execution_parameters.get(EMOTION_PREDICTION_PKL_GENERATION_FAILED):
        emotion = 'failed'
        failed_count = failed_count + 1
    if execution_parameters.get(EMOTION_PREDICTION_PKL_GENERATION_COMPLETED):
        emotion = 'complete'
        complete_count = complete_count + 1
    if execution_parameters.get(VISUAL_PREDICTION_PKL_GENERATION_FAILED):
        visual = 'failed'
        failed_count = failed_count + 1
    if execution_parameters.get(VISUAL_PREDICTION_PKL_GENERATION_COMPLETED):
        visual = 'complete'
        complete_count = complete_count + 1
    if execution_parameters.get(HAND_GESTURE_PKL_GENERATION_FAILED):
        hand_gesture = 'failed'
        failed_count = failed_count + 1
    if execution_parameters.get(HAND_GESTURE_PKL_GENERATION_COMPLETED):
        hand_gesture = 'complete'
        complete_count = complete_count + 1
    return complete_count, failed_count, speak, emotion, visual, hand_gesture
