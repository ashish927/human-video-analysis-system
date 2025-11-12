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

#include "mediapipe/calculators/util/landmarks_to_render_data_calculator.pb.h"


//constexpr char kInputStream[] = "input_video";
constexpr char kInputStream[] = "input_image_bytes";
constexpr char kOutputStream[] = "output_video";
constexpr char kWindowName[] = "MediaPipe";
constexpr char kIrisLandmark[] = "face_landmarks_with_iris";
constexpr char kLeftIrisDepthMmStream[] = "left_iris_depth_mm";
constexpr char kRightIrisDepthMmStream[] = "right_iris_depth_mm";


ABSL_FLAG(std::string, calculator_graph_config_file, "",
          "Name of file containing text format CalculatorGraphConfig proto.");
ABSL_FLAG(std::string, input_video_path, "",
          "Full path of video to load. "
          "If not provided, attempt to use a webcam.");
ABSL_FLAG(std::string, output_video_path, "",
          "Full path of where to save result (.mp4 only). "
          "If not provided, show result in a window.");



static std::string base64Encode(const unsigned char* Data, int DataByte)
{
   // code table
  const char EncodeTable[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    //return value 
  std::string strEncode;
  unsigned char Tmp[4] = { 0 };
  int LineLength = 0;
  for (int i = 0; i < (int)(DataByte / 3); i++)
  {
    Tmp[1] = *Data++;
    Tmp[2] = *Data++;
    Tmp[3] = *Data++;
    strEncode += EncodeTable[Tmp[1] >> 2];
    strEncode += EncodeTable[((Tmp[1] << 4) | (Tmp[2] >> 4)) & 0x3F];
    strEncode += EncodeTable[((Tmp[2] << 2) | (Tmp[3] >> 6)) & 0x3F];
    strEncode += EncodeTable[Tmp[3] & 0x3F];
    if (LineLength += 4, LineLength == 76) { strEncode += "\r\n"; LineLength = 0; }
  }
   // Encode the remaining data
  int Mod = DataByte % 3;
  if (Mod == 1)
  {
    Tmp[1] = *Data++;
    strEncode += EncodeTable[(Tmp[1] & 0xFC) >> 2];
    strEncode += EncodeTable[((Tmp[1] & 0x03) << 4)];
    strEncode += "==";
  }
  else if (Mod == 2)
  {
    Tmp[1] = *Data++;
    Tmp[2] = *Data++;
    strEncode += EncodeTable[(Tmp[1] & 0xFC) >> 2];
    strEncode += EncodeTable[((Tmp[1] & 0x03) << 4) | ((Tmp[2] & 0xF0) >> 4)];
    strEncode += EncodeTable[((Tmp[2] & 0x0F) << 2)];
    strEncode += "=";
  }
 
 
  return strEncode;
}


absl::StatusOr<std::string> ReadFileToString() {
  std::string contents;
  MP_RETURN_IF_ERROR(mediapipe::file::GetContents("/Users/ashishrathore/Downloads/imnewfocal.jpg", &contents));
  return contents;
}


absl::Status RunMPPGraph() {
  ASSIGN_OR_RETURN(const std::string raw_image,
                   ReadFileToString());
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
    capture.set(cv::CAP_PROP_FPS, 30);
#endif
  }

  LOG(INFO) << "Start running the calculator graph.";
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller poller,
                   graph.AddOutputStreamPoller(kOutputStream));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller iris_landmarks_poller,
                   graph.AddOutputStreamPoller(kIrisLandmark));
  ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller presence_poller,
                   graph.AddOutputStreamPoller("landmark_presence"));
  // ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller left_iris_depth_poller,
  //                  graph.AddOutputStreamPoller(kLeftIrisDepthMmStream));
  // ASSIGN_OR_RETURN(mediapipe::OutputStreamPoller right_iris_depth_poller,
  //                  graph.AddOutputStreamPoller(kRightIrisDepthMmStream));
  
  MP_RETURN_IF_ERROR(graph.StartRun({}));

  LOG(INFO) << "Start grabbing and processing frames.";
  LOG(INFO) << capture.get(cv::CAP_PROP_FRAME_COUNT);
  bool grab_frames = true;
  while (grab_frames) {
    // Capture opencv camera or video frame.
    int frame_number = capture.get(cv::CAP_PROP_POS_FRAMES);
    //LOG(INFO) << frame_number;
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


    std::string output;
    std::vector<uchar> buf;
    cv::imencode(".jpg", input_frame_mat, buf);
    auto *enc_msg = reinterpret_cast<unsigned char*>(buf.data());
    easyexif::EXIFInfo result;
    int code = result.parseFrom(raw_image);
    LOG(INFO) << "code" << code;
    if (code) {
      return absl::InternalError("Error parsing EXIF, code: " +
                                 std::to_string(code));
    }
    //output.append(std::string(buf.data()));
    //std::string encoded = base64Encode(enc_msg, buf.size());
    //LOG(INFO) << output;

    // Send image packet into the graph.
    size_t frame_timestamp_us =
        (double)cv::getTickCount() / (double)cv::getTickFrequency() * 1e6;

    // MP_RETURN_IF_ERROR(graph.AddPacketToInputStream(
    //     kInputStream, mediapipe::Adopt(input_frame.release())
    //                       .At(mediapipe::Timestamp(frame_timestamp_us))));

    MP_RETURN_IF_ERROR(graph.AddPacketToInputStream(
      kInputStream, mediapipe::MakePacket<std::string>(raw_image).At(
                        mediapipe::Timestamp(frame_timestamp_us))));




    


    // mediapipe::Packet left_iris_depth_packet;
    // if (!left_iris_depth_poller.Next(&left_iris_depth_packet)) {
    //   return absl::UnknownError(
    //       "Failed to get packet from output stream 'left_iris_depth_mm'.");
    // }
    // const auto& left_iris_depth_mm = left_iris_depth_packet.Get<float>();
    // const int left_iris_depth_cm = std::round(left_iris_depth_mm / 10);
    // std::cout << "Left Iris Depth: " << left_iris_depth_cm << " cm." << std::endl;

    // mediapipe::Packet right_iris_depth_packet;
    // if (!right_iris_depth_poller.Next(&right_iris_depth_packet)) {
    //   return absl::UnknownError(
    //       "Failed to get packet from output stream 'right_iris_depth_mm'.");
    // }
    // const auto& right_iris_depth_mm = right_iris_depth_packet.Get<float>();
    // const int right_iris_depth_cm = std::round(right_iris_depth_mm / 10);
    // std::cout << "Right Iris Depth: " << right_iris_depth_cm << " cm."
    //           << std::endl;


    // Get the graph result packet, or stop if that fails.
    mediapipe::Packet packet;
    if (!poller.Next(&packet)) break;
    auto& output_frame = packet.Get<mediapipe::ImageFrame>();

    mediapipe::Packet presence_packet;
    if (!presence_poller.Next(&presence_packet)) break;
    auto is_landmark_present = presence_packet.Get<bool>();


    mediapipe::Packet iris_landmarks_packet;

    if (is_landmark_present) {


      if (!iris_landmarks_poller.Next(&iris_landmarks_packet)) break;
      auto& face_landmarks_with_iris = iris_landmarks_packet.Get<mediapipe::NormalizedLandmarkList>();
      //auto& first_landmark = face_landmarks_with_iris.landmark(0).x();
         //LOG(INFO) << "face with eye" << face_landmarks_with_iris.landmark_size() << face_landmarks_with_iris.landmark(0).x();

        //  LOG(INFO) << "Start of iris analysis";

        //  double sizeYLeft = face_landmarks_with_iris.landmark(145).y() - face_landmarks_with_iris.landmark(159).y();
        //  double sizeXLeft = face_landmarks_with_iris.landmark(133).x() - face_landmarks_with_iris.landmark(33).x();
        //  double areaLeft = abs(sizeXLeft * sizeYLeft);

        //  double sizeYRight = face_landmarks_with_iris.landmark(386).y() - face_landmarks_with_iris.landmark(374).y();
        //  double sizeXRight = face_landmarks_with_iris.landmark(362).x() - face_landmarks_with_iris.landmark(263).x();
        //  double areaRight = abs(sizeYRight * sizeXRight);

        //   bool center = false;
        //  double difference = abs(areaLeft - areaRight) / fmax(areaLeft, areaRight);
        //   if (difference < 0.25) {
        //     center = true;
        //     LOG(INFO) << "facing center";
        //   }


        // double leftIrisCenterX = abs(face_landmarks_with_iris.landmark(33).x() - face_landmarks_with_iris.landmark(34).x())/face_landmarks_with_iris.landmark(34).x();
        // double rightIrisCenterX = abs(face_landmarks_with_iris.landmark(263).x() - face_landmarks_with_iris.landmark(264).x())/face_landmarks_with_iris.landmark(264).x();

        // if (leftIrisCenterX > 0.033 || rightIrisCenterX > 0.033) center = false;
        // if (leftIrisCenterX > 0.033) {
        //     LOG(INFO) << "Looking right";
        // }
        // if (rightIrisCenterX > 0.033)  {
        //     LOG(INFO) << "Looking left";
        // }

        // double leftIrisCenterY = abs(face_landmarks_with_iris.landmark(145).y() - face_landmarks_with_iris.landmark(34).y())/face_landmarks_with_iris.landmark(34).y();
        // double rightIrisCenterY = abs(face_landmarks_with_iris.landmark(374).y() - face_landmarks_with_iris.landmark(264).y())/face_landmarks_with_iris.landmark(264).y();

        // if (rightIrisCenterY < 0.015 || leftIrisCenterY < 0.015 || rightIrisCenterY > 0.030 || leftIrisCenterY > 0.030) center = false;
        // if (rightIrisCenterY < 0.015 || leftIrisCenterY < 0.015) {
      
        //   LOG(INFO) << "Looking up" << leftIrisCenterY;
        // }
        // if (rightIrisCenterY > 0.030 || leftIrisCenterY > 0.030){
          
        //   LOG(INFO) << "Looking down" << rightIrisCenterY;
          
        // }
        // // still center;
        // if (center) {

        //   LOG(INFO) << "facing center";

        // } 

        // LOG(INFO) << "End of iris analysis";


        //LOG(INFO) << "Start of Face gesture analysis";

      if (face_landmarks_with_iris.landmark_size() > 0) {
        //   const double eyeFacing = face_landmarks_with_iris.landmark(33).y() - face_landmarks_with_iris.landmark(263).y();
        // if (abs(eyeFacing) < 10){
        //     LOG(INFO) << "Facing center";
        // } 
        // else{
        //   if(eyeFacing < 0){
        //     LOG(INFO) << "Left";
        //   }else{
        //     LOG(INFO) << "Right";
        //   }
        // } 
        //   const double openLeft = abs(face_landmarks_with_iris.landmark(374).x() - face_landmarks_with_iris.landmark(386).x()) / abs(face_landmarks_with_iris.landmark(443).x() - face_landmarks_with_iris.landmark(450).x()); // center of eye inner lid y coord div center of wider eye border y coord
        // if (openLeft < 0.2){
        //   LOG(INFO) << "Blink left eye";
        // } 
        //    const double openRight = abs(face_landmarks_with_iris.landmark(145).x() - face_landmarks_with_iris.landmark(159).x()) / abs(face_landmarks_with_iris.landmark(223).x() - face_landmarks_with_iris.landmark(230).x()); // center of eye inner lid y coord div center of wider eye border y coord
        // if (openRight < 0.2){
        //   LOG(INFO) << "Blink right eye";
        // } 
        //   const double mouthOpen = fmin(100, 500 * abs(face_landmarks_with_iris.landmark(13).x() - face_landmarks_with_iris.landmark(14).x()) / abs(face_landmarks_with_iris.landmark(10).x() - face_landmarks_with_iris.landmark(152).x()));
        // if (mouthOpen > 10){
        //     LOG(INFO) << "Mouth open";
        // } 
          const double chinDepth = face_landmarks_with_iris.landmark(152).y();
          //LOG(INFO) << chinDepth;
        if (abs(chinDepth) > 10){
           if(chinDepth < 0){
            LOG(INFO) << "Head Up";
           }else{
            LOG(INFO) << "Head down";
           }
        } 
       }


    }
    
    
    


    // for (int i = 0; i < iris_landmarks.landmark_size(); ++i) { 
    //   const mediapipe::NormalizedLandmark& landmark = iris_landmarks.landmark(i); 
    //   LOG(INFO) << "x coordinate: " << landmark.x(); 
    //   LOG(INFO) << "y coordinate: " << landmark.y(); 
    //   LOG(INFO) << "z coordinate: " << landmark.z(); 
    // }
    
    //for (const ::mediapipe::NormalizedLandmark& landmark : iris_landmarks_packet.Get<::mediapipe::NormalizedLandmarkList>()) { std::cout << landmark.DebugString(); }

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
      LOG(INFO) << "frame added";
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
