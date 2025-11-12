from src.util.landmark_util import *
import math
from src import logger

log = logger.get_logger(__name__)


class BodyMovement:
    def __init__(self):
        self.curr_distance_list = []
        self.curr_distance = 0
        self.start_value = 0
        self.end_value = 0

    def away_and_closer_movement(self, request_meta_data, frame_number, face_and_iris_landmarks):
        body_reaction = ""
        iris_size = 0.0
        try:
            face_and_iris_row = face_and_iris_landmarks[face_and_iris_landmarks["frameNumber"] == frame_number]

            if (face_and_iris_row.empty is False) and (
                    face_and_iris_row["facePresence"].values[0] == "Yes") and (
                    face_and_iris_row["irisPresence"].values[0] == "Yes"):
                forehead = np.array([face_and_iris_row["x9"].values[0], face_and_iris_row["y9"].values[0],
                                     face_and_iris_row["z9"].values[0]])
                top_lip = np.array([face_and_iris_row["x164"].values[0], face_and_iris_row["y164"].values[0],
                                    face_and_iris_row["z164"].values[0]])

                curr_distance = find_distance(forehead, top_lip) * 100
                if not self.curr_distance_list:
                    self.curr_distance_list = [curr_distance] * 30

                self.curr_distance_list.append(curr_distance)
                self.curr_distance_list.pop(0)
                self.start_value = self.curr_distance_list[0]
                self.end_value = self.curr_distance_list[-1]

                std = np.std(self.curr_distance_list)

                if std > 0.8:
                    if self.start_value > self.end_value:
                        body_reaction = "AWAY"
                    else:
                        body_reaction = "CLOSER"
                    status = "Moving"
                else:
                    status = "Not moving"

        except Exception as err:
            log.error(str(frame_number) + " :Body prediction failed:" + str(err),
                      extra={"request_id": request_meta_data['request_id'],
                             "session_id": request_meta_data['session_id']})
            pass

        return body_reaction, iris_size


def find_distance(p1, p2):
    """
    Helper function to find distance between two points
    """

    l = np.sqrt(np.power((p1[0] - p2[0]), 2) + np.power((p1[1] - p2[1]), 2))
    return l
