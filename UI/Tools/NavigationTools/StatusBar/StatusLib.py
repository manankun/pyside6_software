from UI.Core.ActionBase import LibBase


class ViewLib(LibBase):
    """docstring for ViewLib """

    def __init__(self, mainwindow=None):
        super(ViewLib, self).__init__()
        self.mainWindow = mainwindow

    def brush_type_rectangle(self):
        # 矩形画笔
        self.mainWindow.toggleDrawMode(False, createMode="rectangle")

    def brush_type(self):
        # TODO 切换画笔
        print("choose brush type.")

    def array_operation(self):
        # TODO 阵列操作
        print("array operation.")
