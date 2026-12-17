import av                                    # handles video frames (installed with streamlit-webrtc)
import cv2                                   # OpenCV: image tools (flip, draw, etc.)
from streamlit_webrtc import VideoProcessorBase


# This class receives every camera frame, changes it, and sends it back.
class VideoProcessorClass(VideoProcessorBase):

    # recv() is called automatically for EACH frame, about 30 times per second.
    # "frame" comes in, and we must return a frame.
    def recv(self, frame):
        # Turn the frame into an image (a grid of pixels) we can edit.
        # "bgr24" is just the colour order OpenCV expects.
        image = frame.to_ndarray(format="bgr24")

        # Flip left-right so it behaves like a mirror (raise your right hand,
        # the right side of the screen moves).
        image = cv2.flip(image, 1)

        # Turn the image back into a video frame and send it to the screen
        return av.VideoFrame.from_ndarray(image, format="bgr24")
    