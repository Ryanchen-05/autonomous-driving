import cv2
from managers import WindowManager, CaptureManager


class Cameo(object):
    def __init__(self):
        """初始化 Cameo 应用：创建窗口管理器和捕获管理器"""
        # 1. 创建窗口管理器：窗口名设为 'cameo'，按键回调绑定到 self.onKeypress
        self.windowManager = WindowManager('cameo', self.onKeypress)
        # 2. 创建捕获管理器：使用摄像头 0（默认摄像头），关联窗口管理器，开启“镜像预览”
        self.captureManager = CaptureManager(cv2.VideoCapture(0), self.windowManager, True)

    def run(self):
        """运行 Cameo 应用的主循环：显示画面、处理按键、管理帧生命周期"""
        # 第一步：创建显示窗口
        self.windowManager.createWindow()
        # 只要窗口还存在（未被关闭），就持续循环
        while self.windowManager.isWindowCreated:
            # 进入“帧捕获周期”：从摄像头/视频源抓取一帧（存入缓冲区，尚未解码）
            self.captureManager.enterFrame()
            # 获取“解码后的当前帧”（frame 是属性，不是方法，所以不带括号）
            frame = self.captureManager.frame
            # 如果帧有效，可在此处添加“自定义图像处理”（比如滤镜、标注等）
            if frame is not None:
                # 示例：可添加 cv2.putText、cv2.resize 等操作
                pass
            # 结束“帧捕获周期”：执行显示、保存（图像/视频）等收尾操作
            self.captureManager.exitFrame()
            # 处理窗口事件（比如按键、鼠标），触发 self.onKeypress
            self.windowManager.processEvents()

    def onKeypress(self, keycode):
        """处理按键事件的回调函数：
        - 空格（keycode=32）：保存当前帧为截图（screenshot.png）
        - Tab（keycode=9）：切换“视频录制”状态（开始/停止）
        - ESC（keycode=27）：关闭窗口，退出应用
        """
        if keycode == 32:  # 空格键
            self.captureManager.writeImage('screenshot.png')
        elif keycode == 9:  # Tab 键
            if not self.captureManager.isWritingVideo:  # 检查是否“正在录制视频”
                # 若未录制，开始录制（视频保存为 screencast.avi）
                self.captureManager.startWritingVideo('screencast.avi')
            else:
                # 若正在录制，停止录制
                self.captureManager.stopWritingVideo()
        elif keycode == 27:  # ESC 键
            self.windowManager.destroyWindow()  # 销毁窗口，退出循环


# 当直接运行 cameo.py 时，执行以下逻辑
if __name__ == '__main__':
    app = Cameo()  # 实例化 Cameo 应用
    app.run()  # 启动应用主循环