from src import logger
import cv2
from src.util.file_operation import file_exists, write_csv_first_row, write_csv_row
import face_recognition as fr
import mediapipe as mp
import numpy as np
from src.cache import cache
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)

mp_face_detection = mp.solutions.face_detection


def crop_face(img, detection_index):
    """
    Helper function to detect whether a face is present in the given image
    and returns cropped image containing face alone.
    """
    with mp_face_detection.FaceDetection(min_detection_confidence=0.5) as face_detection:
        results = face_detection.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

    if results.detections:
        face_detected = True
        bb = results.detections[detection_index].location_data.relative_bounding_box
        xmin = np.abs(int((bb.xmin - 0.05) * img.shape[1]))
        ymin = np.abs(int((bb.ymin - 0.25) * img.shape[0]))
        width = np.abs(int((bb.width + 0.09) * img.shape[1]))
        height = np.abs(int((bb.height + 2.0) * img.shape[0]))
        cropped_image = img[ymin:ymin + height, xmin:xmin + width]
    else:
        face_detected = False
        cropped_image = img
    return face_detected, cropped_image


def get_pwd_image(request_meta_data, paths):
    cap = cv2.VideoCapture(paths['converted_video_path'])
    try:
        log.info("Extracting PWD image from video",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        while True:
            success, image = cap.read()
            if not success:
                break

            face_detected, img = crop_face(image, 0)
            if face_detected:
                cap.release()
                return img
        cap.release()

    except Exception as err:
        cap.release()
        log.error("Error during pwd image extraction: {} ".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


def pwd_identification_csv(request_meta_data, paths):
    cap = cv2.VideoCapture(paths['converted_video_path'])

    try:
        cache.update(request_meta_data['session_id'], PWD_IDENTIFICATION_CSV_GENERATION_STARTED, True)
        log.info("PWD identification csv generation started",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

        pwd_face_encoding = fr.face_encodings(get_pwd_image(request_meta_data, paths))[0]
        known_face_encodings = [pwd_face_encoding]

        if file_exists(paths['pwd_identification_csv_path']) is False:
            headers = ["frameNumber", "pwdPresence", "pwdFaceIndex"]
            write_csv_first_row(paths['pwd_identification_csv_path'], headers)

        while True:

            pwd_detected = False
            success, image = cap.read()
            frame_no = cap.get(cv2.CAP_PROP_POS_FRAMES)
            if not success:
                break

            with mp_face_detection.FaceDetection(
                    model_selection=1, min_detection_confidence=0.5) as face_detection:
                results = face_detection.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

                for face_no, detection in enumerate(results.detections):
                    face_detected, cropped_image = crop_face(image, face_no)
                    face_encoding = fr.face_encodings(cropped_image)[0]
                    matches = fr.compare_faces(known_face_encodings, face_encoding)
                    if matches[0]:
                        pwd_detected = True
                        row = [frame_no, 1, face_no]
                        write_csv_row(paths['pwd_identification_csv_path'], row)
                        break

            if pwd_detected is False:
                row = [frame_no, 0, 0]
                write_csv_row(paths['pwd_identification_csv_path'], row)
        cap.release()
        cache.update(request_meta_data['session_id'], PWD_IDENTIFICATION_CSV_GENERATION_COMPLETED, True)
        log.info("PWD identification csv generation completed",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    except Exception as err:
        cache.update(request_meta_data['session_id'], PWD_IDENTIFICATION_CSV_GENERATION_FAILED, True)
        cap.release()
        log.error("PWD identification csv generation failed for error: {} ".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
