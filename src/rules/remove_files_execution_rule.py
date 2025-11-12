from src.util.constants.cache_constant import *


class RemoveFilesExecutionRule(object):
    def should_run(self, config, execution_parameters):
        if execution_parameters.get(FINAL_VIDEO_CSV_GENERATION_COMPLETED) \
                and execution_parameters.get(FINAL_VIDEO_FORMAT_CONVERSATION_COMPLETED) \
                and execution_parameters.get(FINAL_VIDEO_AUDIO_MERGE_COMPLETED) \
                and (execution_parameters.get(REMOVE_FILES) is False):
            return True
        else:
            return False
