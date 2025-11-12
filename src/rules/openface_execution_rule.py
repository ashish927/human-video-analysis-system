from src.util.constants.cache_constant import *


class OpenfaceExecutionRule(object):
    def should_run(self, config, execution_parameters):
        if config.openface == 1 and execution_parameters.get(OPENFACE_LANDMARK_CSV_GENERATION_COMPLETED) \
                and execution_parameters.get(OPENFACE_AU_CSV_GENERATION_STARTED) is False:
            return True
        else:
            return False
