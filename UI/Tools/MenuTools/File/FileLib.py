from UI.Core.ActionBase import LibBase


class FileLib(LibBase):
    """docstring for ActionLib ."""

    def __init__(self, mainwindow=None):
        super(FileLib, self).__init__()
        self.mainWindow = mainwindow

    def openFile(self):
        self.mainWindow.navigation_tool_dict['ViewBar'].actionLib.open_file()

    def openRecentFile(self):
        print("打开最近文件")

    # def controlBarVisible(self, checked):
    #     if checked:
    #         self.mainWindow.navigation_tool_dict['ActionBar'].show()
    #     else:
    #         self.mainWindow.navigation_tool_dict['ActionBar'].hide()

    def statusBarVisible(self, checked):
        if checked:
            self.mainWindow.navigation_tool_dict['StatusBar'].show()
        else:
            self.mainWindow.navigation_tool_dict['StatusBar'].hide()

    def viewBarVisible(self, checked):
        if checked:
            self.mainWindow.navigation_tool_dict['ViewBar'].show()
        else:
            self.mainWindow.navigation_tool_dict['ViewBar'].hide()

    def tricolorManagementVisible(self, checked):
        if checked:
            self.mainWindow.property_tool_dict['TricolorTool'].show()
        else:
            self.mainWindow.property_tool_dict['TricolorTool'].hide()

    def histogramManagementVisible(self, checked):
        if checked:
            self.mainWindow.property_tool_dict['HistogramTool'].show()
        else:
            self.mainWindow.property_tool_dict['HistogramTool'].hide()

    def brushManagementVisible(self, checked):
        if checked:
            self.mainWindow.property_tool_dict['BrushListTool'].show()
        else:
            self.mainWindow.property_tool_dict['BrushListTool'].hide()

    def fileManagementVisible(self, checked):
        if checked:
            self.mainWindow.property_tool_dict['FileListTool'].show()
        else:
            self.mainWindow.property_tool_dict['FileListTool'].hide()

    def labelManagementVisible(self, checked):
        if checked:
            self.mainWindow.property_tool_dict['LabelListTool'].show()
        else:
            self.mainWindow.property_tool_dict['LabelListTool'].hide()

    # def restoreDefaultBackground(self):
    #     self.mainWindow.vtkCanvas.ren.SetBackground(0, 0, 0)  # 页面底部颜色
    #     self.mainWindow.vtkCanvas.ren.SetBackground2(255, 149, 105)  # 页面顶部颜色
    #     self.mainWindow.vtkCanvas.ren.GradientBackgroundOn()  # 开启渐变背景
    #     self.mainWindow.vtkCanvas.renWin.Render()

    def ExitApp(self):
        print("退出系统")
