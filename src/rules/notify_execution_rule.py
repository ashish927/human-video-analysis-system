from src.util.constants.cache_constant import *


class NotifyFailedExecutionRule(object):
    def should_run(self, execution_parameters):
        if execution_parameters.get(INITIAL_VIDEO_FORMAT_CONVERSION_FAILED) \
                or execution_parameters.get(INITIAL_AUDIO_EXTRACTION_FAILED) \
                or execution_parameters.get(PWD_IDENTIFICATION_CSV_GENERATION_FAILED) \
                or execution_parameters.get(VIDEO_FRAMES_EXTRACTION_INTO_PKL_FAILED) \
                or execution_parameters.get(FINAL_VIDEO_CSV_GENERATION_FAILED) \
                or execution_parameters.get(FINAL_VIDEO_FORMAT_CONVERSATION_FAILED) \
                or execution_parameters.get(FINAL_VIDEO_AUDIO_MERGE_FAILED):
            return True
        else:
            return False


class NotifyCompleteExecutionRule(object):
    def should_run(self, execution_parameters):
        if (execution_parameters.get(FINAL_VIDEO_CSV_GENERATION_COMPLETED)
                and execution_parameters.get(FINAL_VIDEO_FORMAT_CONVERSATION_COMPLETED)
                and execution_parameters.get(FINAL_VIDEO_AUDIO_MERGE_COMPLETED)
                and execution_parameters.get(REMOVE_FILES)):
            return True
        else:
            return False
