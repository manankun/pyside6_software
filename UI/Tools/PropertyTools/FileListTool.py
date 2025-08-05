from PySide6 import QtCore
from PySide6.QtCore import Qt, Signal, QObject
from PySide6.QtWidgets import QWidget, QVBoxLayout

from UI.Core.ToolBase import DockTool


class Worker(QObject):
    # 图像处理完成信号
    show_signal = Signal(object, object, object, object)

    def __init__(self):
        super(Worker, self).__init__()


class FileListTool(DockTool):
    """docstring for PropertyTableTool tool."""

    def __init__(self, mainwindow=None):
        super(FileListTool, self).__init__()
        self.mainWindow = mainwindow
        self.setMinimumSize(QtCore.QSize(400, 50))
        self.FileListWidget = None
        self.verticalLayout.setObjectName("fileList_verticalLayout")
        self.setWidget(self.content)
        self.onShow()

    def onShow(self):
        super(FileListTool, self).onShow()
        self.FileListWidget = FileListWidget(self.mainWindow)
        self.verticalLayout.addWidget(self.FileListWidget)

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultDockArea():
        return Qt.BottomDockWidgetArea

    @staticmethod
    def toolTip():
        return "历史文件库"

    @staticmethod
    def name():
        return "文件列表"


class FileListWidget(QWidget):
    """docstring for DataTreeWidget"""

    def __init__(self, mainWindow, parent=None):
        super(FileListWidget, self).__init__(parent)
        self.mainWindow = mainWindow

        # self.gridLayout = QGridLayout(self)
        # self.gridLayout.setObjectName(u"gridLayout_2")
        # self.tableWidget = QTableWidget(self)
        # self.tableWidget.setObjectName(u"tableWidget")
        # self.gridLayout.addWidget(self.tableWidget, 0, 0, 1, 1)
        # self.setLayout(self.gridLayout)

        self.verticalLayout = QVBoxLayout(self)
        self.verticalLayout.setObjectName(u"fileVerticalLayout")
        self.fileListWidget = self.mainWindow.fileListWidget
        self.fileListWidget.setObjectName(u"fileListWidget")
        self.fileListWidget.setToolTip("历史文件")

        # items = ["File 1", "File 2", "File 3", "File 4"]
        # self.fileListWidget.addItems(items)

        self.fileListWidget.itemSelectionChanged.connect(
            self.fileSelectionChanged
        )

        self.verticalLayout.addWidget(self.fileListWidget)
        self.setLayout(self.verticalLayout)

    def fileSelectionChanged(self):
        items = self.fileListWidget.selectedItems()
        if not items:
            return
        item = items[0]

        if not self.mainWindow.mayContinue():
            return

        currIndex = self.mainWindow.imageList.index(str(item.text()))
        if currIndex < len(self.mainWindow.imageList):
            filename = self.mainWindow.imageList[currIndex]
            if filename:
                self.mainWindow.loadFile(filename)
