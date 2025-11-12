from src import logger
import numpy as np
import traceback


log = logger.get_logger(__name__)


def calculate_distance(wrist_x, wrist_y, shape):
    """
    Helper distance to calculate distance of wrist from origin
    """
    x = np.abs(int(wrist_x * shape[1]))
    y = np.abs(int(wrist_y * shape[0]))
    dist = np.sqrt(np.square(x) + np.square(y))
    return dist


def find_angle(a, b, c):
    """
    b ---> mid point
    """

    ba = a - b
    bc = c - b

    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(cosine_angle)
    return np.rad2deg(angle)


def hand_predict(hand_row, shape, landmark_prefix):
    # measuring angle subtended by index finger
    index_finger_tip = np.array([hand_row[landmark_prefix + "x8"].values[0],
                                 hand_row[landmark_prefix + "y8"].values[0],
                                 hand_row[landmark_prefix + "z8"].values[0]])
    index_finger_dip = np.array([hand_row[landmark_prefix + "x7"].values[0],
                                 hand_row[landmark_prefix + "y7"].values[0],
                                 hand_row[landmark_prefix + "z7"].values[0]])
    index_finger_nuckle = np.array([hand_row[landmark_prefix + "x5"].values[0],
                                    hand_row[landmark_prefix + "y5"].values[0],
                                    hand_row[landmark_prefix + "z5"].values[0]])
    angle_index_finger = find_angle(index_finger_tip, index_finger_dip, index_finger_nuckle)
    # measuring angle subtended by middle finger
    middle_finger_tip = np.array([hand_row[landmark_prefix + "x12"].values[0],
                                  hand_row[landmark_prefix + "y12"].values[0],
                                  hand_row[landmark_prefix + "z12"].values[0]])
    middle_finger_dip = np.array([hand_row[landmark_prefix + "x11"].values[0],
                                  hand_row[landmark_prefix + "y11"].values[0],
                                  hand_row[landmark_prefix + "z11"].values[0]])
    middle_finger_nuckle = np.array([hand_row[landmark_prefix + "x9"].values[0],
                                     hand_row[landmark_prefix + "y9"].values[0],
                                     hand_row[landmark_prefix + "z9"].values[0]])
    angle_middle_finger = find_angle(middle_finger_tip, middle_finger_dip, middle_finger_nuckle)
    current_distance = calculate_distance(hand_row[landmark_prefix + "x0"].values[0],
                                          hand_row[landmark_prefix + "y0"].values[0],
                                          shape)
    return angle_index_finger, angle_middle_finger, current_distance


class HandMovementPrediction:
    def __init__(self):
        self.distance_list = []

    def gesture(self, request_meta_data, frame_number, shape, hand_landmarks):
        hand_gesture, hand_point = "", ""
        frame_prediction = []
        try:
            hand_row = hand_landmarks[hand_landmarks["frameNumber"] == frame_number]
            if (hand_row.empty is False) and (
                    hand_row["leftHandLandmarkPresence"].values[0] == 1):
                angle_index_finger, angle_middle_finger, current_distance = hand_predict(hand_row, shape, "lh")
                if not self.distance_list:
                    self.distance_list = [current_distance] * 30

                self.distance_list.append(current_distance)
                self.distance_list.pop(0)
                std = np.std(self.distance_list)

                if std > 4:
                    hand_gesture = "GESTURE"

                if (angle_index_finger > 150) and (angle_middle_finger < 150):
                    # making sure only the index finger is pointing
                    hand_point = "POINT"
            if (hand_row.empty is False) and (
                    hand_row["rightHandLandmarkPresence"].values[0] == 1):
                angle_index_finger, angle_middle_finger, current_distance = hand_predict(hand_row, shape, "rh")
                if not self.distance_list:
                    self.distance_list = [current_distance] * 30

                self.distance_list.append(current_distance)
                self.distance_list.pop(0)
                std = np.std(self.distance_list)

                if std > 4:
                    hand_gesture = "GESTURE"

                if (angle_index_finger > 150) and (angle_middle_finger < 150):
                    # making sure only the index finger is pointing
                    hand_point = "POINT"
            if (hand_row.empty is False) \
                    and (hand_row["rightHandLandmarkPresence"].values[0] == 0) \
                    and (hand_row["leftHandLandmarkPresence"].values[0] == 0):
                self.distance_list = []

            row_dict_gesture = {"activity_category": "HAND", "activity_reaction": hand_gesture}
            row_dict_point = {"activity_category": "HAND", "activity_reaction": hand_point}
            frame_prediction.append(row_dict_gesture)
            frame_prediction.append(row_dict_point)

        except Exception as err:
            log.error(str(frame_number) + " :Hand prediction failed:" + str(err),
                      extra={"request_id": request_meta_data['request_id'],
                             "session_id": request_meta_data['session_id']})
            traceback.print_exc()

            pass
        return frame_prediction
