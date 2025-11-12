import tensorflow as tf
import numpy as np
from src import logger
from src.configuration.settings import settings

log = logger.get_logger(__name__)


# emotion_dict = {0: "Angry", 1: "Disgusted", 2: "Fearful", 3: "Happy", 4: "Neutral", 5: "Sad", 6: "Surprised"}
class EmotionPredictor:
    def __init__(self):
        log.info("loading emotion model", extra={"request_id": "", "session_id": ""})
        # Load the TFLite model and allocate tensors.
        self.interpreter = tf.lite.Interpreter(
            model_path=settings.EMOTION_PREDICTION_MODEL_LOCATION)
        self.interpreter.allocate_tensors()
        # Get input and output tensors.
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()

    def prediction(self, img):
        """
        Helper function to make predictions of emotions
        input - preprocessed input
        Returns one if the predicted emotion is happy else returns zero
        """
        predicted_emotion = None
        try:
            self.interpreter.set_tensor(self.input_details[0]['index'], img)
            self.interpreter.invoke()
            output_data = self.interpreter.get_tensor(self.output_details[0]['index'])
            predicted_class = np.argmax(output_data)
            if predicted_class == 0:
                predicted_emotion = 1  # Happy
            else:
                predicted_emotion = 0  # others
        except Exception as err:
            log.error("Emotion prediction failed for error: {} ".format(err),
                      extra={"request_id": "", "session_id": ""})

        return predicted_emotion
