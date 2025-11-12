from collections import Counter
import numpy as np


def get_landmark_min_max_mean(landmark, data):
    landmark_min = round(data[landmark].min(), 6)
    landmark_max = round(data[landmark].max(), 6)
    landmark_mean = round(data[landmark].mean(), 6)
    return landmark_min, landmark_max, landmark_mean


def get_iris_landmark_min_max_mean(iris_parameter, data):
    iris_values = []
    i = 0
    iris_vales_count = Counter(data[iris_parameter]).most_common()
    for k, v in iris_vales_count:
        if k != 0.0 and v > 1:
            iris_values.insert(i, k)
            i = i + 1
    return min(iris_values), max(iris_values), (sum(iris_values) / len(iris_values))


def find_center(a, b):
    """
    helper function to calculate center point
    """
    x = (a[0] + b[0]) / 2
    y = (a[1] + b[1]) / 2
    z = (a[2] + b[2]) / 2
    center = np.array([x, y, z])
    return center


def find_angle(a, b, c):
    """
    b ---> mid point
    helper function to calculate angle between two vectors from the edge of mouth
    """

    ba = a - b
    bc = c - b

    cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
    angle = np.arccos(cosine_angle)
    return angle


def find_up_and_down_ratio(u, m, l):
    """
    distance ratio from nose brigde to right_eye to nose_brigde to left_eye
    """
    l1 = np.sqrt(np.power((u[0] - m[0]), 2) + np.power((u[1] - m[1]), 2))
    l2 = np.sqrt(np.power((l[0] - m[0]), 2) + np.power((l[1] - m[1]), 2))
    ratio = l2 / l1
    return ratio


def find_left_and_right_ratio(l, r, n):
    """
    distance ratio from nose brigde to right_eye to nose_brigde to left_eye
    """
    l1 = np.sqrt(np.power((l[0] - n[0]), 2) + np.power((l[1] - n[1]), 2))
    l2 = np.sqrt(np.power((r[0] - n[0]), 2) + np.power((r[1] - n[1]), 2))
    ratio = l2 / l1
    return ratio
