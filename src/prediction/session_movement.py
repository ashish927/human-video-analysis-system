from src import logger

log = logger.get_logger(__name__)


def session_leave_check(request_meta_data, frame_number, face_and_iris_landmarks, holistic_landmarks):
    session_result = False
    try:
        face_and_iris_row = face_and_iris_landmarks[face_and_iris_landmarks["frameNumber"] == frame_number]
        holistic_row = holistic_landmarks[holistic_landmarks["frameNumber"] == frame_number]
        if (holistic_row.empty is False) and (face_and_iris_row.empty is False):
            if(face_and_iris_row["faceDetectedNumbers"].values[0]) != 0:
                session_result = False
            elif face_and_iris_row["facePresence"].values[0] == "Yes":
                session_result = False
            elif (face_and_iris_row["facePresence"].values[0] == "No" and face_and_iris_row["irisPresence"].values[
                0] == "No") and \
                    holistic_row["posePresence"].values[0] == 0:
                session_result = True
            elif (face_and_iris_row["facePresence"].values[0] == "No" and face_and_iris_row["irisPresence"].values[
                0] == "No") and (
                    holistic_row["pp11"].values[0] < 0.50 or holistic_row["pp12"].values[0] < 0.50):
                session_result = True
            else:
                session_result = False
    except Exception as err:
        log.error("Session prediction failed:" + str(err),
                  extra={"request_id": request_meta_data['request_id'], "session_id": request_meta_data['session_id']})
        pass

    return session_result
