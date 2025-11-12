import cv2
import mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from src.cache import cache
import matplotlib.font_manager as fm

import logging as log

log.basicConfig(level=log.DEBUG)

# import tkinter as tk
# from tkinter import ttk
# import argparse

# root = tk.Tk()
#
# fonts = list(set([f.name for f in fm.fontManager.ttflist]))
# fonts.sort()
#
# combo = ttk.Combobox(root, value=fonts)
# combo.pack()

mp_drawing = mp.solutions.drawing_utils
mp_face_mesh = mp.solutions.face_mesh.FaceMesh(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# For webcam input:
drawing_spec = mp_drawing.DrawingSpec(thickness=1, circle_radius=1)
# For fort
font = ImageFont.load_default()


def write_face_mesh(v_writer, image, rows):
    # Flip the image horizontally for a later selfie-view display, and convert
    # the BGR image to RGB.
    try:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        # To improve performance, optionally mark the image as not writeable to
        # pass by reference.
        image.flags.writeable = False
        results = mp_face_mesh.process(image)

        # Draw the face mesh annotations on the image.
        image.flags.writeable = True
        # image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                mp_drawing.draw_landmarks(
                    image=image,
                    landmark_list=face_landmarks,
                    connections=mp.solutions.face_mesh.FACE_CONNECTIONS,
                    landmark_drawing_spec=drawing_spec,
                    connection_drawing_spec=drawing_spec)

            x = results.multi_face_landmarks[0].landmark[0].x
            y = results.multi_face_landmarks[0].landmark[0].y

            shape = image.shape
            relative_x = int(x * shape[1])
            relative_y = int(y * shape[0])
            # Draw rectangular box on face
            cv2.rectangle(image, (relative_x - 100, relative_y - int(shape[0] * 0.5)),
                          (relative_x + 100, relative_y + 80), (239, 255, 196),
                          3)

            # Draw activity reaction on video
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            im_pil = Image.fromarray(image)
            draw = ImageDraw.Draw(im_pil)
            xAix = (relative_x - 100) + 10
            yAix = (relative_y - int(shape[0] * 0.5)) + 18
            text_color_RGB = (196, 255, 239)
            activityCategoryArr = ['Verbal', 'Visual', 'Hand', 'Head', 'Body', 'Emotion', 'Carer']
            font = None
            for arr in activityCategoryArr:
                puttext = arr + " : -"
                for row in rows:
                    # Activity Category , needs to update later
                    activityCategory = row[4]
                    activityCategory = activityCategory.capitalize()
                    # Activity Name , needs to update later
                    activityName = row[5]
                    font = ImageFont.load_default()
                    if (arr == activityCategory):
                        puttext = arr + " : " + activityName
                axis = (xAix, yAix)
                draw.text(axis, puttext, text_color_RGB, font=font)
                yAix = yAix + 20

            open_cv_image = np.array(im_pil)
            image = open_cv_image[:, :, ::-1].copy()

        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        im_pil = Image.fromarray(image)
        draw = ImageDraw.Draw(im_pil)
        xAix = 10
        yAix = 10
        font = None
        puttext = ""
        for row in rows:
            # Activity Category , needs to update later
            activityCategory = row[4]
            # Activity Name , needs to update later
            activityName = row[5]
            if (activityCategory == "STOP_SESSION"):
                puttext = "Stop Session" + " : " + activityName
                text_color_RGB = (255, 0, 0)
                font = ImageFont.load_default()
                axis = (xAix, yAix)
                draw.text(axis, puttext, text_color_RGB, font=font)
        open_cv_image = np.array(im_pil)
        image = open_cv_image[:, :, ::-1].copy()
        v_writer.write(image)
    except Exception as err:
        log.error("Error occured while writting to the video: " + str(err),
                  extra={"request_id": cache.get(cache.get_key()).get('REQUEST_ID')})
