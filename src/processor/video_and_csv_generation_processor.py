from src import logger
import cv2
import pandas as pd
from src.util.file_operation import file_exists, read_pkl_file, write_csv_first_row, write_csv_row, remove_dir, \
    remove_files
from src.util.video_operations import write_face_mesh
from src.cache import cache
import pickle
from src.util.video_annotation_opencv import write
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


def process(request_meta_data, config, paths):
    try:
        log.info(
            "final annotation video and csv generation started for video: {}".format(paths['result_output_video_path']),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        visual_pkl_data = read_pkl_file(paths['visual_output_pkl_file_path'])
        emotion_pkl_data = read_pkl_file(paths['emotion_pkl_file_path'])
        hand_gesture_pkl_data = read_pkl_file(paths['hand_gesture_pkl_file_path'])
        speak_pkl_data = read_pkl_file(paths['speak_pkl_file_path'])

        columns = ['curr_frame', "activityCategory", 'activityReaction']
        visual_dataframe = pd.DataFrame(visual_pkl_data, columns=columns)

        emotion_dataframe = pd.DataFrame(emotion_pkl_data, columns=columns)

        hand_gesture_dataframe = pd.DataFrame(hand_gesture_pkl_data, columns=columns)

        speak_dataframe = pd.DataFrame(speak_pkl_data, columns=columns)

        if file_exists(paths['final_output_csv_path']) is False:
            headers = ["pwdId", "sessionId", "timestamp", "frameNumber", "activityCategory", "activityReaction",
                       "activityStartTime", "activityEndTime"]
            write_csv_first_row(paths['final_output_csv_path'], headers)

        with open(paths['video_metadata_pkl_path'], "rb") as file:
            rows = []
            cap = cv2.VideoCapture(paths['converted_video_path'])
            # READ VIDEO INFORMATION
            frame_width = int(cap.get(3))
            frame_height = int(cap.get(4))
            size = (frame_width, frame_height)
            fps = cap.get(cv2.CAP_PROP_FPS)

            # frames_data = pickle.load(file)
            v_writer = cv2.VideoWriter(paths['result_output_video_path'],
                                       cv2.VideoWriter_fourcc(*'mp4v'), fps, size,
                                       True)
            # write_into_video(config, emotion_dataframe, final_output_csv_path, frames_data,
            #                  hand_gesture_dataframe, rows, speak_dataframe, v_writer, visual_dataframe)

            while True:
                try:
                    success, image_frame = cap.read()
                    if not success:
                        break

                    rows = []
                    frames_data = pickle.load(file)
                    write_into_video(config, emotion_dataframe, paths['final_output_csv_path'], frames_data,
                                     hand_gesture_dataframe, rows, speak_dataframe, v_writer, visual_dataframe,
                                     image_frame)

                except EOFError:
                    break
        cache.update(request_meta_data['session_id'], FINAL_VIDEO_CSV_GENERATION_COMPLETED, True)
        log.info("final annotation video and csv generation completed for video: {}"
                 .format(paths['result_output_video_path']),
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    except Exception as err:
        cache.update(request_meta_data['session_id'], FINAL_VIDEO_CSV_GENERATION_FAILED, True)

        log.error("final annotation video and csv generation failed for video: {} error: {}"
                  .format(paths['result_output_video_path'], err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


def write_into_video(config, emotion_dataframe, final_output_csv_path, frames_data, hand_gesture_dataframe, rows,
                     speak_dataframe, v_writer, visual_dataframe, image_frame):
    rows = []
    visual_data = visual_dataframe[visual_dataframe["curr_frame"] == frames_data[2]]
    emotion_data = emotion_dataframe[emotion_dataframe["curr_frame"] == frames_data[2]]
    hand_gesture_data = hand_gesture_dataframe[hand_gesture_dataframe["curr_frame"] == frames_data[2]]
    speak_data = speak_dataframe[speak_dataframe["curr_frame"] == frames_data[2]]
    # frame data: [pwd_id, session_id, curr_frame, timestamp, activity_start_counter, activity_end_counter,
    # imgFrame, fps, size]
    if (frames_data is not None) and (check_visual_csv_row_session_leave_presence(visual_data) is False):
        create_and_write_visual_csv_row(final_output_csv_path, frames_data, rows, visual_data)
        create_and_write_csv_row(final_output_csv_path, frames_data, rows, emotion_data)
        create_and_write_hand_csv_row(final_output_csv_path, frames_data, rows, hand_gesture_data)
        create_and_write_csv_row(final_output_csv_path, frames_data, rows, speak_data)

        original_img_copy = cv2.cvtColor(image_frame, cv2.COLOR_BGR2RGB)
        # log.info("start time for single video frame annotation: {}".format(datetime.now()))
        if config['face_mesh_video_writer'] == 1:
            write_face_mesh(v_writer, original_img_copy, rows)
        else:
            write(v_writer, original_img_copy, rows)
    elif (frames_data is not None) and (check_visual_csv_row_session_leave_presence(visual_data) is True):
        create_and_write_session_leave_csv_row(final_output_csv_path, frames_data, rows, visual_data)
        original_img_copy = cv2.cvtColor(image_frame, cv2.COLOR_BGR2RGB)
        if config['face_mesh_video_writer'] == 1:
            write_face_mesh(v_writer, original_img_copy, rows)
        else:
            write(v_writer, original_img_copy, rows)


def create_and_write_visual_csv_row(final_output_csv_path, frames_data, rows, result_data):
    if result_data.empty is False:
        for index, row in result_data.iterrows():
            if row['activityReaction'] != "":
                if row['activityCategory'] == "HEAD" and row['activityReaction'] != "RHYTHM":
                    row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                           row['activityCategory'], "GESTURE", frames_data[4], frames_data[5]]
                    rows.append(row)
                    write_csv_row(final_output_csv_path, row)
                elif row['activityCategory'] == "HEAD" and row['activityReaction'] == "RHYTHM":
                    row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                           row['activityCategory'], row['activityReaction'], frames_data[4], frames_data[5]]
                    rows.append(row)
                    write_csv_row(final_output_csv_path, row)
                elif row['activityCategory'] != "HEAD" and row['activityReaction'] != "FACING_CENTER":
                    row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                           row['activityCategory'],
                           row['activityReaction'], frames_data[4], frames_data[5]]
                    rows.append(row)
                    write_csv_row(final_output_csv_path, row)


def create_and_write_hand_csv_row(final_output_csv_path, frames_data, rows, result_data):
    if result_data.empty is False:
        for index, row in result_data.iterrows():
            if row['activityReaction'] != "":
                row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                       row['activityCategory'],
                       row['activityReaction'], frames_data[4], frames_data[5]]
                rows.append(row)
                write_csv_row(final_output_csv_path, row)


def create_and_write_csv_row(final_output_csv_path, frames_data, rows, result_data):
    if result_data.empty is False:
        if result_data['activityReaction'].values[0] != "":
            if result_data['activityReaction'].values[0] == "happy" or result_data['activityReaction'].values[0] == 1:
                row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                       result_data['activityCategory'].values[0], "SMILE", frames_data[4], frames_data[5]]
                rows.append(row)
                write_csv_row(final_output_csv_path, row)
            elif result_data['activityCategory'].values[0] != "EMOTION":
                row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                       result_data['activityCategory'].values[0], result_data['activityReaction'].values[0],
                       frames_data[4], frames_data[5]]
                rows.append(row)
                write_csv_row(final_output_csv_path, row)


def check_visual_csv_row_session_leave_presence(visual_result_data):
    session_presence = False
    if visual_result_data.empty is False:
        for index, row in visual_result_data.iterrows():
            if row['activityReaction'] != "":
                if row['activityCategory'] == "STOP_SESSION" and row['activityReaction'] == "LEAVE":
                    session_presence = True

    return session_presence


def create_and_write_session_leave_csv_row(final_output_csv_path, frames_data, rows, result_data):
    if result_data.empty is False:
        for index, row in result_data.iterrows():
            if row['activityReaction'] != "":
                if row['activityCategory'] == "STOP_SESSION" and row['activityReaction'] == "LEAVE":
                    row = [frames_data[0], frames_data[1], frames_data[3], frames_data[2],
                           row['activityCategory'], row['activityReaction'], frames_data[4], frames_data[5]]
                    rows.append(row)
                    write_csv_row(final_output_csv_path, row)
