import numpy as np
import cv2 as cv
from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import Qt
from PySide6.QtGui import QPainter, QImage
from PySide6.QtWidgets import QWidget, QListWidget, QHBoxLayout, QVBoxLayout
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import ternary
from UI.Core.ToolBase import DockTool


class TricolorTool(DockTool):
    """docstring for ConsoleTool tool."""

    def __init__(self, mainwindow=None):
        super(TricolorTool, self).__init__()
        self.mainWindow = mainwindow
        self.setMinimumSize(QtCore.QSize(400, 200))
        self.setMaximumWidth(500)
        self.setMaximumHeight(400)
        self.TricolorWidget = None
        self.verticalLayout.setObjectName("tricolor_verticalLayout")
        self.setWidget(self.content)
        self.onShow()

    def onShow(self):
        super(TricolorTool, self).onShow()
        self.TricolorWidget = TricolorWidget(self.mainWindow)
        self.verticalLayout.addWidget(self.TricolorWidget)

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultDockArea():
        return Qt.RightDockWidgetArea

    @staticmethod
    def toolTip():
        return "三元相图"

    @staticmethod
    def name():
        return "三元相图"


class TricolorWidget(QWidget):
    """docstring for DataTreeWidget"""

    def __init__(self, mainWindow, parent=None):
        super(TricolorWidget, self).__init__(parent)
        self.mainWindow = mainWindow
        # self.tirColorWidget = self.mainWindow.tirColorWidget
        self.image = None

        self.verticalLayout = QVBoxLayout(self)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setSpacing(0)

        # 创建 TernaryPlotCanvas 并添加到布局中
        self.tirColorWidget = TernaryPlotCanvas(self)
        self.tirColorWidget.setObjectName(u"tricolorWidget")
        self.tirColorWidget.setToolTip("三元相图")

        self.verticalLayout.addWidget(self.tirColorWidget)

        self.setLayout(self.verticalLayout)


# 创建一个 Matplotlib Figure 的容器
class TernaryPlotCanvas(FigureCanvas):
    def __init__(self, parent=None):
        self.fig = Figure()
        super(TernaryPlotCanvas, self).__init__(self.fig)
        self.setParent(parent)
        self.scale = 100
        self.tax = None
        self.rgb = (193, 185, 131)
        self.rgb_source = (0.0, 0.0, 0.0)
        self.hex = None
        self.color = (37.92, 25.74, 36.34)   # 根据color百分比计算各点 --> R B G
        self.points = []    # R B G percent

        # 绘制 RGB 三元相图
        self.plot()

    def set_color(self, r_mean, g_mean, b_mean):
        self.rgb_source = (r_mean, g_mean, b_mean)
        self.color = self.normalize_rgb_to_percentage(r_mean, g_mean, b_mean)  # 返回RBG顺序
        # print(self.color)
        self.fig.clear()
        self.plot()

    @staticmethod
    def normalize_rgb_to_percentage(r_mean, g_mean, b_mean):
        total = r_mean + g_mean + b_mean
        if total == 0:
            return 0, 0, 0  # 如果总和为0，避免除零错误，返回0
        r_percentage = (r_mean / total) * 100
        g_percentage = (g_mean / total) * 100
        b_percentage = (b_mean / total) * 100

        # 确保总和为100，处理浮点数精度问题
        total_percentage = r_percentage + g_percentage + b_percentage
        if total_percentage != 100:
            diff = 100 - total_percentage
            if diff > 0:
                r_percentage += diff  # 将差值加到其中一个变量上以补齐到100
            else:
                r_percentage += diff  # 将差值加到其中一个变量上以减到100

        return round(r_percentage, 2), round(b_percentage, 2), round(g_percentage, 2)

    def plot(self):
        self.tax = ternary.TernaryAxesSubplot(scale=self.scale, ax=self.fig.add_subplot(111))

        # 绘制边界和网格线
        self.tax.boundary(linewidth=1.6, axes_colors={'b': 'red', 'l': 'green', 'r': 'blue'})
        self.tax.gridlines(color="gray", multiple=4)

        # 设置坐标轴标签和标题
        # tax.set_title("RGB Ternary Diagram\n", fontsize=fontsize)
        self.tax.right_corner_label("R", fontsize=14)
        self.tax.top_corner_label("B", fontsize=14, offset=0.18)
        self.tax.left_corner_label("G", fontsize=14)
        # self.tax.left_axis_label("Green", fontsize=10, offset=0.1, color='green')
        # self.tax.right_axis_label("Blue", fontsize=10, offset=0.1, color='blue')
        # self.tax.bottom_axis_label("Red", fontsize=10, offset=0.02, color='red')

        # 绘制点和线
        self.points = self.get_points(self.color)
        # p0 = (20, 30, 50)  # R B G
        # p1 = (70, 30, 0)
        # p11 = (0, 30, 70)
        # p2 = (0, 50, 50)
        # p22 = (50, 0, 50)
        # p3 = (20, 0, 80)
        # p33 = (20, 80, 0)

        self.rgb, self.hex = self.rgb_to_hex(self.rgb_source[0], self.rgb_source[1], self.rgb_source[2])
        self.tax.scatter([self.points[0]], marker='s', color=self.hex, s=40, label="Thres" + str(self.rgb), zorder=5)
        self.tax.legend()

        self.tax.scatter([self.points[1]], marker='o', color='blue', s=30, zorder=5)
        self.tax.scatter([self.points[3]], marker='o', color='green', s=30, zorder=5)
        self.tax.scatter([self.points[5]], marker='o', color='red', s=30, zorder=5)

        self.tax.line(self.points[0], self.points[1], linewidth=1.8, color='blue', linestyle="--")
        self.tax.line(self.points[0], self.points[2], linewidth=1.6, color='gray', linestyle=":")
        self.tax.line(self.points[0], self.points[3], linewidth=1.8, color='green', linestyle="--")
        self.tax.line(self.points[0], self.points[4], linewidth=1.6, color='gray', linestyle=":")
        self.tax.line(self.points[0], self.points[5], linewidth=1.8, color='red', linestyle="--")
        self.tax.line(self.points[0], self.points[6], linewidth=1.6, color='gray', linestyle=":")

        # 设置刻度线
        self.tax.ticks(axis='lbr', multiple=10, linewidth=1, offset=0.015,
                       axes_colors={'b': 'red', 'l': 'green', 'r': 'blue'})
        self.tax.get_axes().axis('off')
        self.tax.clear_matplotlib_ticks()

        # 调整布局和渲染图像
        self.fig.subplots_adjust(left=0.05, right=0.95, top=0.90, bottom=0.05)
        # 设置背景颜色为淡蓝色
        # self.tax.set_background_color(color=self.hex)
        self.draw()

    def rgb_to_hex(self, r, g, b):
        # 将浮点数四舍五入并转换为整数
        r = round(r)
        g = round(g)
        b = round(b)

        # 确保值在 [0, 255] 范围内
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))

        rgb_int = (r, g, b)
        hex = '#{:02x}{:02x}{:02x}'.format(r, g, b).upper()

        return rgb_int, hex

    def get_points(self, point):
        if len(point) != 3:
            raise ValueError("Input must be a tuple with three elements.")

        pr, pb, pg = point  # percent R B G
        p1 = (pr+pg, pb, 0)
        p11 = (0, pb, pr+pg)
        p2 = (0, pb+pr, pg)
        p22 = (pb+pr, 0, pg)
        p3 = (pr, 0, pb+pg)
        p33 = (pr, pb+pg, 0)
        return [point, p1, p11, p2, p22, p3, p33]

