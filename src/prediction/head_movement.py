from src.util.landmark_util import *
import math
from src import logger
from src.prediction.visual_movement import get_left_and_right_ratio

log = logger.get_logger(__name__)


class HeadMovement:
    def __init__(self):
        self.predicted_status_list = []

    def check_head_rhythm(self, request_meta_data, frame_number, fps, face_and_iris_landmarks):
        try:
            face_and_iris_row = face_and_iris_landmarks[face_and_iris_landmarks["frameNumber"] == frame_number]
            if face_and_iris_row.empty is False and (face_and_iris_row["facePresence"].values[0] == "Yes") and (
                    face_and_iris_row["irisPresence"].values[0] == "Yes"):

                if not self.predicted_status_list:
                    self.predicted_status_list = [0] * (fps * 3)

                left_right_ratio = get_left_and_right_ratio(face_and_iris_row)

                if left_right_ratio < 0.6:
                    look_left = "LOOK_LEFT"
                    val = 1
                elif left_right_ratio > 1.5:
                    look_right = "LOOK_RIGHT"
                    val = 2
                else:
                    center = "FACING_CENTER"
                    val = 0

                self.predicted_status_list.append(val)
                self.predicted_status_list.pop(0)

                result = rhythm_prediction(self.predicted_status_list)
                return result

        except Exception as err:
            log.error("Head rhythm failed:" + str(err),
                      extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
            pass


def rhythm_prediction(curr_list):
    """
    helper function to calculate distribution and find_ratio
    rhythms
    array index of counts : 0 - normal, 1 - left, 2 - right
    """
    unique, counts = np.unique(curr_list, return_counts=True)
    counts = counts / len(curr_list)
    count_dict = dict(zip(unique, counts))
    s1 = set([1, 2])
    if not s1.issubset(count_dict.keys()):  # check if both looking left and right are present
        return False
    if (count_dict[1] > 0.2) and (count_dict[2] > 0.2):
        return True
    return False


def get_head_nose_chin_ratio(frame_number, face_and_iris_landmarks):
    fRow = face_and_iris_landmarks[face_and_iris_landmarks["frameNumber"] == frame_number]
    l1 = math.sqrt((fRow['x152'] - fRow['x94']) ** 2 + (fRow['y152'] - fRow['y94']) ** 2)
    l2 = math.sqrt((fRow['x10'] - fRow['x94']) ** 2 + (fRow['y10'] - fRow['y94']) ** 2)
    head_nose_ratio = l1 / l2

    l3 = math.sqrt((fRow['x152'] - fRow['x369']) ** 2 + (fRow['y152'] - fRow['y369']) ** 2)
    l4 = math.sqrt((fRow['x152'] - fRow['x140']) ** 2 + (fRow['y151'] - fRow['y140']) ** 2)
    jaw_ratio = l3 / l4
    return head_nose_ratio, jaw_ratio


def reaction_check(request_meta_data, frame_number, face_and_iris_landmarks):
    head_reaction = ""
    try:
        chin_min, chin_max, chin_mean = get_landmark_min_max_mean("y152", face_and_iris_landmarks)
        chin_up_value = round((chin_min + chin_mean) / 2.2, 6)
        chin_down_value = round((chin_max + chin_mean) / 2.2, 6)
        head_nose_ratio, jaw_ratio = get_head_nose_chin_ratio(frame_number, face_and_iris_landmarks)

        fRow = face_and_iris_landmarks[face_and_iris_landmarks["frameNumber"] == frame_number]
        if fRow.empty is False and (fRow["facePresence"].values[0] == "Yes") and (
                fRow["irisPresence"].values[0] == "Yes"):
            chin = abs(fRow['y152'].values[0])
            # chin = abs(chinMean - chin)
            if chin <= chin_up_value:
                head_reaction = "HEAD_UP"
            elif chin >= chin_down_value and head_nose_ratio < 0.60 and jaw_ratio > 0.14:
                head_reaction = "HEAD_DOWN"
            else:
                head_reaction = ""

    except Exception as err:
        log.error(str(frame_number) + " :Head movement prediction failed:" + str(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        pass

    return head_reaction
