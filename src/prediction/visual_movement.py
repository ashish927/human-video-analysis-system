from src.util.landmark_util import *
from src import logger

log = logger.get_logger(__name__)


def check_look_left_right_up_down(request_meta_data, frame_number, face_and_iris_landmarks):
    center, look_left, look_right, look_up, look_down = '', '', '', '', ''
    try:
        face_and_iris_row = face_and_iris_landmarks[face_and_iris_landmarks["frameNumber"] == frame_number]
        if face_and_iris_row.empty is False and (face_and_iris_row["facePresence"].values[0] == "Yes") and (
                face_and_iris_row["irisPresence"].values[0] == "Yes"):

            left_right_ratio = get_left_and_right_ratio(face_and_iris_row)

            up_down_ratio = get_up_and_down_ratio(face_and_iris_row)

            if up_down_ratio < 0.55:
                look_down = "LOOK_DOWN"
            elif up_down_ratio > 0.95:
                look_up = "LOOK_UP"
            elif left_right_ratio > 1.5:
                look_left = "LOOK_LEFT"
            elif left_right_ratio < 0.6:
                look_right = "LOOK_RIGHT"
            else:
                center = "FACING_CENTER"

    except Exception as err:
        log.error("visual movement failed:" + str(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        pass
    return [center, look_left, look_right, look_up, look_down]


def get_left_and_right_ratio(face_and_iris_row):
    nose_brigde = np.array([face_and_iris_row["x6"].values[0], face_and_iris_row["y6"].values[0],
                            face_and_iris_row["z6"].values[0]])
    right_eye = np.array([face_and_iris_row["x145"].values[0], face_and_iris_row["y145"].values[0],
                          face_and_iris_row["z145"].values[0]])
    left_eye = np.array([face_and_iris_row["x374"].values[0], face_and_iris_row["y374"].values[0],
                         face_and_iris_row["z0"].values[0]])
    ratio = find_left_and_right_ratio(left_eye, right_eye, nose_brigde)
    return ratio


def get_up_and_down_ratio(face_and_iris_row):
    lower_point = np.array([face_and_iris_row["x164"].values[0], face_and_iris_row["y164"].values[0],
                            face_and_iris_row["z164"].values[0]])
    middle_point = np.array([face_and_iris_row["x5"].values[0], face_and_iris_row["y5"].values[0],
                             face_and_iris_row["z5"].values[0]])
    upper_point = np.array([face_and_iris_row["x9"].values[0], face_and_iris_row["y9"].values[0],
                            face_and_iris_row["z9"].values[0]])
    ratio = find_up_and_down_ratio(upper_point, middle_point, lower_point)
    return ratio
