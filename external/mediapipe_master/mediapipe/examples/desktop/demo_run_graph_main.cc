// Copyright 2019 The MediaPipe Authors.
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.
//
// An example of sending OpenCV webcam frames into a MediaPipe graph.
#include <cstdlib>
#include <iostream>
#include <fstream>
#include <mutex>
#include <string.h>
#include <sstream>

#include "absl/strings/str_cat.h"
#include "absl/strings/str_split.h"
#include "absl/strings/string_view.h"

#include "exif.h"

#include "absl/flags/flag.h"
#include "absl/flags/parse.h"
#include "mediapipe/framework/calculator_framework.h"
#include "mediapipe/framework/formats/image_frame.h"
#include "mediapipe/framework/formats/image_frame_opencv.h"
#include "mediapipe/framework/port/file_helpers.h"
#include "mediapipe/framework/port/opencv_highgui_inc.h"
#include "mediapipe/framework/port/opencv_imgproc_inc.h"
#include "mediapipe/framework/port/opencv_video_inc.h"
#include "mediapipe/framework/port/parse_text_proto.h"
#include "mediapipe/framework/port/status.h"


#include "mediapipe/framework/formats/landmark.pb.h"
#include "mediapipe/framework/formats/detection.pb.h"

#include "mediapipe/calculators/util/landmarks_to_render_data_calculator.pb.h"
#include "mediapipe/framework/formats/image_file_properties.pb.h"


constexpr char kInputStream[] = "input_video";
constexpr char kInputForPropsStream[] = "input_image_bytes";
constexpr char kOutputStream[] = "output_video";
constexpr char kWindowName[] = "MediaPipe";
constexpr char kIrisLandmark[] = "face_landmarks_with_iris";
constexpr char kMultiFaceLandmark[] = "multi_face_landmarks";
constexpr char kIrisRightLandmark[] = "right_iris_landmarks";
constexpr char kIrisLeftLandmark[] = "left_iris_landmarks";
constexpr char kLeftIrisDepthMmStream[] = "left_iris_depth_mm";
constexpr char kRightIrisDepthMmStream[] = "right_iris_depth_mm";


std::mutex logMutex;

std::string landmarkFile;

typedef unsigned char byte;

int face_detection_numbers;


ABSL_FLAG(std::string, calculator_graph_config_file, "",
          "Name of file containing text format CalculatorGraphConfig proto.");
ABSL_FLAG(std::string, input_video_path, "",
          "Full path of video to load. "
          "If not provided, attempt to use a webcam.");
ABSL_FLAG(std::string, output_video_path, "",
          "Full path of where to save result (.mp4 only). "
          "If not provided, show result in a window.");
ABSL_FLAG(std::string, pwd_id, "",
          "Id of pwd for generating csv.");
ABSL_FLAG(std::string, session_id, "",
          "session id of pwd for generating csv");
ABSL_FLAG(std::string, output_csv_path, "",
          "Full path of where to save csv result.");
ABSL_FLAG(std::string, input_pwd_identification_csv_path, "",
          "Full path of pwd identification. "
          "If not provided, throw error.");

bool fileExists(std::string& fileName) {
    return static_cast<bool>(std::ifstream(fileName));
}


template <typename landmarkfilename, typename T1, typename T2, typename T3, typename T4, typename T5, typename T6, typename T7, typename T8, typename T9, typename T10, typename T11, typename T12, typename T13, typename T14, typename T15, typename T16, typename T17, typename T18, typename T19 >
bool writeLandmarkCsvFirstRowFile(landmarkfilename &landmarkFileName, T1 pwdId, T2 sessionId, T3 width, T4 height, T5 fps, T6 frameNumber, T7 areaLeft, 
      T8 areaRight, T9 leftIrisCenterX, T10 rightIrisCenterX, T11 rightIrisCenterY, T12 leftIrisCenterY, T13 irisSize, T14 chinDepth, T15 facePresence, T16 pwdPresence, T17 faceDetectedNumbers ,T18 activityStartTime, T19 activityEndTime) {
    std::lock_guard<std::mutex> csvLock(logMutex);
    std::fstream file;
    file.open (landmarkFileName, std::ios::out | std::ios::app);
    if (file) {
        file << "\"" << pwdId << "\",";
        file << "\"" << sessionId << "\",";
        file << "\"" << width << "\",";
        file << "\"" << height << "\",";
        file << "\"" << fps << "\",";
        file << "\"" << frameNumber << "\",";
        file << "\"" << areaLeft << "\",";
        file << "\"" << areaRight << "\",";
        file << "\"" << leftIrisCenterX << "\",";
        file << "\"" << rightIrisCenterX << "\",";
        file << "\"" << rightIrisCenterY << "\",";
        file << "\"" << leftIrisCenterY << "\",";

        file << "\"" << irisSize << "\",";
        file << "\"" << chinDepth << "\",";
        file << "\"" << facePresence << "\",";
        file << "\"" << pwdPresence << "\",";
        file << "\"" << faceDetectedNumbers << "\",";
        file << "\"" << activityStartTime << "\",";

        file << "\"" << activityEndTime << "\",";

        file << "\"" << "leftIrisDepthInCm" << "\",";
        file << "\"" << "rightIrisDepthInCm" << "\",";

        file << "\"" << "leftAndRightIrisDepthAvg" << "\",";

        file << "\"" << "leftIrisCenter_x"<< "\",";
        file << "\"" <<"leftIrisCenter_y" << "\",";
        file << "\"" << "leftIrisCenter_z"<< "\",";

        file << "\"" << "leftIrisLeft_x" << "\",";
        file << "\"" << "leftIrisLeft_y" << "\",";
        file << "\"" << "leftIrisLeft_z" << "\",";

        file << "\"" << "leftIrisTop_x" << "\",";
        file << "\"" << "leftIrisTop_y" << "\",";
        file << "\"" << "leftIrisTop_z" << "\",";

        file << "\"" << "leftIrisRight_x" << "\",";
        file << "\"" << "leftIrisRight_y" << "\",";
        file << "\"" << "leftIrisRight_z" << "\",";

        file << "\"" << "leftIrisBottom_x" << "\",";
        file << "\"" << "leftIrisBottom_y" << "\",";
        file << "\"" << "leftIrisBottom_z" << "\",";

        file << "\"" << "rightIrisCenter_x" << "\",";
        file << "\"" << "rightIrisCenter_y" << "\",";
        file << "\"" << "rightIrisCenter_z" << "\",";

        file << "\"" << "rightIrisLeft_x" << "\",";
        file << "\"" << "rightIrisLeft_y" << "\",";
        file << "\"" << "rightIrisLeft_z" << "\",";

        file << "\"" << "rightIrisTop_x" << "\",";
        file << "\"" << "rightIrisTop_y" << "\",";
        file << "\"" << "rightIrisTop:z" << "\",";

        file << "\"" << "rightIrisRight_x" << "\",";
        file << "\"" << "rightIrisRight_y" << "\",";
        file << "\"" << "rightIrisRight_z" << "\",";

        file << "\"" << "rightIrisBottom_x" << "\",";
        file << "\"" << "rightIrisBottom_y" << "\",";
        file << "\"" << "rightIrisBottom_z" << "\",";

        for(int i = 0; i < 468; i++){
          file << "\"" << "x"+std::to_string(i) << "\",";
          file << "\"" <<"y"+std::to_string(i) << "\",";
          file << "\"" << "z"+std::to_string(i)<< "\",";
        }


        file <<  std::endl;
        return true;
    } else {
        return false;
    }
}


template <typename landmarkfilename, typename T1, typename T2, typename T3, typename T4, typename T5, typename T6, typename T7, typename T8, typename T9, typename T10, typename T11, typename T12, typename T13, typename T14, typename T15, typename T16, typename T17, typename T18, typename T19, typename T20, typename T21, typename T22, typename T23, typename T24, typename T25 >
bool writeLandmarkCsvFile(landmarkfilename &landmarkFileName, T1 pwdId, T2 sessionId, T3 width, T4 height, T5 fps, T6 frameNumber, T7 areaLeft,
      T8 areaRight, T9 leftIrisCenterX, T10 rightIrisCenterX, T11 rightIrisCenterY, T12 leftIrisCenterY, T13 irisSize, T14 chinDepth, T15 facePresence, T16 pwdPresence, T17 faceDetectedNumbers, T18 activityStartTime, T19 activityEndTime, T20 leftIrisDepthInCm, T21 rightIrisDepthInCm, T22 leftAndRightIrisDepthAvg,
       T23 leftIrisList, T24 rightIrisList, T25 faceMashList) {
    std::lock_guard<std::mutex> csvLock(logMutex);
    std::fstream file;
    file.open (landmarkFileName, std::ios::out | std::ios::app);
    if (file) {
        file << "\"" << pwdId << "\",";
        file << "\"" << sessionId << "\",";
        file << "\"" << width << "\",";
        file << "\"" << height << "\",";
        file << "\"" << fps << "\",";
        file << "\"" << frameNumber << "\",";
        file << "\"" << areaLeft << "\",";
        file << "\"" << areaRight << "\",";
        file << "\"" << leftIrisCenterX << "\",";
        file << "\"" << rightIrisCenterX << "\",";
        file << "\"" << rightIrisCenterY << "\",";
        file << "\"" << leftIrisCenterY << "\",";

        file << "\"" << irisSize << "\",";
        file << "\"" << chinDepth << "\",";
        file << "\"" << facePresence << "\",";
        file << "\"" << pwdPresence << "\",";
        file << "\"" << faceDetectedNumbers << "\",";
        file << "\"" << activityStartTime << "\",";

        file << "\"" << activityEndTime << "\",";

        file << "\"" << leftIrisDepthInCm << "\",";
        file << "\"" << rightIrisDepthInCm << "\",";

        file << "\"" << leftAndRightIrisDepthAvg << "\",";


        for(int i = 0; i < leftIrisList.landmark_size(); i++){
          file << "\"" << leftIrisList.landmark(i).x() << "\",";
          file << "\"" <<leftIrisList.landmark(i).y() << "\",";
          file << "\"" << leftIrisList.landmark(i).z()<< "\",";
        }

        for(int i = 0; i < rightIrisList.landmark_size(); i++){
          file << "\"" << rightIrisList.landmark(i).x() << "\",";
          file << "\"" << rightIrisList.landmark(i).y() << "\",";
          file << "\"" << rightIrisList.landmark(i).z()<< "\",";
        }

        for(int i = 0; i < faceMashList.landmark_size(); i++){
          file << "\"" << faceMashList.landmark(i).x() << "\",";
          file << "\"" << faceMashList.landmark(i).y() << "\",";
          file << "\"" << faceMashList.landmark(i).z()<< "\",";
        }


        file <<  std::endl;
        return true;
    } else {
        return false;
    }
}

// 35 MM sensor has dimensions 36 mm x 24 mm, so diagonal length is
// sqrt(36^2 + 24^2).
static const double SENSOR_DIAGONAL_35MM = std::sqrt(1872.0);

absl::StatusOr<double> ComputeFocalLengthInPixels(int image_width,
                                                  int image_height,
                                                  double focal_length_35mm,
                                                  double focal_length_mm) {
  // TODO: Allow returning image file properties even when focal length
  // computation is not possible.
  if (image_width == 0 || image_height == 0) {
    return absl::InternalError(
        "Image dimensions should be non-zero to compute focal length in "
        "pixels.");
  }
  if (focal_length_mm == 0) {
    return absl::InternalError(
        "Focal length in mm should be non-zero to compute focal length in "
        "pixels.");
  }
  if (focal_length_35mm == 0) {
    return absl::InternalError(
        "Focal length in 35 mm should be non-zero to compute focal length in "
        "pixels.");
  }
  // Derived from
  // https://en.wikipedia.org/wiki/35_mm_equivalent_focal_length#Calculation.
  /// Using focal_length_35mm = focal_length_mm * SENSOR_DIAGONAL_35MM /
  /// sensor_diagonal_mm, we can calculate the diagonal length of the sensor in
  /// millimeters i.e. sensor_diagonal_mm.
  double sensor_diagonal_mm =
      SENSOR_DIAGONAL_35MM / focal_length_35mm * focal_length_mm;
  // Note that for the following computations, the longer dimension is treated
  // as image width and the shorter dimension is treated as image height.
  int width = image_width;
  int height = image_height;
  if (image_height > image_width) {
    width = image_height;
    height = image_width;
  }
  double inv_aspect_ratio = (double)height / width;
  // Compute sensor width.
  /// Using Pythagoras theorem, sensor_width^2 + sensor_height^2 =
  /// sensor_diagonal_mm^2. We can substitute sensor_width / sensor_height with
  /// the aspect ratio calculated in pixels to compute the sensor width.
  double sensor_width = std::sqrt((sensor_diagonal_mm * sensor_diagonal_mm) /
                                  (1.0 + inv_aspect_ratio * inv_aspect_ratio));

  // Compute focal length in pixels.
  double focal_length_pixels = width * focal_length_mm / sensor_width;
  return focal_length_pixels;
}


absl::Status RunMPPGraph() {


  std::string filename = absl::GetFlag(FLAGS_output_csv_path);
  landmarkFile = filename;

  if(!fileExists(landmarkFile))
      writeLandmarkCsvFirstRowFile(landmarkFile, "pwdId", "sessionId", "width", "height", "fps", "frameNumber", "areaLeft", "areaRight", "leftIrisCenterX", "rightIrisCenterX", "rightIrisCenterY", "leftIrisCenterY", "irisSize", "chinDepth", "facePresence", "pwdPresence", "faceDetectedNumbers", "activityStartTime", "activityEndTime");


 
  std::string calculator_graph_config_contents;
  MP_RETURN_IF_ERROR(mediapipe::file::GetContents(
      absl::GetFlag(FLAGS_calculator_graph_config_file),
      &calculator_graph_config_contents));
  LOG(INFO) << "Get calculator graph config contents: "
            << calculator_graph_config_contents;
  mediapipe::CalculatorGraphConfig config =
      mediapipe::ParseTextProtoOrDie<mediapipe::CalculatorGraphConfig>(
          calculator_graph_config_contents);

  LOG(INFO) << "Initialize the calculator graph.";
  mediapipe::CalculatorGraph graph;
  MP_RETURN_IF_ERROR(graph.Initialize(config));

  LOG(INFO) << "Initialize the camera or load the video.";
  cv::VideoCapture capture;
  //capture.set(cv::CAP_PROP_FPS, 30);

  const bool load_video = !absl::GetFlag(FLAGS_input_video_path).empty();
  if (load_video) {
    capture.open(absl::GetFlag(FLAGS_input_video_path));
  } else {
    capture.open(0);
  }
  RET_CHECK(capture.isOpened());

  cv::VideoWriter writer;
  const bool save_video = !absl::GetFlag(FLAGS_output_video_path).empty();
  if (!save_video) {
    cv::namedWindow(kWindowName, /*flags=WINDOW_AUTOSIZE*/ 1);
#if (CV_MAJOR_VERSION >= 3) && (CV_MINOR_VERSION >= 2)
    capture.set(cv::CAP_PROP_FRAME_WIDTH, 640);
    capture.set(cv::CAP_PROP_FRAME_HEIGHT, 480);
    //capture.set(cv::CAP_PROP_FPS, 30);
#endif
  }

  mediapipe::ImageFileProperties properties;
  properties.set_image_width(capture.get(cv::CAP_PROP_FRAME_WIDTH));
  properties.set_image_height(capture.get(cv::CAP_PROP_FRAME_HEIGHT));
  properties.set_focal_length_mm(2.48);
  properties.set_focal_length_35mm(24);

  ASSIGN_OR_RETURN(auto focal_length_pixels,
                   ComputeFocalLengthInPixels(properties.image_width(),
                                              properties.image_height(),
                                              properties.focal_length_35mm(),
                                              properties.focal_length_mm()));
  properties.set_focal_length_pixels(focal_length_pixels);

  std::map<std::string, mediapipe::Packet> side_packets = {
        {"image_properties",
         mediapipe::MakePacket<mediapipe::ImageFileProperties>(properties)}
    };

  
  LOG(INFO) << "Start running the calculator graph.";
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller poller,
                   graph.AddOutputStreamPoller(kOutputStream));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller iris_landmarks_poller,
                   graph.AddOutputStreamPoller(kIrisLandmark));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller iris_left_landmarks_poller,
                   graph.AddOutputStreamPoller(kIrisLeftLandmark));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller iris_right_landmarks_poller,  
                   graph.AddOutputStreamPoller(kIrisRightLandmark));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller presence_poller,
                   graph.AddOutputStreamPoller("landmark_presence"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller face_detection_presence_poller,
                   graph.AddOutputStreamPoller("face_detections"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller face_presence_poller,
                   graph.AddOutputStreamPoller("face_landmark_presence"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller left_iris_depth_poller,
                   graph.AddOutputStreamPoller(kLeftIrisDepthMmStream));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller right_iris_depth_poller,
                   graph.AddOutputStreamPoller(kRightIrisDepthMmStream));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller multi_face_landmarks_poller,
                   graph.AddOutputStreamPoller(kMultiFaceLandmark));
  
  MP_RETURN_IF_ERROR(graph.StartRun(side_packets));

  LOG(INFO) << "Start grabbing and processing frames.";
  LOG(INFO) << capture.get(cv::CAP_PROP_FRAME_COUNT);
  double fps = capture.get(cv::CAP_PROP_FPS);

  int temp_fps = fps;
  int temp_frame = -1;

  double total_frames = capture.get(cv::CAP_PROP_FRAME_COUNT);
  double activity_end_time = 0;

  bool grab_frames = true;


  std::string pwd_identification_filename = absl::GetFlag(FLAGS_input_pwd_identification_csv_path);
  std::fstream pwd_identification_csv;
  pwd_identification_csv.open(pwd_identification_filename, std::ios::in);
  if (!pwd_identification_csv) {
        std::cerr << "error: file open failed " << pwd_identification_filename << ".\n";
    }
  std::string identification_csv_data;
  pwd_identification_csv >> identification_csv_data;
  //LOG(INFO) << identification_csv_data;

  while (grab_frames) {

    std::string session_leave;
    double chinDepth;
    double noseDepth;
    double headDepth;
    double iris_size;
    double difference;

    std::vector<std::string> identification_csv_data_vector;

    // Capture opencv camera or video frame.
    int frame_number = capture.get(cv::CAP_PROP_POS_FRAMES);

    temp_frame++;

    double activity_time = ((double)frame_number/fps/60.0);
    activity_end_time = activity_time;

    if(temp_frame  == temp_fps){
            activity_end_time = (frame_number + 1) / fps / 60.0;
            temp_frame = -1;
    }
    

    cv::Mat camera_frame_raw;
    capture >> camera_frame_raw;
    if (camera_frame_raw.empty()) {
      if (!load_video) {
        LOG(INFO) << "Ignore empty frames from camera.";
        continue;
      }
      LOG(INFO) << "Empty frame, end of video reached.";
      break;
    }
    cv::Mat camera_frame;
    cv::cvtColor(camera_frame_raw, camera_frame, cv::COLOR_BGR2RGB);
    if (!load_video) {
      cv::flip(camera_frame, camera_frame, /*flipcode=HORIZONTAL*/ 1);
    }

    // Wrap Mat into an ImageFrame.
    auto input_frame = absl::make_unique<mediapipe::ImageFrame>(
        mediapipe::ImageFormat::SRGB, camera_frame.cols, camera_frame.rows,
        mediapipe::ImageFrame::kDefaultAlignmentBoundary);
    cv::Mat input_frame_mat = mediapipe::formats::MatView(input_frame.get());
    camera_frame.copyTo(input_frame_mat);

    // Send image packet into the graph.
    size_t frame_timestamp_us =
        (double)cv::getTickCount() / (double)cv::getTickFrequency() * 1e6;

    MP_RETURN_IF_ERROR(graph.AddPacketToInputStream(
        kInputStream, mediapipe::Adopt(input_frame.release())
                          .At(mediapipe::Timestamp(frame_timestamp_us))));



    // Get the graph result packet, or stop if that fails.
    mediapipe::Packet packet;
    if (!poller.Next(&packet)) break;
    auto& output_frame = packet.Get<mediapipe::ImageFrame>();

    mediapipe::Packet presence_packet;
    if (!presence_poller.Next(&presence_packet)) break;
    auto is_landmark_present = presence_packet.Get<bool>();

    mediapipe::Packet face_presence_packet;
    if (!face_presence_poller.Next(&face_presence_packet)) break;
    auto is_face_landmark_present = face_presence_packet.Get<bool>();

    mediapipe::Packet iris_landmarks_packet;
    mediapipe::NormalizedLandmarkList face_landmarks_with_iris;

    mediapipe::Packet iris_left_landmarks_packet;
    mediapipe::NormalizedLandmarkList iris_left;

    mediapipe::Packet iris_right_landmarks_packet;
    mediapipe::NormalizedLandmarkList iris_right;

    mediapipe::Packet multi_face_landmarks_packet;
    std::vector<mediapipe::NormalizedLandmarkList> multi_face_landmarks;

    mediapipe::Packet face_detection_presence_packet;
    std::vector<mediapipe::Detection> face_presence_detections;

    if(face_detection_presence_poller.QueueSize() != 0){
      if (!face_detection_presence_poller.Next(&face_detection_presence_packet)) break;
      face_presence_detections = face_detection_presence_packet.Get<std::vector<mediapipe::Detection>>();
    }

    face_detection_numbers = face_presence_detections.size();


    if (is_landmark_present && is_face_landmark_present) {


      if (!iris_landmarks_poller.Next(&iris_landmarks_packet)) break;
         face_landmarks_with_iris = iris_landmarks_packet.Get<mediapipe::NormalizedLandmarkList>();

      if (!iris_left_landmarks_poller.Next(&iris_left_landmarks_packet)) break;
         iris_left = iris_left_landmarks_packet.Get<mediapipe::NormalizedLandmarkList>();


      if (!iris_right_landmarks_poller.Next(&iris_right_landmarks_packet)) break;
         iris_right = iris_right_landmarks_packet.Get<mediapipe::NormalizedLandmarkList>();

      if (!multi_face_landmarks_poller.Next(&multi_face_landmarks_packet)) break;
         multi_face_landmarks = multi_face_landmarks_packet.Get<std::vector<mediapipe::NormalizedLandmarkList>>();

      mediapipe::Packet left_iris_depth_packet;
      if (!left_iris_depth_poller.Next(&left_iris_depth_packet)) {
        return absl::UnknownError(
            "Failed to get packet from output stream 'left_iris_depth_mm'.");
      }
      const auto& left_iris_depth_mm = left_iris_depth_packet.Get<float>();
      const int left_iris_depth_cm = std::round(left_iris_depth_mm / 10);

      mediapipe::Packet right_iris_depth_packet;
      if (!right_iris_depth_poller.Next(&right_iris_depth_packet)) {
        return absl::UnknownError(
            "Failed to get packet from output stream 'right_iris_depth_mm'.");
      }
      const auto& right_iris_depth_mm = right_iris_depth_packet.Get<float>();
      const int right_iris_depth_cm = std::round(right_iris_depth_mm / 10);

      const double leftAndRightIrisDepthAvg = (left_iris_depth_cm + right_iris_depth_cm ) / 2 ;


        double sizeXLeft = iris_left.landmark(3).x() - iris_left.landmark(1).x();
        double sizeYLeft = iris_left.landmark(4).y() - iris_left.landmark(2).y();

        double areaLeft = abs(sizeXLeft * sizeYLeft);

        double sizeXRight = iris_right.landmark(3).x() - iris_right.landmark(1).x();
        double sizeYRight = iris_right.landmark(4).y() - iris_right.landmark(2).y();

        double areaRight = abs(sizeYRight * sizeXRight);

        bool center = false;
        difference = abs(areaLeft - areaRight) / fmax(areaLeft, areaRight);
          

        double rightIrisCenterX = abs(face_landmarks_with_iris.landmark(263).x() - iris_right.landmark(0).x())/iris_right.landmark(0).x();
        
        double rightIrisCenterX1 = abs(face_landmarks_with_iris.landmark(264).x() - iris_right.landmark(0).x())/iris_right.landmark(0).x();

        double leftIrisCenterX = abs(face_landmarks_with_iris.landmark(33).x() - iris_left.landmark(0).x())/iris_left.landmark(0).x();
        
        double leftIrisCenterX1 = abs(face_landmarks_with_iris.landmark(34).x() - iris_left.landmark(0).x())/iris_left.landmark(0).x();

        double rightIrisCenterY = abs(face_landmarks_with_iris.landmark(374).y() - iris_right.landmark(0).y())/iris_right.landmark(0).y();

        double rightIrisCenterY1 = abs(face_landmarks_with_iris.landmark(386).y() - face_landmarks_with_iris.landmark(374).y())/face_landmarks_with_iris.landmark(374).y();

        double leftIrisCenterY = abs(face_landmarks_with_iris.landmark(145).y() - iris_left.landmark(0).y())/iris_left.landmark(0).y();

        double leftIrisCenterY1 = abs(face_landmarks_with_iris.landmark(159).y() - face_landmarks_with_iris.landmark(145).y())/face_landmarks_with_iris.landmark(145).y();

        chinDepth = face_landmarks_with_iris.landmark(152).y();
        noseDepth = face_landmarks_with_iris.landmark(2).y();
        headDepth = face_landmarks_with_iris.landmark(10).y();

        iris_size = fmax(abs(iris_left.landmark(3).x() - iris_left.landmark(1).x()), 
                       abs(iris_right.landmark(4).y() - iris_right.landmark(2).y())) / 3;

        if(iris_size != 0){
          iris_size = trunc(500 / iris_size / 11.7) / 100;
        }else{
          iris_size = 0;
        }

        pwd_identification_csv >> identification_csv_data;
        std::stringstream ss(identification_csv_data);
        while (ss.good()) {
            std::string substr;
            getline(ss, substr, ',');
            identification_csv_data_vector.push_back(substr);
        }
        LOG(INFO) << "identification csv values" << identification_csv_data_vector[0] << identification_csv_data_vector[1] << identification_csv_data_vector[2];
        double identification_csv_frame_number = std::stod(identification_csv_data_vector[0]);
        double identification_csv_pwd_presence = std::stod(identification_csv_data_vector[1]);
        double identification_csv_pwd_index = std::stod(identification_csv_data_vector[2]);
       
       if(identification_csv_frame_number == std::stod(frame_number) && identification_csv_pwd_presence == 1){
       
          writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), 640, 480,  temp_fps, capture.get(cv::CAP_PROP_POS_FRAMES), areaLeft, areaRight,  leftIrisCenterX,  rightIrisCenterX, rightIrisCenterY,leftIrisCenterY , iris_size, chinDepth,"Yes", "Yes", face_detection_numbers, activity_time, activity_end_time, left_iris_depth_cm, right_iris_depth_cm, leftAndRightIrisDepthAvg, iris_left, iris_right, multi_face_landmarks[identification_csv_pwd_index]);

        }else{
             
             writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), 640, 480,  temp_fps, capture.get(cv::CAP_PROP_POS_FRAMES), areaLeft, areaRight,  leftIrisCenterX,  rightIrisCenterX, rightIrisCenterY,leftIrisCenterY , iris_size, chinDepth,"Yes", "No", face_detection_numbers, activity_time, activity_end_time, left_iris_depth_cm, right_iris_depth_cm, leftAndRightIrisDepthAvg, iris_left, iris_right, multi_face_landmarks[0]);


        }
       
  
    }else{
        session_leave = "Leave";
        writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), 640, 480,  temp_fps, capture.get(cv::CAP_PROP_POS_FRAMES), 0.0, 0.0, 0.0, 0.0, 0.0,0.0 , iris_size, chinDepth,"No", "No", face_detection_numbers, activity_time, activity_end_time, 0, 0, 0, iris_left, iris_right, multi_face_landmarks[0]);

    }
     
    // Convert back to opencv for display or saving.
    cv::Mat output_frame_mat = mediapipe::formats::MatView(&output_frame);
    cv::cvtColor(output_frame_mat, output_frame_mat, cv::COLOR_RGB2BGR);

    if (save_video) {
      if (!writer.isOpened()) {
        LOG(INFO) << "Prepare video writer.";
        writer.open(absl::GetFlag(FLAGS_output_video_path),
                    mediapipe::fourcc('a', 'v', 'c', '1'),  // .mp4
                    capture.get(cv::CAP_PROP_FPS), output_frame_mat.size());
        RET_CHECK(writer.isOpened());
      }
      
      writer.write(output_frame_mat);
      LOG(INFO) << capture.get(cv::CAP_PROP_POS_FRAMES) << ": "<< "frame added, "<< fps << ": FPS, " << activity_time << ": Video Time ";
    } else {
      cv::imshow(kWindowName, output_frame_mat);
      // Press any key to exit.
      const int pressed_key = cv::waitKey(5);
      if (pressed_key >= 0 && pressed_key != 255) grab_frames = false;
    }
  }

  LOG(INFO) << "Shutting down.";
  if (writer.isOpened()) writer.release();
  pwd_identification_csv.close();
  MP_RETURN_IF_ERROR(graph.CloseInputStream(kInputStream));
  return graph.WaitUntilDone();
}

int main(int argc, char** argv) {
  google::InitGoogleLogging(argv[0]);
  absl::ParseCommandLine(argc, argv);
  absl::Status run_status = RunMPPGraph();
  if (!run_status.ok()) {
    LOG(ERROR) << "Failed to run the graph: " << run_status.message();
    return EXIT_FAILURE;
  } else {
    LOG(INFO) << "Success!";
  }
  return EXIT_SUCCESS;
}
