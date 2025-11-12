from src.prediction.emotion.predictor import EmotionPredictor
import cv2
import pickle
from src.cache import cache
from src import logger
import numpy as np
import mediapipe as mp
import traceback
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)

mp_face_detection = mp.solutions.face_detection


def preprocess(img):
    """
    Helper function to resize a given image
    """
    img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    img = cv2.resize(img, (48, 48), interpolation=cv2.INTER_AREA)
    img = img.reshape((1, 48, 48, 1))
    img = img.astype(np.float32)
    img = img / 255.0

    return img


def crop_face(img):
    """
    Helper function to detect whether a face is present in the given image
    and returns cropped image containing face alone.
    """
    with mp_face_detection.FaceDetection(
            model_selection=1, min_detection_confidence=0.5) as face_detection:
        results = face_detection.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    if results.detections:
        face_detected = True
        bb = results.detections[0].location_data.relative_bounding_box
        xmin = np.abs(int(bb.xmin * img.shape[1]))
        ymin = np.abs(int(bb.ymin * img.shape[0]))
        width = np.abs(int(bb.width * img.shape[1]))
        height = np.abs(int(bb.height * img.shape[0]))
        cropped_image = img[ymin:ymin + height, xmin:xmin + width]
    else:
        face_detected = False
        cropped_image = img
    return face_detected, cropped_image


def process(request_meta_data, output_pkl_path, video_frames_pkl_path):
    try:
        log.info("Emotion prediction started",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        rows = []
        result = ""
        emotion_predictor = EmotionPredictor()
        with open(video_frames_pkl_path, "rb") as file:
            while True:
                try:
                    frame_data = pickle.load(file)
                    # log.info(frame_data[2])
                    original_img_copy = cv2.cvtColor(frame_data[6], cv2.COLOR_BGR2RGB)
                    # frame data: [pwd_id, session_id, curr_frame, timestamp, activity_start_counter,
                    # activity_end_counter, imgFrame]
                    face_detected, img = crop_face(original_img_copy)
                    # log.info("Face detected true:{}".format(face_detected))
                    if face_detected:
                        img = preprocess(img)
                        result = emotion_predictor.prediction(img)
                    emotion_row = [frame_data[2], "EMOTION", result]
                    rows.append(emotion_row)
                except EOFError:
                    break

        with open(output_pkl_path, 'wb') as f:
            pickle.dump(rows, f)
        cache.update(request_meta_data['session_id'], EMOTION_PREDICTION_PKL_GENERATION_COMPLETED, True)
        log.info("Emotion pkl creation completed",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    except Exception as err:
        cache.update(request_meta_data['session_id'], EMOTION_PREDICTION_PKL_GENERATION_FAILED, True)
        log.error("Emotion pkl creation failed for error: {} ".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        traceback.print_exc()
