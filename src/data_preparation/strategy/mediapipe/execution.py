import subprocess
from src.cache import cache
from src import logger
from src.util.constants.cache_constant import *
from src.configuration.settings import settings

log = logger.get_logger(__name__)

mediapipe_logger = 'GLOG_logtostderr=1'


class MediapipeExecution:

    def build(self): pass

    def run(self, request_meta_data, paths): pass

    # def __init__(self):
    #     self.build()

    def play(self, request_meta_data, paths):
        self.build()
        self.run(request_meta_data, paths)


class IrisTracking(MediapipeExecution):
    def build(self):
        log.info("Iris Tracking started build ...")
        cmd = 'bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1' \
              + ' ' + settings.MEDIAPIPE_IRIS_TRACKING_CPU_BUILD_LOCATION
        print(cmd)
        process_result = subprocess.call(cmd, cwd=str(settings.MEDIAPIPE_ROOT), shell=True, stdout=subprocess.PIPE)

        if process_result == 0:
            log.info("Iris Tracking Build completed successfully")
            return process_result
        else:
            log.error("Iris Tracking Build failed")
            raise Exception("Error occurred during Iris Tracking build process: " + str(process_result))

    def run(self, request_meta_data, paths):
        log.info("Iris Tracking running... for pwd: {}, video: {} "
                 .format(request_meta_data['request_id'], paths['converted_video_path']),
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        input_video_path = paths['converted_video_path'].replace(" ", "\\ ")
        output_video_path = paths['mediapipe_output_video_path'].replace(" ", "\\ ")
        output_csv_path = paths['mediapipe_iris_output_csv_path'].replace(" ", "\\ ")
        input_pwd_identification_csv_path = paths['input_pwd_identification_csv_path'].replace(" ", "\\ ")

        cmd = mediapipe_logger + ' ' + settings.MEDIAPIPE_IRIS_TRACKING_CPU_APP_LOCATION \
              + ' ' + '--calculator_graph_config_file=' + settings.MEDIAPIPE_IRIS_TRACKING_CPU_GRAPH_LOCATION \
              + ' ' + '--input_video_path=' + input_video_path + ' ' + '--output_video_path=' + output_video_path \
              + ' ' + '--pwd_id=' + request_meta_data['pwd_id'] + ' ' + '--session_id=' + request_meta_data[
                  'session_id'] + ' ' + '--output_csv_path=' + output_csv_path \
              + '--input_pwd_identification_csv_path=' + input_pwd_identification_csv_path
        print(cmd)
        process_result = subprocess.call(cmd, cwd=str(settings.MEDIAPIPE_ROOT), shell=True, stdout=subprocess.PIPE)

        if process_result == 0:
            cache.update(request_meta_data['session_id'], MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_COMPLETED,
                         True)
            log.info("Iris Tracking completed successfully for pwd: {}, video: {} "
                     .format(request_meta_data['pwd_id'], input_video_path),
                     extra={"request_id": request_meta_data['request_id'],
                            "session_id": request_meta_data['session_id']})
            return process_result
        else:
            cache.update(request_meta_data['session_id'], MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_FAILED, True)
            log.error("Iris Tracking failed for pwd: {}, video: {} "
                      .format(request_meta_data['pwd_id'], input_video_path),
                      extra={"request_id": request_meta_data['request_id'],
                             "session_id": request_meta_data['session_id']})
            raise Exception("Error occurred during Iris Tracking for pwd: {}, video: {} "
                            .format(request_meta_data['pwd_id'], input_video_path))


class HolisticTracking(MediapipeExecution):
    def build(self):
        log.info("Holistic Tracking started build ...")
        cmd = 'bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1' \
              + ' ' + settings.MEDIAPIPE_HOLISTIC_TRACKING_CPU_BUILD_LOCATION
        process_result = subprocess.call(cmd, cwd=str(settings.MEDIAPIPE_ROOT), shell=True, stdout=subprocess.PIPE)

        if process_result == 0:
            log.info("Holistic Tracking Build completed successfully")
            return process_result
        else:
            log.error("Holistic Tracking Build failed")
            raise Exception("Error occurred during Holistic Tracking build process: " + str(process_result))

    def run(self, request_meta_data, paths):
        log.info("Holistic Tracking running.... for pwd: {}, video: {} "
                 .format(request_meta_data['pwd_id'], paths['converted_video_path']),
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        input_video_path = paths['converted_video_path'].replace(" ", "\\ ")
        output_video_path = paths['mediapipe_output_video_path'].replace(" ", "\\ ")
        output_csv_path = paths['mediapipe_holistic_output_csv_path'].replace(" ", "\\ ")

        cmd = mediapipe_logger + ' ' + settings.MEDIAPIPE_HOLISTIC_TRACKING_CPU_APP_LOCATION + ' ' \
              + '--calculator_graph_config_file=' + settings.MEDIAPIPE_HOLISTIC_TRACKING_CPU_GRAPH_LOCATION \
              + ' ' + '--input_video_path=' + input_video_path + ' ' + '--output_video_path=' + output_video_path + ' ' \
              + '--pwd_id=' + request_meta_data['pwd_id'] + ' ' + '--session_id=' + request_meta_data[
                  'session_id'] + ' ' \
              + '--output_csv_path=' + output_csv_path
        print(cmd)
        process_result = subprocess.call(cmd, cwd=str(settings.MEDIAPIPE_ROOT), shell=True, stdout=subprocess.PIPE)

        if process_result == 0:
            cache.update(request_meta_data['session_id'], MEDIAPIPE_HOLISTIC_CSV_LANDMARK_GENERATION_COMPLETED, True)
            log.info("Holistic Tracking completed successfully for pwd: {}, video: {} "
                     .format(request_meta_data['pwd_id'], input_video_path),
                     extra={"request_id": request_meta_data['request_id'],
                            "session_id": request_meta_data['session_id']})
            return process_result
        else:
            cache.update(request_meta_data['session_id'], MEDIAPIPE_HOLISTIC_CSV_LANDMARK_GENERATION_FAILED, True)
            log.error("Holistic Tracking failed for pwd: {}, video: {} "
                      .format(request_meta_data['pwd_id'], input_video_path),
                      extra={"request_id": request_meta_data['request_id'],
                             "session_id": request_meta_data['session_id']})
            raise Exception("Error occurred during Holistic Tracking for pwd: {}, video: {} "
                            .format(request_meta_data['pwd_id'], input_video_path))


class HandTracking(MediapipeExecution):
    def build(self):
        log.info("Hand Tracking started build ...")
        cmd = 'bazel build -c opt --define MEDIAPIPE_DISABLE_GPU=1' \
              + ' ' + settings.MEDIAPIPE_HANDS_TRACKING_CPU_BUILD_LOCATION
        process_result = subprocess.call(cmd, cwd=str(settings.MEDIAPIPE_ROOT), shell=True, stdout=subprocess.PIPE)

        if process_result == 0:
            log.info("Hand Tracking Build completed successfully")
            return process_result
        else:
            log.error("Hand Tracking Build failed")
            raise Exception("Error occurred during Hand Tracking build process: " + str(process_result))

    def run(self, request_meta_data, paths):
        log.info("Hand Tracking running.... for pwd: {}, video: {} "
                 .format(request_meta_data['pwd_id'], paths['converted_video_path']),
                 extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        input_video_path = paths['converted_video_path'].replace(" ", "\\ ")
        output_video_path = paths['mediapipe_output_video_path'].replace(" ", "\\ ")
        output_csv_path = paths['mediapipe_hand_output_csv_path'].replace(" ", "\\ ")
        input_pwd_identification_csv_path = paths['input_pwd_identification_csv_path'].replace(" ", "\\ ")

        cmd = mediapipe_logger + ' ' + settings.MEDIAPIPE_HANDS_TRACKING_CPU_APP_LOCATION + ' ' \
              + '--calculator_graph_config_file=' + settings.MEDIAPIPE_HANDS_TRACKING_CPU_GRAPH_LOCATION \
              + ' ' + '--input_video_path=' + input_video_path + ' ' + '--output_video_path=' + output_video_path + ' ' \
              + '--pwd_id=' + request_meta_data['pwd_id'] + ' ' + '--session_id=' + request_meta_data[
                  'session_id'] + ' ' + '--output_csv_path=' + output_csv_path + ' ' \
              + '--input_pwd_identification_csv_path=' + input_pwd_identification_csv_path
        print(cmd)
        process_result = subprocess.call(cmd, cwd=str(settings.MEDIAPIPE_ROOT), shell=True, stdout=subprocess.PIPE)

        if process_result == 0:
            cache.update(request_meta_data['session_id'], MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_COMPLETED, True)
            log.info("HAND Tracking completed successfully for pwd: {}, video: {} "
                     .format(request_meta_data['pwd_id'], input_video_path),
                     extra={"request_id": request_meta_data['request_id'],
                            "session_id": request_meta_data['session_id']})
            return process_result
        else:
            cache.update(request_meta_data['session_id'], MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_FAILED, True)
            log.error("HAND Tracking failed for pwd: {}, video: {} "
                      .format(request_meta_data['pwd_id'], input_video_path),
                      extra={"request_id": request_meta_data['request_id'],
                             "session_id": request_meta_data['session_id']})
            raise Exception("Error occurred during HAND Tracking for pwd: {}, video: {} "
                            .format(request_meta_data['pwd_id'], input_video_path))
