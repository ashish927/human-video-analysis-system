import subprocess
from src.util.file_operation import file_exists
from src.cache import cache
from src import logger
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)


def ffmpeg_video_conversion(request_meta_data, input_video_path, output_video_path):
    if file_exists(input_video_path):
        ffmpeg_conversion = subprocess.run(
            ["/usr/bin/ffmpeg", "-i", input_video_path, "-y", "-max_muxing_queue_size", "9999", output_video_path])

        cache.update(request_meta_data['session_id'], INITIAL_VIDEO_FORMAT_CONVERSION_COMPLETED, True)
        log.info(
            "Initial video conversion completed for video: {}".format(input_video_path),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    else:
        cache.update(request_meta_data['session_id'], INITIAL_VIDEO_FORMAT_CONVERSION_FAILED, True)
        log.info(
            "Initial video conversion Failed for video: {}".format(input_video_path),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        raise Exception("File not found for ffmpeg conversion: " + input_video_path)


def ffmpeg_audio_extraction(request_meta_data, input_video_path, output_audio_path):
    if file_exists(input_video_path):
        ffmpeg_audio_extraction = subprocess.run(
            ["/usr/bin/ffmpeg", "-i", input_video_path, output_audio_path])

        cache.update(request_meta_data['session_id'], INITIAL_AUDIO_EXTRACTION_COMPLETED, True)
        log.info(
            "Initial audio extraction completed for video: {}".format(input_video_path),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    else:
        cache.update(request_meta_data['session_id'], INITIAL_AUDIO_EXTRACTION_FAILED, True)
        log.info(
            "Initial audio extraction Failed for video: {}".format(input_video_path),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        raise Exception("File not found for ffmpeg conversion: " + input_video_path)


def final_ffmpeg_video_conversion(request_meta_data, paths):
    try:
        if file_exists(paths['result_output_video_path']):
            ffmpeg_conversion = subprocess.run(
                ["ffmpeg", "-i", paths['result_output_video_path'], "-y", "-max_muxing_queue_size", "9999",
                 paths['final_output_video_path_without_audio']])
            cache.update(request_meta_data['session_id'], FINAL_VIDEO_FORMAT_CONVERSATION_COMPLETED, True)
            log.info(
                "Final video conversion completed for video: {}".format(paths['result_output_video_path']),
                extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

        else:
            cache.update(request_meta_data['session_id'], FINAL_VIDEO_FORMAT_CONVERSATION_FAILED, True)
            raise Exception("File not found for ffmpeg conversion: " + paths['result_output_video_path'])

    except Exception as err:
        cache.update(request_meta_data['session_id'], FINAL_VIDEO_FORMAT_CONVERSATION_FAILED, True)
        log.error(
            "final_video_conversion failed: {}".format(err),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})


def final_ffmpeg_audio_addition(request_meta_data, paths):
    try:
        if file_exists(paths['result_output_video_path']):
            ffmpeg_audio_addition = subprocess.run(
                ["ffmpeg", "-y", "-i", paths['final_output_video_path_without_audio'], "-i",
                 paths['extracted_audio_path'], paths['final_output_video_path']])
            cache.update(request_meta_data['session_id'], FINAL_VIDEO_AUDIO_MERGE_COMPLETED, True)
            log.info(
                "Final video audio merge completed for video: {}".format(paths['result_output_video_path']),
                extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})

        else:
            cache.update(request_meta_data['session_id'], FINAL_VIDEO_AUDIO_MERGE_FAILED, True)
            raise Exception("File not found for ffmpeg audio addition: " + paths['result_output_video_path'])

    except Exception as err:
        cache.update(request_meta_data['session_id'], FINAL_VIDEO_AUDIO_MERGE_FAILED, True)
        log.error(
            "final_audio_addition failed: {}".format(err),
            extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
