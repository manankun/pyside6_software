from UI.Core.ActionBase import ActionBase


class ExitApp(ActionBase):
    """docstring for ExitApp action."""

    def __init__(self, mainwindow=None, text="", container=None):
        super(ExitApp, self).__init__()
        self.mainWindow = mainwindow
        self.setText(text)
        self.setParent(container)

    def onShow(self):
        super(ExitApp, self).onShow()

    @staticmethod
    def name():
        return "exit"

    @staticmethod
    def toolTip():
        return "退出系统"

    @staticmethod
    def icon():
        return "resource/icons/icons/Folder_black.svg"

    @staticmethod
    def sortOrder():
        return 4

    @staticmethod
    def type():
        return "class"

    def onTrigger(self):
        self.mainWindow.navigation_tool_dict["ViewBar"].actionLib.quit()
