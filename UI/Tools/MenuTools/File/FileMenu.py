import os

from UI.Core.MenuBase import MenuBase


class FileMenu(MenuBase):
    """docstring for FileMenu tool."""

    def __init__(self, mainwindow=None):
        super(FileMenu, self).__init__()
        self.mainWindow = mainwindow
        self.onShow()
        self.create_action()

    def onShow(self):
        super(FileMenu, self).onShow()

    @staticmethod
    def isSingleton():
        return False

    @staticmethod
    def toolTip():
        return "文件菜单栏的创建和显示"

    @staticmethod
    def name():
        return "文件操作菜单栏"

    @staticmethod
    def sortOrder():
        return 1

    def create_action(self):
        self.current_path = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(self.current_path, 'config.json')
        self.action_path = os.path.join(self.current_path, 'Action')
        super(FileMenu, self).create_action()
