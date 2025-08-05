from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QFrame, QPushButton, QHBoxLayout


class FrameDlg(QFrame):
    def __init__(self, parent=None, name='WidgetName', position='RightTop', move_flag=False, quit_flag=True):
        super().__init__(parent)
        self.parent = parent
        self.position = position
        self.move_flag = move_flag
        self.quit_flag = quit_flag
        self.setObjectName(name)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(2, 2, 2, 2)
        # 背景颜色设置为灰色
        self.setStyleSheet("QFrame{background-color: #F0F0F0; }")
        self.setVisible(False)
        if self.quit_flag:
            self.quit_button = self.add_action('cancel', '退出', 'resource/images/smallCancel.png')
            self.quit_button.clicked.connect(self.cancel)
            self.layout.addWidget(self.quit_button)
        self.setLayout(self.layout)

        # 初始化拖拽用的变量
        self.dragging = False
        self.offset = QPoint()

    def showEvent(self, event):
        super().showEvent(event)
        self.update_position()
        if not self.move_flag:
            self.parent.resizeSig.connect(self.update_position)

    def update_position(self):
        # 获取窗口的宽度和按钮的宽度
        window_width = self.parent.width()
        button_width = self.width()
        window_height = self.parent.height()
        button_height = self.height()
        # 设置按钮的位置为窗口右上角
        if self.position == 'RightTop':
            self.move(window_width - button_width - 5, 5)
        elif self.position == 'LeftTop':
            self.move(5, 5)
        elif self.position == 'RightBottom':
            self.move(window_width - button_width - 5, window_height - button_height - 5)
        elif self.position == 'LeftBottom':
            self.move(5, window_height - button_height - 5)

    def add_action(self, name, tooltip, icon):
        action = QPushButton(self)
        action.setIcon(QIcon(icon))
        action.setToolTip(tooltip)
        action.setObjectName(name)
        action.setFixedSize(20, 20)
        if self.quit_flag:
            # 在弹簧前插入新的按钮，使得新按钮出现在 quit_button 的左边
            self.layout.insertWidget(self.layout.count() - 1, action)
        else:
            self.layout.addWidget(action)
        return action

    # 退出函数
    def cancel(self):
        self.setVisible(False)

    def mousePressEvent(self, event):
        if self.move_flag and event.button() == Qt.LeftButton:
            self.dragging = True
            self.offset = event.pos()

    def mouseMoveEvent(self, event):
        if self.move_flag and self.dragging:
            self.move(self.mapToParent(event.pos() - self.offset))

    def mouseReleaseEvent(self, event):
        if self.move_flag and event.button() == Qt.LeftButton:
            self.dragging = False
