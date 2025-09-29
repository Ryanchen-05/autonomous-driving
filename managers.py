import cv2
import numpy as np  # 推荐使用 np 作为 numpy 的别名
import time


class CaptureManager(object):
    # 1. 修正：构造函数应为双下划线 __init__（原注释：初始化CaptureManager实例，准备视频捕获相关配置）
    def __init__(self, capture, previewWindowManager=None, shouldMirrorPreview=False):
        # 原注释：保存窗口管理器，后续用于显示帧到窗口
        self.previewWindowManager = previewWindowManager
        # 原注释：保存镜像预览的设置，后续处理帧时决定是否镜像（比如摄像头自拍更符合习惯）
        self.shouldMirrorPreview = shouldMirrorPreview

        # 原注释：保存VideoCapture对象，内部用于从摄像头/视频文件获取原始帧
        self._capture = capture
        # 原注释：初始化为0，指定VideoCapture的通道，多摄像头的时候可以切换通道
        self._channel = 0
        # 原注释：初始值为None，用于标记是否已经进入当前帧的处理周期（配合enterFrame/exitFrame）
        self._enteredFrame = None
        # 2. 修正：拼写错误 imgae -> image（原注释：初始为None，若需要保存静态图像，会设置该文件名）
        self._imageFilename = None
        # 原注释：初始为None，若需要录制视频，会设置该视频文件名
        self._videoFilename = None
        # 原注释：初始为None，指定视频的编码格式（如MJPG），用于创建VideoWriter
        self._videoEncoding = None
        # 原注释：初始为None，VideoWriter实例，负责将连续帧写入视频文件
        self._videoWriter = None

        # 原注释：初始为None，用于记录开始计时的时刻，结合帧数量估计帧率
        self._startTime = None
        # 3. 修正：统一变量名（原用_frameElapsed，现统一为_framesElapsed，复数更合理）
        # 原注释：初始为0，记录已处理的帧数，用于计算帧率
        self._framesElapsed = 0
        # 原注释：初始为None，存储估计的帧率值（解决OpenCV难直接获取摄像头准确帧率的问题）
        self._fpsEstimate = None

        # 新增：用于存储当前解码后的帧（原代码未显式初始化，补充后避免空指针）
        self._frame = None

    # 原注释：对外提供获取channel属性的接口，实际返回类的内部变量self._channel
    @property
    def channel(self):
        return self._channel

    # 原注释：对外提供设置channel属性的接口，当外部执行capture_manager.channel=新值时触发
    @channel.setter
    def channel(self, value):
        if self._channel != value:
            self._channel = value
            self._frame = None  # 原注释：切换通道后，旧通道的帧无效，清空旧帧

    # 原注释：获取当前帧，按需延迟加载（避免提前解码浪费资源）
    @property
    def frame(self):
        # 原注释：如果已进入帧处理周期，且当前帧还未获取，则从捕获源解码帧
        if self._enteredFrame and self._frame is None:
            # 原注释：调用retrieve解码帧，_忽略“是否成功”的布尔值，只取帧图像
            _, self._frame = self._capture.retrieve()
        return self._frame

    # 4. 修正：属性名和内部变量名保持一致（均带下划线，原isWritingImage错用self.imageFilename）
    # 原注释：检查是否正在写图像（通过“图像文件名是否非空”判断）
    @property
    def isWritingImage(self):
        return self._imageFilename is not None

    # 原注释：检查是否正在写视频（通过“视频文件名是否非空”判断）
    @property
    def isWritingVideo(self):
        return self._videoFilename is not None

    # 原注释：开始处理一帧的生命周期，先“抓取”帧到缓冲区（还未解码）
    def enterFrame(self):
        """开始处理一帧的生命周期"""
        # 首先检查捕获源是否有效（避免未初始化就调用）
        assert self._capture is not None, "Capture source is not initialized."

        # 原注释：self._capture代表捕获源（摄像头/视频文件），grab()一帧一帧抓取原始数据
        self._enteredFrame = self._capture.grab()

    # 原注释：结束一帧的生命周期，把帧显示到窗口、写入文件，释放资源
    def exitFrame(self):
        """结束一帧的生命周期，执行显示、保存等操作"""
        # 如果没有成功抓取到帧，则什么都不做（避免处理无效帧）
        if not self._enteredFrame:
            return

        # 原注释：更新帧率估计和相关变量（通过时间差和帧数计算）
        if self._framesElapsed == 0:
            self._startTime = time.time()  # 第一帧时记录开始时间
        else:
            time_elapsed = time.time() - self._startTime
            self._fpsEstimate = self._framesElapsed / time_elapsed  # 计算帧率
        self._framesElapsed += 1  # 累计已处理帧数

        # 原注释：绘制帧到预览窗口（如果有窗口管理器）
        if self.previewWindowManager is not None:
            if self.shouldMirrorPreview:
                # 原注释：需要镜像时，水平翻转帧（np.fliplr是numpy的水平翻转函数）
                mirrored_frame = np.fliplr(self.frame)
                self.previewWindowManager.show(mirrored_frame)
            else:
                # 不需要镜像时，直接显示原帧
                self.previewWindowManager.show(self.frame)

        # 原注释：写图像文件（如果正在写图像）
        if self.isWritingImage:
            cv2.imwrite(self._imageFilename, self.frame)  # 调用OpenCV保存图像
            self._imageFilename = None  # 重置文件名，确保只保存当前帧一次

        # 原注释：写视频文件（调用内部方法处理）
        self._writeVideoFrame()

        # 原注释：释放当前帧，为下一帧做准备（避免残留旧帧）
        self._frame = None
        self._enteredFrame = False

    # 原注释：将下一帧的图像，写入到指定的图像文件中（只是设置文件名，实际在exitFrame执行）
    def writeImage(self, filename):
        """请求在下一次 exitFrame() 时保存当前帧"""
        self._imageFilename = filename

    # 原注释：开始将当前及后续的帧，写成一个视频文件（设置文件名和编码）
    def startWritingVideo(self, filename, encoding=cv2.VideoWriter_fourcc(*'MJPG')):
        """开始录制视频"""
        self._videoFilename = filename
        self._videoEncoding = encoding

    # 原注释：停止利用当前及后续的帧写入视频文件（重置配置并释放资源）
    def stopWritingVideo(self):
        """停止录制视频"""
        self._videoFilename = None
        self._videoEncoding = None
        # 5. 修正：停止时应释放VideoWriter（原代码未释放，可能导致文件损坏）
        if self._videoWriter:
            self._videoWriter.release()  # 释放视频写入器
            self._videoWriter = None

    # 原注释：内部方法，处理视频帧的写入细节（对外不直接调用）
    def _writeVideoFrame(self):
        # 如果没有在写视频，直接返回
        if not self.isWritingVideo:
            return

        # 如果还没创建VideoWriter，先初始化
        if self._videoWriter is None:
            # 原注释：获取帧的尺寸（frame.shape是(height, width, 通道数)，VideoWriter需要(width, height)）
            frame_shape = self.frame.shape
            size = (frame_shape[1], frame_shape[0])

            # 原注释：获取或估计帧率（优先从捕获源拿，拿不到就用自己估计的）
            fps = self._capture.get(cv2.CAP_PROP_FPS)
            if fps <= 0.0:
                # 原注释：如果没有给定帧率（比如摄像头帧率不固定），等待20帧再估计（更稳定）
                if self._framesElapsed < 20:
                    return
                else:
                    fps = self._fpsEstimate  # 使用自己估计的帧率

            # 6. 修正：创建VideoWriter实例的参数（原代码多写self、文件名加引号）
            # 原注释：传入文件名、编码、帧率、尺寸，创建视频写入器
            self._videoWriter = cv2.VideoWriter(self._videoFilename, self._videoEncoding, fps, size)

        # 原注释：调用VideoWriter的write函数，将当前帧写入视频文件
        self._videoWriter.write(self.frame)


# ==============================================================================

class WindowManager(object):
    # 7. 修正：构造函数应为双下划线 __init__（原注释：初始化窗口管理器，关联窗口名和按键回调）
    def __init__(self, windowName, keypressCallback=None):
        # 原注释：保存按键回调函数（按下按键时，会调用这个函数处理）
        self.keypressCallback = keypressCallback
        # 原注释：保存窗口的名字（后续创建、销毁窗口要用）
        self._windowName = windowName
        # 原注释：初始为False，标记窗口是否已创建
        self._isWindowCreated = False

    # 原注释：对外提供“窗口是否已创建”的状态查询
    @property
    def isWindowCreated(self):
        return self._isWindowCreated

    # 原注释：创建窗口（调用OpenCV的namedWindow）
    def createWindow(self):
        cv2.namedWindow(self._windowName)
        self._isWindowCreated = True  # 标记窗口已创建

    # 原注释：将帧显示到窗口（调用OpenCV的imshow）
    def show(self, frame):
        cv2.imshow(self._windowName, frame)

    def destroyWindow(self):
        cv2.destroyWindow(self._windowName)
        self._isWindowCreated = False  # 标记窗口已销毁

    # 原注释：处理窗口事件（主要是键盘按键）
    def processEvents(self):
        # 原注释：waitKey(1)等待1毫秒，返回按键的ASCII码，没按键返回-1
        keycode = cv2.waitKey(1)
        # 原注释：如果有按键回调函数，且有按键按下，就调用回调函数处理
        if self.keypressCallback is not None and keycode != -1:
            self.keypressCallback(keycode)