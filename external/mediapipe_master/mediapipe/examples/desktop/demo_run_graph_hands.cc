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


mediapipe::Packet landmark_packet;
std::vector<mediapipe::NormalizedLandmarkList> landmarks;
    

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

template <typename landmarkfilename, typename T1, typename T2, typename T3, typename T4, typename T5, typename T6, typename T7, typename T8, typename T9 >
bool writeLandmarkCsvFirstRowFile(landmarkfilename &landmarkFileName, T1 pwdId, T2 sessionId, T3 width, T4 height, T5 fps, T6 frameNumber, T7 activityStartTime,
T8 activityEndTime, T9 handPresence, T10 leftHandLandmarkPresence, T11 rightHandLandmarkPresence) {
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
        file << "\"" << handPresence << "\",";
        file << "\"" << leftHandLandmarkPresence << "\",";
        file << "\"" << rightHandLandmarkPresence << "\",";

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

template <typename landmarkfilename, typename T1, typename T2, typename T3, typename T4, typename T5, typename T6, typename T7, typename T8, typename T9, typename T10, typename T11, typename T12, typename T13>
bool writeLandmarkCsvFile(landmarkfilename &landmarkFileName, T1 pwdId, T2 sessionId, T3 width, T4 height, T5 fps, T6 frameNumber, T7 activityStartTime, T8 activityEndTime, T9 handPresence,
T10 leftHandLandmarkPresence, T11 rightHandLandmarkPresence, T12 leftHandLandmarks, T13 rightHandLandmarks) {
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
        file << "\"" << handPresence << "\",";
        file << "\"" << leftHandLandmarkPresence << "\",";
        file << "\"" << rightHandLandmarkPresence << "\",";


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
        writeLandmarkCsvFirstRowFile(landmarkFile, "pwdId", "sessionId", "width", "height",  "fps", "frameNumber",
        "activityStartTime", "activityEndTime", "handPresence", "leftHandLandmarkPresence", "rightHandLandmarkPresence");
  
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

  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller landmark_presence_poller,
                   graph.AddOutputStreamPoller("landmark_presence"));

  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller landmarks_poller,
                   graph.AddOutputStreamPoller("landmarks"));
  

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

  std::string pwd_identification_filename = absl::GetFlag(FLAGS_input_pwd_identification_csv_path);

  std::fstream pwd_identification_csv;

  pwd_identification_csv.open(pwd_identification_filename, std::ios::in);
  if (!pwd_identification_csv) {
        std::cerr << "error: file open failed " << pwd_identification_filename << ".\n";
    }
  std::string identification_csv_data;

  pwd_identification_csv >> identification_csv_data;
  LOG(INFO) << identification_csv_data;

  while (grab_frames) {
    // Capture opencv camera or video frame.
    std::vector<std::string> identification_csv_data_vector;
    int leftHandLandmarkPresence = 0;
    int rightHandLandmarkPresence = 0;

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


    mediapipe::Packet landmark_presence_packet;
    if (!landmark_presence_poller.Next(&landmark_presence_packet)) break;
    auto is_landmark_present = landmark_presence_packet.Get<bool>();
    

    if(is_landmark_present){
      if (!landmarks_poller.Next(&landmark_packet)) break;
       landmarks = landmark_packet.Get<std::vector<mediapipe::NormalizedLandmarkList>>();
       LOG(INFO) << "Landmarks:"<< landmarks.size();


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

        mediapipe::NormalizedLandmarkList empty_landmarks;

        if(identification_csv_frame_number == std::stod(frame_number) && identification_csv_pwd_presence == 1){

           int first_landmark_index = identification_csv_pwd_index * 2;
           int second_landmark_index = first_landmark_index + 1;
           if(first_landmark_index < landmarks.size() && last_landmark_index < landmark.size()){

           writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), "640", "480",
           fps, capture.get(cv::CAP_PROP_POS_FRAMES), activity_time, activity_end_time, is_landmark_present,1, 1,
           landmarks[first_landmark_index], landmarks[second_landmark_index]);

           }else if(first_landmark_index < landmarks.size() && last_landmark_index > landmark.size()){

           writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), "640", "480",
           fps, capture.get(cv::CAP_PROP_POS_FRAMES), activity_time, activity_end_time, is_landmark_present,1, 0,
           landmarks[first_landmark_index], empty_landmarks);

           }else if(first_landmark_index > landmarks.size()){

           writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), "640", "480",
           fps, capture.get(cv::CAP_PROP_POS_FRAMES), activity_time, activity_end_time, is_landmark_present,0, 0,
           empty_landmarks, empty_landmarks);

           }


        }else{
            writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), "640", "480",
           fps, capture.get(cv::CAP_PROP_POS_FRAMES), activity_time, activity_end_time, is_landmark_present,0, 0,
           empty_landmarks, empty_landmarks);
        }

    }else{
            mediapipe::NormalizedLandmarkList emptyLandmarks;
            writeLandmarkCsvFile(landmarkFile, absl::GetFlag(FLAGS_pwd_id), absl::GetFlag(FLAGS_session_id), "640", "480",
            fps, capture.get(cv::CAP_PROP_POS_FRAMES), activity_time, activity_end_time, is_landmark_present,
            emptyLandmarks, emptyLandmarks);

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