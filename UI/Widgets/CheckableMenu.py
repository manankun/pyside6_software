from PySide6.QtGui import QIcon, QAction
from PySide6.QtWidgets import QMenu, QStyle


class CheckableMenu(QMenu):
    def __init__(self, title, parent=None, top=False):
        super().__init__(title, parent)
        self.top = top
        self.parent = parent
        if self.top:
            self.container = self.parent
        else:
            self.container = self
        self.aboutToShow.connect(self.update_icons)

    def mouseReleaseEvent(self, event):
        action = self.actionAt(event.pos())
        if action and action.isCheckable():
            action.setChecked(not action.isChecked())
            self.update_icon(action)
        else:
            super().mouseReleaseEvent(event)

    def update_icon(self, action):
        if action.isChecked():
            action.setIcon(self.style().standardIcon(QStyle.SP_DialogApplyButton))
        else:
            action.setIcon(QIcon())

    def update_icons(self):
        for action in self.actions():
            if action.isCheckable():
                self.update_icon(action)

    def add_checkable_action(self, text, checkable=True):
        action = QAction(text, self.container)
        action.setCheckable(checkable)
        self.container.addAction(action)
        action.toggled.connect(self.on_action_toggled)
        return action

    def on_action_toggled(self, checked):
        action = self.sender()

    def restore_from_dict(self, menu_dict):
        for key, value in menu_dict.items():
            if value['subMenu'] is not None:  # 如果值是字典，则是子菜单
                submenu = CheckableMenu(key, self.container)
                self.container.addMenu(submenu)
                submenu.restore_from_dict(value['subMenu'])
            elif value['subMenu'] is None:  # 否则是菜单项
                if isinstance(value['trigger'], bool):  # 否则是菜单项
                    action = self.add_checkable_action(key)
                    action.setChecked(value['trigger'])
                elif isinstance(value['trigger'], str):  # 否则是菜单项
                    action = self.add_checkable_action(key, checkable=False)
