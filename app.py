import sys

from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import QApplication, QSplashScreen
from __init__ import __appname__
from UI.mainWindow import MainWindow


def main():
    app = QApplication(sys.argv)
    # 启动动画
    splash_pix = QPixmap('./resource/icons/view/logo_trans_big.png')
    splash = QSplashScreen(splash_pix)
    splash.show()
    app.processEvents()
    # 加载主窗口
    window = MainWindow()
    window.setWindowIcon(QIcon('./resource/icons/view/logo_trans_big.png'))
    app.setApplicationName(__appname__)
    window.setWindowTitle('辅助标注软件')
    # 设置窗口的位置和尺寸 (X, Y, 宽, 高)
    # window.setGeometry(300, 100, 1350, 900)
    window.showMaximized()  # 设置全屏显示
    # 显示窗口
    window.show()
    splash.hide()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
