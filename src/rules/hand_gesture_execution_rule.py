from src.util.constants.cache_constant import *


class HandGestureExecutionRule(object):
    def should_run(self, config, execution_parameters):
        if config.hand_gesture == 1 \
                and (execution_parameters.get(MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_COMPLETED)
                     or execution_parameters.get(MEDIAPIPE_HAND_CSV_LANDMARK_GENERATION_FAILED)) \
                and execution_parameters.get(HAND_GESTURE_PKL_GENERATION_STARTED) is False:
            return True
        else:
            return False
