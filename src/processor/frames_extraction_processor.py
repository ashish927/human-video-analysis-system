import pickle
import cv2
from src.cache import cache
from src import logger
from src.processor.emotion_processor import crop_face, preprocess
from src.prediction.emotion.predictor import EmotionPredictor
from src.util.constants.cache_constant import *


log = logger.get_logger(__name__)


def process(request_meta_data, config, paths):
    try:
        cache.update(request_meta_data['session_id'], VIDEO_FRAMES_EXTRACTION_INTO_PKL_STARTED, True)
        log.info("Frame data extraction and emotion pkl creation started",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

        emotion_rows = []
        emotion_predictor = EmotionPredictor()

        cap = cv2.VideoCapture(paths['converted_video_path'])

        frame_width = int(cap.get(3))
        frame_height = int(cap.get(4))
        size = (frame_width, frame_height)
        fps = cap.get(cv2.CAP_PROP_FPS)
        activity_start_counter = 0.0
        with open(paths['video_metadata_pkl_path'], 'wb') as f:
            while True:
                success, image_frame = cap.read()
                if not success:
                    break
                    # If loading a video, use 'break' instead of 'continue'.

                original_img_copy = cv2.cvtColor(image_frame, cv2.COLOR_BGR2RGB)

                curr_frame = cap.get(cv2.CAP_PROP_POS_FRAMES)
                timestamp = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000

                activity_end_counter = activity_start_counter + 0.1

                if (curr_frame - 1) > 0:
                    activity_time = (curr_frame - 1) / round(fps)
                else:
                    activity_time = 0.0

                activity_end_time = curr_frame / round(fps)

                pickle.dump([request_meta_data['pwd_id'], request_meta_data['session_id'], curr_frame, timestamp,
                             activity_time, activity_end_time, None, fps, size], f)

                if config['emotion'] == 1:
                    emotion_prediction_for_frame(curr_frame, emotion_predictor, emotion_rows, original_img_copy)

                activity_start_counter = timestamp
            cap.release()
        with open(paths['emotion_pkl_file_path'], 'wb') as f:
            pickle.dump(emotion_rows, f)
        cache.update(request_meta_data['session_id'], EMOTION_PREDICTION_PKL_GENERATION_COMPLETED, True)

        cache.update(request_meta_data['session_id'], VIDEO_FRAMES_EXTRACTION_INTO_PKL_COMPLETED, True)
        log.info("Frame data extraction and emotion pkl creation completed ",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    except Exception as err:
        cache.update(request_meta_data['session_id'], VIDEO_FRAMES_EXTRACTION_INTO_PKL_FAILED, True)
        cache.update(request_meta_data['session_id'], EMOTION_PREDICTION_PKL_GENERATION_FAILED, True)
        log.error("Frame data extraction and emotion pkl creation failed error: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


def emotion_prediction_for_frame(curr_frame, emotion_predictor, emotion_rows, original_img_copy):
    emotion_result = ""
    face_detected, img = crop_face(original_img_copy)
    if face_detected:
        img = preprocess(img)
        emotion_result = emotion_predictor.prediction(img)
    emotion_row = [curr_frame, "EMOTION", emotion_result]
    emotion_rows.append(emotion_row)
