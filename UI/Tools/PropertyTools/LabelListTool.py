from PySide6 import QtCore
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from UI.Core.ToolBase import DockTool


class Worker(QObject):
    # 图像处理完成信号
    show_signal = Signal(object, object, object, object)

    def __init__(self):
        super(Worker, self).__init__()


class LabelListTool(DockTool):
    """docstring for PropertyTableTool tool."""

    def __init__(self, mainwindow=None):
        super(LabelListTool, self).__init__()
        self.mainWindow = mainwindow
        self.setMinimumSize(QtCore.QSize(400, 50))
        self.LabelListWidget = None
        self.verticalLayout.setObjectName("fileList_verticalLayout")
        self.setWidget(self.content)
        self.onShow()

    def onShow(self):
        super(LabelListTool, self).onShow()
        self.LabelListWidget = LabelListWidget(self.mainWindow)
        self.verticalLayout.addWidget(self.LabelListWidget)

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultDockArea():
        return Qt.BottomDockWidgetArea

    @staticmethod
    def toolTip():
        return "标签分类与标签列表"

    @staticmethod
    def name():
        return "标签列表"


class LabelListWidget(QWidget):
    """docstring for DataTreeWidget"""

    def __init__(self, mainWindow, parent=None):
        super(LabelListWidget, self).__init__(parent)
        self.mainWindow = mainWindow

        self.horizontalLayout = QHBoxLayout(self)
        self.horizontalLayout.setObjectName(u"labelVerticalLayout")
        self.labelList = self.mainWindow.labelList
        self.labelList.setObjectName(u"labelListWidget")
        self.labelList.setToolTip("标签列表")

        self.uniqLabelList = self.mainWindow.uniqLabelList
        self.uniqLabelList.setObjectName(u"uniqLabelListListWidget")
        self.uniqLabelList.setToolTip("标签分类")

        self.horizontalLayout.addWidget(self.labelList)
        self.horizontalLayout.addWidget(self.uniqLabelList)
        self.setLayout(self.horizontalLayout)

