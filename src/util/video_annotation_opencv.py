import logging as log

import cv2

log.basicConfig(level=log.DEBUG)


def write(v_writer, image, rows):
    try:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        text_vertical_align = 75

        for row in rows:
            image_text = str(row[4])+":"+str(row[5])
            cv2.putText(image, image_text, (50, text_vertical_align), cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (0, 255, 255), 2, cv2.LINE_4)
            text_vertical_align = text_vertical_align + 45

        v_writer.write(image)
    except Exception as err:
        log.error("Error occured while writting to the video: " + str(err))
