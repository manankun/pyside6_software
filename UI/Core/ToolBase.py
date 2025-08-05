import json
import uuid

from PySide6 import QtWidgets, QtGui, QtCore
from PySide6.QtGui import QIcon, QAction, Qt, QActionGroup
from PySide6.QtWidgets import QWidget, QVBoxLayout

from UI.Core.ActionBase import ActionBase, LibBase
from UI.Utils.dynamic_import import *


class ToolBase(object):
    """Base class for all editor tools

    .. py:method:: name()
        :staticmethod:

        Returns name of this tool
    """

    def __init__(self):
        super(ToolBase, self).__init__()
        self.uid = uuid.uuid4()

    def onShow(self):
        """Called when tool pops up
        """
        pass

    def onDestroy(self):
        """Called when tool destroyed
        """
        pass

    def saveState(self, settings):
        """Called on tool save

        When this method is called, correct group is already selected.
        So you just need to call **setValue** here

        .. code-block:: python
            :linenos:

            def saveState(self, settings):
                super(ScreenshotTool, self).saveState(settings)
                settings.setValue("format", self.format)

        :param settings: Settings class instance
        :type settings: :class:`QSettings`
        """
        settings.setValue("uid", str(self.uid))

    def restoreState(self, settings):
        """Called when application loaded

        Restore any saved state here.
        Same as **saveState**, settings group already selected, so just call **value** method
        to access data

        .. code-block::
            :linenos:

            def restoreState(self, settings):
                super(ScreenshotTool, self).restoreState(settings)
                formatValue = settings.value("format")
                if formatValue is not None:
                    self.format = formatValue
                else:
                    self.format = "PNG"

        :param settings: Settings class instance
        :type settings: :class:`QSettings`
        """
        uidStr = settings.value("uid")
        if uidStr is not None:
            self.uid = uuid.UUID(uidStr)
        else:
            self.uid = uuid.uuid4()

    def setAppInstance(self, mainWindow):
        if self.mainWindow is None:
            self.mainWindow = mainWindow

    @staticmethod
    def toolTip():
        """Tool tip message

        :rtype: str
        """
        return "默认工具提示"

    def uniqueName(self):
        """Tool unique name

        In case if tool is not a singleton like PropertiesTool, wee need to
        store separate data for each instance. We use unique identifiers (:class:`~uuid.UUID`)
        postfixes for this

        :rtype: str
        """
        return "{0}::{1}".format(self.name(), str(self.uid))

    @staticmethod
    def name():
        return "ToolBase"


class BarTool(QtWidgets.QToolBar, ToolBase):
    """Base class for shelf tools
    """

    def __init__(self, text=True):
        self.text = text
        super(BarTool, self).__init__()
        ToolBase.__init__(self)
        self.setToolTip(self.toolTip())
        self.action_dict = {}
        self.create_action()
        self.setWindowTitle(self.name())
        if self.text:
            self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)

    @staticmethod
    def getIcon():
        return QtGui.QIcon.fromTheme("go-home")

    def create_action(self):
        # 库函数触发型动作
        self.lib_subclasses = get_all_subclasses(self.current_path, LibBase)
        self.actionLib = self.lib_subclasses[0](self.mainWindow)

        # 读取 JSON 配置文件
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        # 使用 sorted() 函数根据 sortOrder 排序，并指定一个自定义排序键
        config = sorted(config, key=lambda x: x['sortOrder'])

        all_subclasses = get_all_subclasses(self.action_path, ActionBase)

        # 创建一个QActionGroup
        action_group = QActionGroup(self)
        action_group.setExclusive(True)  # 设置为独占模式

        # 创建 QAction 和 QIcon
        for item in config:
            if item['type'] == 'function':
                # 创建一个 QAction 对象
                action = QAction(self)
                # 动态创建槽函数并连接到 QAction 的 triggered 信号
                callback = eval('self.actionLib.' + item['callback'])
                action.triggered.connect(callback)
            elif item['type'] == 'class':
                for act in all_subclasses:
                    if act.name() == item['name']:
                        action = act(self.mainWindow)

            if item['name'][-5:] == 'brush':
                # 设置action为可选中状态
                action.setCheckable(True)

            # 设置actions是否可用
            if item['enabled']:
                action.setEnabled(True)
            else:
                action.setEnabled(False)

            # 设置 QAction 的图标
            action.setIcon(QIcon(item['icon']))
            # 设置 QAction 的提示信息
            action.setToolTip(item['tooltip'])

            # 创建QAction对象，并将它们添加到QActionGroup中
            action_group.addAction(action)

            self.action_dict[item['name']] = action
            # 将 QAction 添加到 QToolBar 中
            if self.text:
                action.setText(item['tooltip'])
            if item['separator']:
                self.addSeparator()
            if item['show']:
                self.addAction(self.action_dict[item['name']])


class DockTool(QtWidgets.QDockWidget, ToolBase):
    """Base class for dock tools
    """

    def __init__(self):
        ToolBase.__init__(self)
        QtWidgets.QDockWidget.__init__(self)
        self.setToolTip(self.toolTip())
        self.setAllowedAreas(
            QtCore.Qt.BottomDockWidgetArea | QtCore.Qt.LeftDockWidgetArea | QtCore.Qt.RightDockWidgetArea | QtCore.Qt.TopDockWidgetArea)
        self.setObjectName(self.uniqueName())
        self.setWindowTitle(self.name())

        self.content = QWidget()
        self.verticalLayout = QVBoxLayout(self.content)
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)

    @staticmethod
    def defaultDockArea():
        return QtCore.Qt.LeftDockWidgetArea

    def onShow(self):
        super(DockTool, self).onShow()
        self.setWindowTitle(self.name())

    @staticmethod
    def getIcon():
        return None

    def restoreState(self, settings):
        super(DockTool, self).restoreState(settings)
        self.setObjectName(self.uniqueName())

    def closeEvent(self, event):
        self.onDestroy()
        self.mainWindow.menu_dict['FileMenu'].menu_dict['视图']['管理工具'][self.name()].setChecked(False)
        event.accept()

    def addButton(self, button):
        self.titleBarWidget().addButton(button)
