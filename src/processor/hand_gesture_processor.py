from src.prediction.hand_movement import HandMovementPrediction
import pickle
from src.cache import cache
from src import logger
import pandas as pd
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


def process(request_meta_data, paths):
    try:
        log.info("Hand gesture prediction started ",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        hand_data = pd.read_csv(paths['mediapipe_hand_output_csv_path'], error_bad_lines=False, engine='python')
        hand_movement_prediction = HandMovementPrediction()
        rows = []
        with open(paths['video_metadata_pkl_path'], "rb") as file:
            while True:
                try:
                    frame_data = pickle.load(file)
                    # original_img_copy = cv2.cvtColor(frame_data[6], cv2.COLOR_BGR2RGB)
                    # frame data: [pwd_id, session_id, curr_frame, timestamp, activity_start_counter,
                    # activity_end_counter, imgFrame]
                    hand_gesture = hand_movement_prediction.gesture(request_meta_data, frame_data[2], frame_data[8],
                                                                    hand_data)
                    if len(hand_gesture) != 0:
                        hand_gesture_row = [frame_data[2], "HAND", hand_gesture[0].get('activity_reaction')]
                        rows.append(hand_gesture_row)
                        hand_gesture_row = [frame_data[2], "HAND", hand_gesture[1].get('activity_reaction')]
                        rows.append(hand_gesture_row)
                    else:
                        hand_gesture_row = [frame_data[2], "HAND", ""]
                        rows.append(hand_gesture_row)
                except EOFError:
                    break
        with open(paths['hand_gesture_pkl_file_path'], 'wb') as f:
            pickle.dump(rows, f)
        cache.update(request_meta_data['session_id'], HAND_GESTURE_PKL_GENERATION_COMPLETED, True)
        log.info("Hand gesture pkl creation completed",
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

    except Exception as err:
        cache.update(request_meta_data['session_id'], HAND_GESTURE_PKL_GENERATION_FAILED, True)
        log.error("Hand gesture pkl creation failed error: {}".format(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
