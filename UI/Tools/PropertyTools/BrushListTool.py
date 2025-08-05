from PySide6 import QtCore
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QListWidget, QPushButton, \
    QHBoxLayout

from UI.Core.ToolBase import DockTool


class BrushListTool(DockTool):
    """docstring for DataTreeTool tool."""

    def __init__(self, mainwindow=None):
        super(BrushListTool, self).__init__()
        self.mainWindow = mainwindow
        self.setMinimumSize(QtCore.QSize(400, 50))
        self.BrushListWidget = None
        self.verticalLayout.setObjectName("datatree_verticalLayout")
        self.setWidget(self.content)
        self.onShow()

    def onShow(self):
        super(BrushListTool, self).onShow()
        self.BrushListWidget = BrushListWidget(self.mainWindow)
        self.verticalLayout.addWidget(self.BrushListWidget)

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultDockArea():
        return Qt.RightDockWidgetArea

    @staticmethod
    def toolTip():
        return "自定义画笔列表"

    @staticmethod
    def name():
        return "画笔列表"


class BrushListWidget(QWidget):
    """docstring for DataTreeWidget"""

    def __init__(self, mainWindow, parent=None):
        super(BrushListWidget, self).__init__(parent)
        self.mainWindow = mainWindow

        # self.gridLayout = QGridLayout(self)
        # self.gridLayout.setObjectName(u"gridLayout")
        # self.treeWidget = QTreeWidget(self)
        # __qtreewidgetitem = QTreeWidgetItem()
        # __qtreewidgetitem.setText(0, u"1")
        # self.treeWidget.setHeaderItem(__qtreewidgetitem)
        # self.treeWidget.setObjectName(u"treeWidget")
        # self.treeWidget.setHeaderHidden(True)
        # # 数据栏属性设置
        # self.treeWidget.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        #
        # self.gridLayout.addWidget(self.treeWidget, 0, 0, 1, 1)
        # self.setLayout(self.gridLayout)

        self.verticalLayout = QVBoxLayout(self)
        self.verticalLayout.setObjectName(u"brushVerticalLayout")
        self.listWidget = self.mainWindow.brushListWidget
        self.listWidget.setObjectName(u"brushListWidget")
        self.listWidget.setToolTip("画笔")

        items = ["Brush 1", "Brush 2", "Brush 3", "Brush 4"]
        self.listWidget.addItems(items)

        # 创建按钮
        self.button1 = QPushButton("导入画笔")
        self.button2 = QPushButton("保存画笔")

        # 创建按钮的横向布局
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.button1)
        button_layout.addWidget(self.button2)

        self.verticalLayout.addWidget(self.listWidget)
        self.verticalLayout.addLayout(button_layout)

        # 将主布局设置为中央部件
        self.setLayout(self.verticalLayout)

        # 连接按钮的点击信号到槽函数
        self.button1.clicked.connect(self.on_button1_clicked)
        self.button2.clicked.connect(self.on_button2_clicked)

    def on_button1_clicked(self):
        print("导入画笔 clicked")

    def on_button2_clicked(self):
        print("保存画笔 clicked")
