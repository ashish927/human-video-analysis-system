from typing import Any

from pydantic import BaseModel


class RequestMetaData(BaseModel):
    """A class for holding an request meta data """

    pwd_id: str
    request_id: str
    session_id: str

    def __init__(self, **data: Any):
        super().__init__(**data)
        self.pwd_id = data.get("pwd_id")
        self.session_id = data.get("session_id")
        self.request_id = data.get("request_id")

    def to_dict(self):
        return self.__dict__


class ExecutionConfiguration(BaseModel):
    emotion: int
    hand_gesture: int
    speak: int
    visual: int
    face_mesh_video_writer: int
    openface: int

    def to_dict(self):
        return self.__dict__


class NotificationConfiguration(BaseModel):
    notify: int
    notify_url: str

    def to_dict(self):
        return self.__dict__


class Configuration(BaseModel):
    execution: ExecutionConfiguration
    notification: NotificationConfiguration

    def to_dict(self):
        return self.__dict__


class VideoRequest(BaseModel):
    input_video_path: str
    output_dir_path: str
    configuration: Configuration

    def to_dict(self):
        return self.__dict__
