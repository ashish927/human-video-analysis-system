import pandas as pd
from src.util.file_operation import file_exists, write_csv_first_row, write_csv_row, read_pkl_file
from src.cache import cache
from src import logger
from src.util.constants.cache_constant import *

log = logger.get_logger(__name__)

au_headers = ["AU01_r", "AU02_r", "AU04_r", "AU05_r", "AU06_r", "AU07_r", "AU09_r", "AU10_r", "AU12_r", "AU14_r",
              "AU15_r", "AU17_r", "AU20_r", "AU23_r", "AU25_r", "AU26_r", "AU45_r"]


def process(request_meta_data, paths):
    log.info("Openface final csv creation started",
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
    frames_data = read_pkl_file(paths['video_metadata_pkl_path'])
    openface_data = pd.read_csv(paths['open_face_output_csv_path'], error_bad_lines=False, engine='python')

    # frame data: [pwd_id, session_id, curr_frame, timestamp, activity_start_counter, activity_end_counter,
    # imgFrame]
    if file_exists(paths['final_output_au_csv_path']) is False:
        headers = ["pwdId", "sessionId", "timestamp", "frameNumber",
                   "activityStartTime", "activityEndTime"]
        for val in au_headers:
            headers += ['{}'.format(val)]
        write_csv_first_row(paths['final_output_au_csv_path'], headers)

    for frame_data in frames_data:

        openface_result = openface_data[openface_data["frame"] == frame_data[2]]
        openface_au_row = [frame_data[0], frame_data[1], frame_data[3], frame_data[2], frame_data[4],
                           frame_data[5]]
        if openface_result.empty is False:
            for k in au_headers:
                try:
                    openface_au_row.append(openface_result[k].values[0])
                except KeyError:
                    openface_au_row.append('')
                    pass
        write_csv_row(paths['final_output_au_csv_path'], openface_au_row)
    cache.update(request_meta_data['session_id'], OPENFACE_AU_CSV_GENERATION_COMPLETED, True)
    log.info("Openface final csv creation completed",
             extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
