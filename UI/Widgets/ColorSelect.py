from PySide6.QtCore import Signal, QObject
from PySide6.QtGui import QColor, Qt
from PySide6.QtWidgets import QPushButton, QColorDialog, QHBoxLayout, QWidget


# 创建信号类
class ColorSignal(QObject):
    colorChanged = Signal(QColor)


class ColorSelect(QWidget):
    def __init__(self, parent=None, color=[0, 0, 0]):
        super().__init__()
        self.layout = QHBoxLayout(self)
        # 仅垂直居中
        self.layout.setContentsMargins(3, 0, 0, 0)
        self.layout.setAlignment(Qt.AlignLeft)

        self.parent = parent
        # 设置默认颜色-灰色不透明
        self.color = QColor(*color)

        self.content = QPushButton()
        # 设置默认边框为灰色
        self.content.setStyleSheet(f"border: 1px solid gray; background-color: {self.color.name()}")
        # 设置默认大小为10*10
        self.content.setFixedSize(15, 15)
        self.content.clicked.connect(self.onColorButtonClicked)

        self.layout.addWidget(self.content)
        self.setLayout(self.layout)

        # 设置信号槽
        self.colorSignal = ColorSignal()

    def onColorButtonClicked(self):
        color = QColorDialog.getColor(self.color, self.parent, "选择颜色")
        if color.isValid():
            self.content.setStyleSheet(f"border: 1px solid gray; background-color: {color.name()}")
            self.color = color
            self.colorSignal.colorChanged.emit(self.color)

    def setSize(self, width, height):
        self.content.setFixedSize(width, height)
