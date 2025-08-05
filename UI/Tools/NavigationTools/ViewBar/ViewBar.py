import os

from PySide6.QtCore import Qt

from UI.Core.ToolBase import BarTool


class ViewBar(BarTool):
    """docstring for ViewBar tool."""

    def __init__(self, mainwindow=None, text=True):
        self.mainWindow = mainwindow
        super(ViewBar, self).__init__(text)
        self.setMinimumWidth(80)
        self.onShow()

    def onShow(self):
        super(ViewBar, self).onShow()

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def defaultToolBarArea():
        return Qt.LeftToolBarArea

    @staticmethod
    def textShow():
        return True

    @staticmethod
    def toolTip():
        return "菜单栏的创建和显示"

    @staticmethod
    def name():
        return "菜单栏"

    def create_action(self):
        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(self.current_path, 'config.json')
        self.action_path = os.path.join(self.current_path, 'Action')
        super(ViewBar, self).create_action()
