import numpy as np
import cv2 as cv
from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QImage
from PySide6.QtWidgets import QWidget, QListWidget, QHBoxLayout, QVBoxLayout

from UI.Core.ToolBase import DockTool


class HistogramTool(DockTool):
    """docstring for ConsoleTool tool."""

    def __init__(self, mainwindow=None):
        super(HistogramTool, self).__init__()
        self.mainWindow = mainwindow
        self.setMinimumHeight(100)
        self.HistogramToolWidget = None
        self.verticalLayout.setObjectName("histogram_verticalLayout")
        self.setWidget(self.content)
        self.onShow()

    def onShow(self):
        super(HistogramTool, self).onShow()
        self.HistogramToolWidget = HistogramToolWidget(self.mainWindow)
        self.verticalLayout.addWidget(self.HistogramToolWidget)

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultDockArea():
        return Qt.RightDockWidgetArea

    @staticmethod
    def toolTip():
        return "RGB三色直方图"

    @staticmethod
    def name():
        return "RGB直方图"


class HistogramToolWidget(QWidget):
    """docstring for DataTreeWidget"""

    def __init__(self, mainWindow, parent=None):
        super(HistogramToolWidget, self).__init__(parent)
        self.mainWindow = mainWindow
        self.image = None

        self.verticalLayout = QVBoxLayout(self)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setSpacing(0)

        self.histogramWidget = HistogramWidget(self)
        self.histogramWidget.setObjectName(u"histogramWidget")
        self.histogramWidget.setToolTip("RGB直方图")

        # # 加载图像
        # src = cv.imread(r"C:\Users\29954\Desktop\wf\微信图片_20240806002401.jpg")
        # # 设置直方图图像
        # self.histogramWidget.setImage(src)

        # widget_layout = QVBoxLayout(self.histogramWidget)
        # widget_layout.addWidget(self.histogramWidget)
        #
        # self.verticalLayout.addWidget(self.histogramToolWidget)

        self.verticalLayout.addWidget(self.histogramWidget)

        self.setLayout(self.verticalLayout)


class HistogramWidget(QWidget):
    def __init__(self, parent=None):
        super(HistogramWidget, self).__init__(parent)
        self.image = None

    def setImage(self, image):
        self.image = image
        self.update()

    def paintEvent(self, event):
        if self.image is not None:
            painter = QPainter(self)
            qImage = self.getHistogramImage(self.image)
            painter.drawImage(self.rect(), qImage)

    def getHistogramImage(self, src):
        # 初始化直方图矩阵
        histogram = np.zeros((256, 3))

        # 分离 R、G、B 三个通道
        B, G, R = cv.split(src)

        # 计算直方图
        for j in range(src.shape[0]):
            for i in range(src.shape[1]):
                histogram[B[j, i], 0] += 1
                histogram[G[j, i], 1] += 1
                histogram[R[j, i], 2] += 1

        # 归一化处理
        histogram /= src.shape[0] * src.shape[1]

        # 找到每个通道的最大值，用于将直方图放大至画布高度
        BMax = histogram[:, 0].max()
        GMax = histogram[:, 1].max()
        RMax = histogram[:, 2].max()

        hist_rgb_height, hist_rgb_width = 400, 800
        dispMat = np.zeros((hist_rgb_height, hist_rgb_width, 3), dtype=np.uint8)

        # 绘制 R 通道直方图
        coef = int(hist_rgb_height / RMax)
        for i in range(256):
            cv.line(dispMat, (i, hist_rgb_height),
                    (i, hist_rgb_height - int(histogram[i, 2] * coef)), (0, 0, 255), 1)

        # 绘制 G 通道直方图
        coef = int(hist_rgb_height / GMax)
        for i in range(256):
            cv.line(dispMat, (i + 256, hist_rgb_height),
                    (i + 256, hist_rgb_height - int(histogram[i, 1] * coef)), (0, 255, 0), 1)

        # 绘制 B 通道直方图
        coef = int(hist_rgb_height / BMax)
        for i in range(256):
            cv.line(dispMat, (i + 512, hist_rgb_height),
                    (i + 512, hist_rgb_height - int(histogram[i, 0] * coef)), (255, 0, 0), 1)

        # 将OpenCV图像转换为QImage
        height, width, channel = dispMat.shape
        bytesPerLine = 3 * width
        qImage = QImage(dispMat.data, width, height, bytesPerLine, QImage.Format_RGB888)
        return qImage
