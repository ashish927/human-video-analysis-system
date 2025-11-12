from src.util.constants.cache_constant import *


class PreExecutionRule(object):

    def should_run(self, config, execution_parameters):
        if execution_parameters.get(INITIAL_VIDEO_FORMAT_CONVERSION_COMPLETED) and execution_parameters.get(INITIAL_AUDIO_EXTRACTION_COMPLETED):
            return True
        else:
            return False
