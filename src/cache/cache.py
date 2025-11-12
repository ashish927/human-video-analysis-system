import redis
from src.util.constants.cache_constant import *
from src.configuration.settings import settings

# Uncomment this if your running application outside of docker
redis_connection_params = {
    'host': settings.REDIS_HOST,
    'port': settings.REDIS_PORT,
    'db': settings.REDIS_DATABASE_NAME
}
if settings.REDIS_PASSWORD:
    redis_connection_params['password'] = settings.REDIS_PASSWORD

redis_db = redis.StrictRedis(**redis_connection_params)


def initialize(key):
    parameters = {
        PWD_IDENTIFICATION_CSV_GENERATION_STARTED: False,
        PWD_IDENTIFICATION_CSV_GENERATION_COMPLETED: False,
        PWD_IDENTIFICATION_CSV_GENERATION_FAILED: False,
        INITIAL_VIDEO_FORMAT_CONVERSION_COMPLETED: False,
        INITIAL_VIDEO_FORMAT_CONVERSION_FAILED: False,
        INITIAL_AUDIO_EXTRACTION_COMPLETED: False,
        INITIAL_AUDIO_EXTRACTION_FAILED: False,
        MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_COMPLETED: False,
        MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_FAILED: False,
        MEDIAPIPE_HOLISTIC_CSV_LANDMARK_GENERATION_COMPLETED: False,
        MEDIAPIPE_HOLISTIC_CSV_LANDMARK_GENERATION_FAILED: False,
        MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_COMPLETED: False,
        MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_FAILED: False,
        OPENFACE_LANDMARK_CSV_GENERATION_COMPLETED: False,
        VIDEO_FRAMES_EXTRACTION_INTO_PKL_STARTED: False,
        VIDEO_FRAMES_EXTRACTION_INTO_PKL_COMPLETED: False,
        VIDEO_FRAMES_EXTRACTION_INTO_PKL_FAILED: False,
        SPEAK_RESULT_CSV_GENERATION_COMPLETED: False,
        EMOTION_PREDICTION_PKL_GENERATION_STARTED: False,
        EMOTION_PREDICTION_PKL_GENERATION_COMPLETED: False,
        EMOTION_PREDICTION_PKL_GENERATION_FAILED: False,
        HAND_GESTURE_PKL_GENERATION_STARTED: False,
        HAND_GESTURE_PKL_GENERATION_COMPLETED: False,
        HAND_GESTURE_PKL_GENERATION_FAILED: False,
        VISUAL_PREDICTION_PKL_GENERATION_STARTED: False,
        VISUAL_PREDICTION_PKL_GENERATION_COMPLETED: False,
        VISUAL_PREDICTION_PKL_GENERATION_FAILED: False,
        SPEAK_PREDICTION_PKL_GENERATION_STARTED: False,
        SPEAK_PREDICTION_PKL_GENERATION_COMPLETED: False,
        SPEAK_PREDICTION_PKL_GENERATION_FAILED: False,
        OPENFACE_AU_CSV_GENERATION_STARTED: False,
        OPENFACE_AU_CSV_GENERATION_COMPLETED: False,
        FINAL_VIDEO_CSV_GENERATION_STARTED: False,
        FINAL_VIDEO_CSV_GENERATION_COMPLETED: False,
        FINAL_VIDEO_CSV_GENERATION_FAILED: False,
        FINAL_VIDEO_FORMAT_CONVERSATION_STARTED: False,
        FINAL_VIDEO_FORMAT_CONVERSATION_COMPLETED: False,
        FINAL_VIDEO_FORMAT_CONVERSATION_FAILED: False,
        FINAL_VIDEO_AUDIO_MERGE_COMPLETED: False,
        FINAL_VIDEO_AUDIO_MERGE_FAILED: False,
        REMOVE_FILES: False,
        START_TIME: "",
        END_TIME: "",
        REQUEST_ID: ""
    }
    redis_db[key] = str(parameters)


def update(key, execution_parameters_key, execution_parameters_value):
    parameters = eval(redis_db.get(key))
    parameters.update({execution_parameters_key: execution_parameters_value})
    redis_db[key] = str(parameters)


def get(key):
    return eval(redis_db.get(key))


def get_key():
    redis_keys = redis_db.keys()
    if redis_keys:
        return redis_keys[0]
    return


def remove(key):
    try:
        redis_db.delete(key)
    except KeyError:
        print(f'Key {key} is not in the cache database')
