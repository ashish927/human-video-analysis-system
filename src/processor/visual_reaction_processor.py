from src.prediction.body_movement import BodyMovement
from src.prediction.head_movement import reaction_check as head_reaction_check
from src.prediction.head_movement import HeadMovement
from src.prediction.session_movement import session_leave_check
from src.prediction.visual_movement import check_look_left_right_up_down as visual_reaction_check
import pickle
import pandas as pd
from src.cache import cache
from src import logger
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


def process(request_meta_data, paths):
    try:
        log.info("Visual prediction started",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        face_and_iris_data = pd.read_csv(paths['mediapipe_iris_output_csv_path'], error_bad_lines=False,
                                         engine='python')
        holistic_data = pd.read_csv(paths['mediapipe_holistic_output_csv_path'], error_bad_lines=False, engine='python')
        rows = []
        body_movement_obj = BodyMovement()
        head_movement_obj = HeadMovement()

        with open(paths['video_metadata_pkl_path'], "rb") as file:
            while True:
                try:
                    frame_data = pickle.load(file)
                    visual_reaction_result = visual_reaction_check(request_meta_data, frame_data[2], face_and_iris_data)
                    for visual_reaction in visual_reaction_result:
                        visual_row = [frame_data[2], "VISUAL", visual_reaction]
                        rows.append(visual_row)

                    head_reaction_result = head_reaction_check(request_meta_data, frame_data[2], face_and_iris_data)
                    head_reaction_row = [frame_data[2], "HEAD", head_reaction_result]
                    rows.append(head_reaction_row)

                    head_rhythm_result = head_movement_obj.check_head_rhythm(request_meta_data, frame_data[2],
                                                                             int(frame_data[7]),
                                                                             face_and_iris_data)
                    if head_rhythm_result:
                        head_rhythm_row = [frame_data[2], "HEAD", "RHYTHM"]
                        rows.append(head_rhythm_row)
                    else:
                        head_rhythm_row = [frame_data[2], "HEAD", ""]
                        rows.append(head_rhythm_row)

                    body_reaction_result, iris_size = body_movement_obj.away_and_closer_movement(request_meta_data,
                                                                                                 frame_data[2],
                                                                                                 face_and_iris_data)
                    body_reaction_row = [frame_data[2], "BODY", body_reaction_result]
                    rows.append(body_reaction_row)

                    session_result = session_leave_check(request_meta_data, frame_data[2], face_and_iris_data,
                                                         holistic_data)
                    if session_result:
                        session_row = [frame_data[2], "STOP_SESSION", "LEAVE"]
                        rows.append(session_row)
                    else:
                        session_row = [frame_data[2], "STOP_SESSION", ""]
                        rows.append(session_row)
                except EOFError:
                    break
        with open(paths['visual_output_pkl_file_path'], 'wb') as f:
            pickle.dump(rows, f)
        cache.update(request_meta_data['session_id'], VISUAL_PREDICTION_PKL_GENERATION_COMPLETED, True)
        log.info("Visual pkl creation completed",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

    except Exception as err:
        cache.update(request_meta_data['session_id'], VISUAL_PREDICTION_PKL_GENERATION_FAILED, True)
        log.error("Visual pkl creation failed for error: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
