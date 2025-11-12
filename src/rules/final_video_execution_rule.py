from src.util.constants.cache_constant import *


def visual_final_check(config, execution_parameters):
    return (execution_parameters.get(VISUAL_PREDICTION_PKL_GENERATION_COMPLETED)
            or execution_parameters.get(VISUAL_PREDICTION_PKL_GENERATION_FAILED)
            or config.visual != 1)


def emotion_final_check(config, execution_parameters):
    return (execution_parameters.get(EMOTION_PREDICTION_PKL_GENERATION_COMPLETED)
            or execution_parameters.get(EMOTION_PREDICTION_PKL_GENERATION_FAILED)
            or config.emotion != 1)


def hand_gesture_final_check(config, execution_parameters):
    return (execution_parameters.get(HAND_GESTURE_PKL_GENERATION_COMPLETED)
            or execution_parameters.get(HAND_GESTURE_PKL_GENERATION_FAILED)
            or config.hand_gesture != 1)


def speak_final_check(config, execution_parameters):
    return (execution_parameters.get(SPEAK_PREDICTION_PKL_GENERATION_COMPLETED)
            or execution_parameters.get(SPEAK_PREDICTION_PKL_GENERATION_FAILED)
            or config.speak != 1)


class FinalVideoGenerationExecutionRule(object):
    def should_run(self, config, execution_parameters):
        if (execution_parameters.get(FINAL_VIDEO_CSV_GENERATION_STARTED) is False) and (

                visual_final_check(config, execution_parameters)

                and emotion_final_check(config, execution_parameters)

                and hand_gesture_final_check(config, execution_parameters)

                and speak_final_check(config, execution_parameters)):
            return True
        else:
            return False


class FinalVideoConversionExecutionRule(object):
    def should_run(self, config, execution_parameters):
        if (execution_parameters.get(FINAL_VIDEO_FORMAT_CONVERSATION_STARTED) is False) and \
                execution_parameters.get(FINAL_VIDEO_CSV_GENERATION_COMPLETED):
            return True
        else:
            return False
