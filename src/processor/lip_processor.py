import pickle
import numpy as np
import pandas as pd
from src import logger
from src.cache import cache
from src.util.landmark_util import find_center, find_angle
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


class LipProcessor:
    def __init__(self):
        self.angle_list = []  # Queue storing list of predicted angles for the past 35 frames
        self.predicted_status_list = []
        self.rows = []

    def process(self, request_meta_data, paths):
        try:
            log.info("Speak prediction started",
                     extra={"request_id": request_meta_data['request_id'],
                            "session_id": request_meta_data['session_id']})

            face_and_iris_data = pd.read_csv(paths['mediapipe_iris_output_csv_path'], error_bad_lines=False,
                                             engine='python')
            predicted_status_list = None

            with open(paths['video_metadata_pkl_path'], "rb") as file:
                frame_data = pickle.load(file)
                # Queue storing list of predicted values for the past 35 frames
                self.predicted_status_list = [0] * (int(frame_data[7]) * 2)
                predicted_status = 0  # status predicted by the algorithm
                current_status = 0  # predicted value for that frame
                self.add_speak_result(face_and_iris_data, frame_data)
                while True:
                    try:
                        frame_data = pickle.load(file)
                        self.add_speak_result(face_and_iris_data, frame_data)
                    except EOFError:
                        break
            with open(paths['speak_pkl_file_path'], 'wb') as f:
                pickle.dump(self.rows, f)
            cache.update(request_meta_data['session_id'], SPEAK_PREDICTION_PKL_GENERATION_COMPLETED, True)
            log.info("Speak prediction completed",
                     extra={"request_id": request_meta_data['request_id'],
                            "session_id": request_meta_data['session_id']})

        except Exception as err:
            cache.update(request_meta_data['session_id'], SPEAK_PREDICTION_PKL_GENERATION_FAILED, True)
            log.error("Speak prediction failed for session error: {}".format(err),
                      extra={"request_id": request_meta_data['request_id'],
                             "session_id": request_meta_data['session_id']})

    def add_speak_result(self, face_and_iris_data, frame_data):
        fRow = face_and_iris_data[face_and_iris_data["frameNumber"] == frame_data[2]]
        if fRow.empty is False and (fRow["facePresence"].values[0] == "Yes"):
            face_detected = True
            left_ext_lip = np.array([fRow['x57'].values[0], fRow['y57'].values[0], fRow['z57'].values[0]])
            right_ext_lip = np.array(
                [fRow['x287'].values[0], fRow['y287'].values[0], fRow['z287'].values[0]])
            top_ext_lip = np.array([fRow['x0'].values[0], fRow['y0'].values[0], fRow['z0'].values[0]])
            bottom_ext_lip = np.array([fRow['x17'].values[0], fRow['y17'].values[0], fRow['z17'].values[0]])

            # finding required distances and angles
            center_point = find_center(top_ext_lip, bottom_ext_lip)
            current_angle = find_angle(top_ext_lip, left_ext_lip, center_point)

            if len(self.angle_list) == 0:
                self.angle_list = [current_angle] * 30

            self.angle_list.append(current_angle)
            self.angle_list.pop(0)
        else:
            face_detected = False

        std = np.std(self.angle_list)  # standard deviation

        if std > 0.03:
            val = 1
        else:
            val = 0
        if face_detected:
            self.predicted_status_list.append(val)
            self.predicted_status_list.pop(0)
            current_status = int(np.median(self.predicted_status_list))
        else:
            self.predicted_status_list.append(0)
            self.predicted_status_list.pop(0)
            current_status = 0

        speaking_result = current_status  # 0 - not speaking, 1 - speaking
        if speaking_result == 1:
            speaking_result_row = [frame_data[2], "VERBAL", "TALK"]
            self.rows.append(speaking_result_row)
        else:
            speaking_result_row = [frame_data[2], "VERBAL", ""]
            self.rows.append(speaking_result_row)
