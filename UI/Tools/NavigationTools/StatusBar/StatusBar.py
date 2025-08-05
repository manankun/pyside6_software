import os

from PySide6.QtCore import Qt

from UI.Core.ToolBase import BarTool


class StatusBar(BarTool):
    """docstring for ViewBar tool."""

    def __init__(self, mainwindow=None, text=True):
        self.mainWindow = mainwindow
        super(StatusBar, self).__init__(text)
        self.setMinimumWidth(45)
        self.onShow()

    def onShow(self):
        super(StatusBar, self).onShow()

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultToolBarArea():
        return Qt.TopToolBarArea

    @staticmethod
    def textShow():
        return True

    @staticmethod
    def toolTip():
        return "视图查看工具栏的创建和显示"

    @staticmethod
    def name():
        return "视图查看工具栏"

    def create_action(self):
        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(self.current_path, 'config.json')
        self.action_path = os.path.join(self.current_path, 'Action')
        super(StatusBar, self).create_action()
