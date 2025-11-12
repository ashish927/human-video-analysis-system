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

#include "mediapipe/calculators/util/landmarks_to_render_data_calculator.pb.h"


std::mutex logMutex;

constexpr char kInputStream[] = "input_video";
constexpr char kOutputStream[] = "output_video";
constexpr char kWindowName[] = "MediaPipe";


mediapipe::Packet pose_packet;
  mediapipe::NormalizedLandmarkList pose_landmarks;
    
mediapipe::Packet left_hand_packet;
  mediapipe::NormalizedLandmarkList left_hand_landmarks;

mediapipe::Packet right_hand_packet;
  mediapipe::NormalizedLandmarkList right_hand_landmarks;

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

bool fileExists(std::string& fileName) {
    return static_cast<bool>(std::ifstream(fileName));
}

template <typename landmarkfilename, typename T1, typename T2, typename T3, typename T4, typename T5, typename T6, typename T7, typename T8, typename T9, typename T10, typename T11 >
bool writeLandmarkCsvFirstRowFile(landmarkfilename &landmarkFileName, T1 pwdId, T2 sessionId, T3 width, T4 height, T5 fps, T6 frameNumber, T7 activityStartTime, T8 activityEndTime, T9 posePresence, T10 leftHandLandmarkPresence, T11 rightHandLandmarkPresence) {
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
        file << "\"" << activityStartTime << "\",";
        file << "\"" << activityEndTime << "\",";
        file << "\"" << posePresence << "\",";
        file << "\"" << leftHandLandmarkPresence << "\",";
        file << "\"" << rightHandLandmarkPresence << "\",";

      
        for(int i = 0; i < 33; i++){
          file << "\"" << "px"+std::to_string(i) << "\",";
          file << "\"" <<"py"+std::to_string(i) << "\",";
          file << "\"" << "pz"+std::to_string(i)<< "\",";
          file << "\"" << "pv"+std::to_string(i)<< "\",";
          file << "\"" << "pp"+std::to_string(i)<< "\",";

        }

        for(int i = 0; i < 21; i++){
          file << "\"" << "lhx"+std::to_string(i) << "\",";
          file << "\"" <<"lhy"+std::to_string(i) << "\",";
          file << "\"" << "lhz"+std::to_string(i)<< "\",";
        }

       for(int i = 0; i < 21; i++){
          file << "\"" << "rhx"+std::to_string(i) << "\",";
          file << "\"" <<"rhy"+std::to_string(i) << "\",";
          file << "\"" << "rhz"+std::to_string(i)<< "\",";
        }

        file <<  std::endl;
        return true;
    } else {
        return false;
    }
}

template <typename landmarkfilename, typename T1, typename T2, typename T3, typename T4, typename T5, typename T6, typename T7, typename T8, typename T9, typename T10, typename T11, typename T12, typename T13, typename T14>
bool writeLandmarkCsvFile(landmarkfilename &landmarkFileName, T1 pwdId, T2 sessionId, T3 width, T4 height, T5 fps, T6 frameNumber, T7 activityStartTime, T8 activityEndTime, T9 posePresence, T10 leftHandLandmarkPresence, T11 rightHandLandmarkPresence, T12 poseLandmarks, T13 leftHandLandmarks, T14 rightHandLandmarks) {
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
        file << "\"" << activityStartTime << "\",";
        file << "\"" << activityEndTime << "\",";
        file << "\"" << posePresence << "\",";
        file << "\"" << leftHandLandmarkPresence << "\",";
        file << "\"" << rightHandLandmarkPresence << "\",";

      if(poseLandmarks.landmark_size() > 0){
          for(int i = 0; i < poseLandmarks.landmark_size(); i++){
              file << "\"" << poseLandmarks.landmark(i).x() << "\",";
              file << "\"" << poseLandmarks.landmark(i).y() << "\",";
              file << "\"" << poseLandmarks.landmark(i).z()<< "\",";
              file << "\"" << poseLandmarks.landmark(i).visibility()<< "\",";
              file << "\"" << poseLandmarks.landmark(i).presence()<< "\",";
            }
      }else{
          for(int i = 0; i < 33; i++){
                  file << "\"" << 0.0 << "\",";
                  file << "\"" << 0.0 << "\",";
                  file << "\"" << 0.0<< "\",";
                  file << "\"" << 0.0<< "\",";
                  file << "\"" << 0.0<< "\",";
                }
      }

      if(leftHandLandmarks.landmark_size() > 0){
          for(int i = 0; i < leftHandLandmarks.landmark_size(); i++){
              file << "\"" << leftHandLandmarks.landmark(i).x() << "\",";
              file << "\"" << leftHandLandmarks.landmark(i).y() << "\",";
              file << "\"" << leftHandLandmarks.landmark(i).z()<< "\",";
            }
      }else{
          for(int i = 0; i < 21; i++){
              file << "\"" << 0.0 << "\",";
              file << "\"" << 0.0 << "\",";
              file << "\"" << 0.0<< "\",";
            }
      }

      if(rightHandLandmarks.landmark_size() > 0){
          for(int i = 0; i < rightHandLandmarks.landmark_size(); i++){
              file << "\"" << rightHandLandmarks.landmark(i).x() << "\",";
              file << "\"" << rightHandLandmarks.landmark(i).y() << "\",";
              file << "\"" << rightHandLandmarks.landmark(i).z()<< "\",";
            }
      }else{
          for(int i = 0; i < 21; i++){
              file << "\"" << 0.0 << "\",";
              file << "\"" << 0.0 << "\",";
              file << "\"" << 0.0 << "\",";
            }
      }




        file <<  std::endl;
        return true;
    } else {
        return false;
    }
}


absl::Status RunMPPGraph() {
  std::string landmarkFile = absl::GetFlag(FLAGS_output_csv_path);

  if(!fileExists(landmarkFile))
        writeLandmarkCsvFirstRowFile(landmarkFile, "pwdId", "sessionId", "width", "height",  "fps", "frameNumber", "activityStartTime", "activityEndTime", "posePresence", "leftHandLandmarkPresence", "rightHandLandmarkPresence");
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

  LOG(INFO) << "Start running the calculator graph.";
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller poller,
                   graph.AddOutputStreamPoller(kOutputStream));

  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller pose_presence_poller,
                   graph.AddOutputStreamPoller("pose_landmark_presence"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller face_presence_poller,
                   graph.AddOutputStreamPoller("face_landmark_presence"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller left_hand_presence_poller,
                   graph.AddOutputStreamPoller("left_hand_landmark_presence"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller right_hand_presence_poller,
                   graph.AddOutputStreamPoller("right_hand_landmark_presence"));

  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller pose_poller,
                   graph.AddOutputStreamPoller("pose_landmarks"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller left_hand_poller,
                   graph.AddOutputStreamPoller("left_hand_landmarks"));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller right_hand_poller,
                   graph.AddOutputStreamPoller("right_hand_landmarks"));
  MP_RETURN_IF_ERROR(graph.StartRun({}));

  LOG(INFO) << "Start grabbing and processing frames.";
  bool grab_frames = true;

  double fps = capture.get(cv::CAP_PROP_FPS);

  int temp_fps = fps;
  int temp_frame = -1;

  double total_frames = capture.get(cv::CAP_PROP_FRAME_COUNT);
  double activity_end_time = 0;

  LOG(INFO) << "FPS" << fps;

  LOG(INFO) << "total_frames" << total_frames;

  int i = 0;


  while (grab_frames) {
    // Capture opencv camera or video frame.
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

    int frame_number = capture.get(cv::CAP_PROP_POS_FRAMES);

    temp_frame++;

    double activity_time = ((double)frame_number/fps/60.0);
    activity_end_time = activity_time;
    LOG(INFO) << "time: " << activity_time;


    if(temp_frame  == temp_fps){
            activity_end_time = (frame_number + 1) / fps / 60.0;
            temp_frame = -1;
            LOG(INFO) << "end time" << activity_end_time;
    }


    // Get the graph result packet, or stop if that fails.
    mediapipe::Packet packet;
    if (!poller.Next(&packet)) break;
    auto& output_frame = packet.Get<mediapipe::ImageFrame>();


    mediapipe::Packet pose_presence_packet;
    if (!pose_presence_poller.Next(&pose_presence_packet)) break;
    auto is_pose_landmark_present = pose_presence_packet.Get<bool>();

    mediapipe::Packet face_presence_packet;
    if (!face_presence_poller.Next(&face_presence_packet)) break;
    auto is_face_landmark_present = face_presence_packet.Get<bool>();

    mediapipe::Packet left_hand_presence_packet;
    if (!left_hand_presence_poller.Next(&left_hand_presence_packet)) break;
    auto is_left_hand_landmark_present = left_hand_presence_packet.Get<bool>();

    mediapipe::Packet right_hand_presence_packet;
    if (!right_hand_presence_poller.Next(&right_hand_presence_packet)) break;
    auto is_right_hand_landmark_present = right_hand_presence_packet.Get<bool>();

    
    

    if(is_pose_landmark_present){
      if (!pose_poller.Next(&pose_packet)) break;
       pose_landmarks = pose_packet.Get<mediapipe::NormalizedLandmarkList>();
      LOG(INFO) << "Pose:"<< pose_landmarks.landmark_size();
    }
    if(is_left_hand_landmark_present){
      
      if (!left_hand_poller.Next(&left_hand_packet)) break;
      left_hand_landmarks = left_hand_packet.Get<mediapipe::NormalizedLandmarkList>();
      LOG(INFO) << "Left Hand:" << left_hand_landmarks.landmark_size();
    }
    if(is_right_hand_landmark_present){
      
      if (!right_hand_poller.Next(&right_hand_packet)) break;
      right_hand_landmarks = right_hand_packet.Get<mediapipe::NormalizedLandmarkList>();
      LOG(INFO) << "Right Hand:" << right_hand_landmarks.landmark_size();
      
    }

      writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), "640", "480",  fps, capture.get(cv::CAP_PROP_POS_FRAMES), activity_time, activity_end_time, is_pose_landmark_present, is_left_hand_landmark_present, is_right_hand_landmark_present, pose_landmarks, left_hand_landmarks, right_hand_landmarks);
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

      cv::putText(output_frame_mat, 
                  "Total landmark: "+std::to_string(pose_landmarks.landmark_size()), 
                cv::Point(50, 50), 
                cv::FONT_HERSHEY_SIMPLEX, 1, 
                (0, 255, 255), 
                2, 
                cv::LINE_4);

      writer.write(output_frame_mat);
      LOG(INFO) << frame_number <<": frame added"<<", " << fps << ": FPS";
    } else {
      cv::imshow(kWindowName, output_frame_mat);
      // Press any key to exit.
      const int pressed_key = cv::waitKey(5);
      if (pressed_key >= 0 && pressed_key != 255) grab_frames = false;
    }
  }

  LOG(INFO) << "Shutting down.";
  if (writer.isOpened()) writer.release();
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