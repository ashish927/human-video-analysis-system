from src.util.constants.cache_constant import *


class SpeakExecutionRule(object):
    def should_run(self, config, execution_parameters):
        if config.speak == 1 and (execution_parameters.get(MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_COMPLETED)
                                  or execution_parameters.get(MEDIAPIPE_IRIS_AND_FACE_CSV_LANDMARK_GENERATION_FAILED)) \
                and execution_parameters.get(SPEAK_PREDICTION_PKL_GENERATION_STARTED) is False:
            return True
        else:
            return False
