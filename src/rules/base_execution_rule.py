from src.util.constants.cache_constant import *


class BaseExecutionRule(object):

    def should_run(self, config, execution_parameters):
        if execution_parameters.get(VIDEO_FRAMES_EXTRACTION_INTO_PKL_COMPLETED):
            return True
        else:
            return False
