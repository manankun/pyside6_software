from UI.Core.ActionBase import ActionBase


class QuitAction(ActionBase):
    """docstring for OpenFileAction action."""

    def __init__(self, mainwindow=None):
        super(QuitAction, self).__init__()
        self.mainWindow = mainwindow

    def onShow(self):
        super(QuitAction, self).onShow()

    @staticmethod
    def name():
        return "quit"

    @staticmethod
    def toolTip():
        return "退出程序"

    @staticmethod
    def icon():
        return "resource/labelme/quit.png"

    @staticmethod
    def sortOrder():
        return 5

    @staticmethod
    def type():
        return "class"

    def onTrigger(self):

        # 退出程序
        self.mainWindow.close()
