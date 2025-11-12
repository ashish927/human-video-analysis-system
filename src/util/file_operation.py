import csv
from os import path
import os
import shutil
import pickle
from pathlib import Path


def file_exists(filename):
    return path.isfile(filename)


def write_csv_first_row(filename, row):
    with open(filename, mode='w', newline='') as f:
        csv_writer = csv.writer(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
        csv_writer.writerow(row)


def write_csv_row(filename, *rows):
    with open(filename, mode='a', newline='') as f:
        csv_writer = csv.writer(f, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
        csv_writer.writerows(rows)


def remove_files(*file_names):
    for file in file_names:
        if file_exists(file):
            os.remove(file)


def remove_files_except_final_result(file_names):
    for file in file_names:
        if file_exists(file) and ((file.endswith("combine.csv") or file.endswith("final.mp4")) is False):
            os.remove(file)


def remove_dir(dir_name):
    shutil.rmtree(dir_name)


def read_pkl_file(input_pkl_file_path):
    data = []
    if file_exists(input_pkl_file_path):
        file = open(input_pkl_file_path, "rb")
        data = pickle.load(file)
        file.close()
    return data


def get_required_paths(output_dir_path, video_name, request_id):
    Path(output_dir_path + '/' + request_id).mkdir(parents=True, exist_ok=True)
    open_face_output_dir = output_dir_path + "/openface/"
    Path(open_face_output_dir).mkdir(parents=True, exist_ok=True)

    return {
        "mediapipe_output_video_path": output_dir_path + '/' + request_id + '/' + video_name + "_mediapipe.mp4",
        "mediapipe_iris_output_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_mediapipe_face_and_iris.csv",
        "mediapipe_holistic_output_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_mediapipe_holistic.csv",
        "mediapipe_hand_output_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_mediapipe_hand.csv",
        "speaking_output_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_speaking.csv",
        "result_output_video_path": output_dir_path + '/' + request_id + '/' + video_name + "_result.mp4",
        "final_output_video_path_without_audio": output_dir_path + '/' + request_id + '/' + video_name + "_final_without_audio.mp4",
        "final_output_video_path": output_dir_path + '/' + request_id + '/' + video_name + "_final.mp4",
        "final_output_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_combine.csv",
        "open_face_output_dir": output_dir_path + "/openface/",
        "final_output_au_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_au.csv",
        "openface_output_csv_path": output_dir_path + "/openface/" + video_name + "_converted.csv",
        "converted_video_path": output_dir_path + '/' + request_id + '/' + video_name + '_converted.mp4',
        "emotion_pkl_file_path": output_dir_path + '/' + request_id + '/' + video_name + "_emotion.pkl",
        "hand_gesture_pkl_file_path": output_dir_path + '/' + request_id + '/' + video_name + "_hand_gesture.pkl",
        "visual_output_pkl_file_path": output_dir_path + '/' + request_id + '/' + video_name + "_visual.pkl",
        "speak_pkl_file_path": output_dir_path + '/' + request_id + '/' + video_name + "_speak.pkl",
        "video_metadata_pkl_path": output_dir_path + '/' + request_id + '/' + video_name + "_frames_data.pkl",
        "pwd_identification_csv_path": output_dir_path + '/' + request_id + '/' + video_name + "_pwd_identification_data.csv",
        "extracted_audio_path": output_dir_path + '/' + request_id + '/' + video_name + "_extracted_audio.mp3",
    }
