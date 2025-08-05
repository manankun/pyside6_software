import json
import uuid

from PySide6 import QtGui
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QMenu

from UI.Core.ActionBase import LibBase, ActionBase
from UI.Utils.dynamic_import import get_all_subclasses
from UI.Widgets.CheckableMenu import CheckableMenu


class MenuBase(QMenu):
    """Base class for all MenuBase tools

    .. py:method:: name()
        :staticmethod:

        Returns name of this tool
    """

    def __init__(self):
        super(MenuBase, self).__init__()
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
        return "默认菜单提示"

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
        return "ActionBase"

    @staticmethod
    def getIcon():
        return QtGui.QIcon.fromTheme("go-home")

    @staticmethod
    def sortOrder():
        return 1

    def create_action(self):
        # 库函数触发型动作
        self.lib_subclasses = get_all_subclasses(self.current_path, LibBase)
        self.actionLib = self.lib_subclasses[0](self.mainWindow)

        # 读取 JSON 配置文件
        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        self.all_subclasses = get_all_subclasses(self.action_path, ActionBase)

        # 设置菜单栏的名称
        self.setTitle(list(config.keys())[0])

        # 创建 QAction 和 QIcon
        main_menu = SubMenu(list(config.keys())[0], self, top=True, menu=self)
        self.menu_dict = main_menu.restore_from_dict(
            dict(sorted(config[list(config.keys())[0]].items(), key=lambda item: item[1]["sortOrder"])))


class SubMenu(CheckableMenu):
    def __init__(self, title, parent=None, top=False, menu=None):
        super().__init__(title, parent, top)
        self.menu = menu

    def restore_from_dict(self, menu_dict):
        menu_dict_action = {}
        for key, value in menu_dict.items():
            if value.get('subMenu') is not None:  # 如果 subMenu 不为空，表示这是一个子菜单
                submenu = SubMenu(key, self.container, top=False, menu=self.menu)
                submenu.setIcon(QIcon(value['icon']))  # 设置图标
                self.container.addMenu(submenu)  # 添加子菜单到容器中
                # 递归恢复子菜单项
                submenu_actions = submenu.restore_from_dict(
                    dict(sorted(value['subMenu'].items(), key=lambda item: item[1].get("sortOrder", 0))))
                menu_dict_action[key] = submenu_actions
            else:  # 否则，这是一个普通的菜单项
                if isinstance(value.get('trigger'), bool):  # 判断 trigger 是否为布尔值
                    action = self.add_click_action(key, value, True)
                elif isinstance(value.get('trigger'), str):  # 判断 trigger 是否为字符串
                    action = self.add_click_action(key, value, False)
                menu_dict_action[key] = action  # 保存菜单项到 menu_dict_action 中
        return menu_dict_action

    def add_click_action(self, text, value, checkable):
        if value['type'] == 'function':
            action = QAction(text, self.container)
            # 动态创建槽函数并连接到 QAction 的 triggered 信号
            callback = eval('self.menu.actionLib.' + value['callback'])
            if checkable:
                action.setCheckable(True)
                action.setChecked(value['trigger'])
                action.toggled.connect(callback)
            else:
                action.setCheckable(False)
                action.triggered.connect(callback)
        elif value['type'] == 'class':
            for act in self.menu.all_subclasses:
                if act.name() == value['name']:
                    action = act(self.menu.mainWindow, text, self.container)
                    if checkable:
                        action.setCheckable(True)
                        action.setChecked(value['trigger'])
                    else:
                        action.setCheckable(False)
        # 设置 QAction 的图标
        action.setIcon(QIcon(value['icon']))
        # 设置 QAction 的提示信息
        action.setToolTip(value['tooltip'])
        self.container.addAction(action)
        return action
