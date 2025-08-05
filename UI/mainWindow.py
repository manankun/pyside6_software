import html
import math

import cv2
import cv2 as cv
import os.path as osp
import imgviz

from UI.Utils.calculate_threshold import calculate_rgb_mean
from UI.Widgets.LabelDialog import LabelDialog
from UI.Widgets.LabelListWidget import LabelListWidget, LabelListWidgetItem
from UI.Widgets.UniqueLabelQlistWidget import UniqueLabelQListWidget
from UI.Widgets.ZoomWidget import ZoomWidget
from __init__ import __appname__
from config import get_config

import numpy as np
from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtWidgets import QMenuBar, QHBoxLayout, QWidget

from UI.Canvas.Canvas import Canvas
from UI.Core.MenuBase import MenuBase
from UI.Core.ToolBase import DockTool, BarTool
from UI.Utils.dynamic_import import *
from label_file import LabelFile, LabelFileError

np.set_printoptions(suppress=True)

LABEL_COLORMAP = imgviz.label_colormap()


class MainWindow(QtWidgets.QMainWindow):

    FIT_WINDOW, FIT_WIDTH, MANUAL_ZOOM = 0, 1, 2

    def __init__(self, config=None):
        super(MainWindow, self).__init__()
        # 加载画布容器
        self.mainWidget = QWidget(self)
        self.mainWidget.setObjectName(u"mainWidget")
        self.showLayout = QHBoxLayout(self.mainWidget)
        self.showLayout.setObjectName(u"showLayout")
        self.showLayout.setContentsMargins(0, 0, 0, 8)  # 去除边距
        self.showLayout.setSpacing(0)  # 去除间隙

        # 配置文件 labelme/config/default_config.yaml
        if config is None:
            config = get_config()
        self.config = config
        print(self.config)

        self.canvas = Canvas(mainwindow=self)

        scrollArea = QtWidgets.QScrollArea()
        scrollArea.setWidget(self.canvas)
        scrollArea.setWidgetResizable(True)
        self.showLayout.addWidget(scrollArea)
        self.scrollBars = {
            "Vertical": scrollArea.verticalScrollBar(),
            "Horizontal": scrollArea.horizontalScrollBar(),
        }

        self.canvas.zoomRequest.connect(self.zoomRequest)
        self.canvas.scrollRequest.connect(self.scrollRequest)
        # canvas信号
        self.canvas.newShape.connect(self.newShape)

        self.setCentralWidget(self.mainWidget)

        # 文件列表
        self.fileListWidget = QtWidgets.QListWidget()
        # self.tirColorWidget = QtWidgets.QWidget()
        # self.histogramToolWidget = QtWidgets.QWidget()
        self.brushListWidget = QtWidgets.QListWidget()
        # 标签列表与对话框
        self.labelList = LabelListWidget()
        self.uniqLabelList = UniqueLabelQListWidget()
        self.labelDialog = LabelDialog(
            parent=self,
            labels=self.config["labels"],
            sort_labels=self.config["sort_labels"],
            show_text_field=self.config["show_label_text_field"],
            completion=self.config["label_completion"],
            fit_to_content=self.config["fit_to_content"],
            flags=self.config["label_flags"],
        )
        self.flag_widget = QtWidgets.QListWidget()

        # 状态属性
        self.dirty = False
        self.filename = None

        # 撤销功能相关
        self.noSelectionSlot = False

        # 动态加载菜单栏
        self.menu_dict = {}
        menu_tool_path = 'UI/Tools/MenuTools'
        self.menubar = QMenuBar(self)
        self.setMenuBar(self.menubar)
        self.import_property_tool(menu_tool_path, MenuBase)

        # 动态加载属性工具/状态栏工具
        self.property_tool_dict = {}
        self.navigation_tool_dict = {}
        property_tool_path = 'UI/Tools/PropertyTools'
        navigation_tool_path = 'UI/Tools/NavigationTools'
        self.import_property_tool(property_tool_path, DockTool)
        self.import_property_tool(navigation_tool_path, BarTool)

        print(self.property_tool_dict)
        print(self.navigation_tool_dict)

    #         super(MainWindow, self).__init__()
    #         # 加载画布容器
    #         self.mainWidget = QWidget(self)
    #         self.mainWidget.setObjectName(u"mainWidget")
    #         self.showLayout = QHBoxLayout(self.mainWidget)
    #         self.showLayout.setObjectName(u"showLayout")
    #         self.showLayout.setContentsMargins(0, 0, 0, 0)  # 去除边距
    #         self.showLayout.setSpacing(0)  # 去除间隙
    #         self.setCentralWidget(self.mainWidget)
    #         self.Canvas = Canvas(mainwindow=self)
    #         self.showLayout.addWidget(self.Canvas, 1)
    #
    #         # TODO 标签列表不同于labelme,这里需要存储区域的阈值


        # 输出的标签文件及列表
        self.output_file = None
        self.output_dir = None

        self.filename = None    # 文件名
        self.imageData = None   # 图片json信息
        self.otherData = None   # 图片其他json信息
        self.imagePath = None   # 图片路径
        self.labelFile = None   # 图片标注信息
        self.image = QtGui.QImage()

        self.lastOpenDir = None

        self.settings = QtCore.QSettings("PCBA", "PCBA")    # 组织名、应用程序名
    #         self.recentFiles = self.settings.value("recentFiles", []) or []
    #
        self.zoomWidget = ZoomWidget()
        # Callbacks:
        self.zoomWidget.valueChanged.connect(self.paintCanvas)
        # zoom = QtWidgets.QWidgetAction(self)
        # zoom.setDefaultWidget(self.zoomWidget)

        self.zoomMode = self.FIT_WINDOW
        self.zoom_values = {}  # key=filename, value=(zoom_mode, zoom_value)
        self.scaler = {
            self.FIT_WINDOW: self.scaleFitWindow,
            self.FIT_WIDTH: self.scaleFitWidth,
            # Set to one to scale to 100% when loading files.
            self.MANUAL_ZOOM: lambda: 1,
        }
        self.scroll_values = {
            "Horizontal": {},
            "Vertical": {},
        }  # key=filename, value=scroll_value

    # -------动态导入窗口------- #
    def import_property_tool(self, folder_path, class_name=None):
        all_subclasses = get_all_subclasses(folder_path, class_name)

        if class_name is MenuBase:
            # 按照 'sortOrder' 排序
            all_subclasses = sorted(all_subclasses, key=lambda x: x.sortOrder())

        # 获取属性工具类/状态栏工具类并实例化
        for tool in all_subclasses:
            if class_name is DockTool:
                self.property_tool_dict[tool.__name__] = tool(mainwindow=self)
                self.addDockWidget(self.property_tool_dict[tool.__name__].defaultDockArea(),
                                   self.property_tool_dict[tool.__name__])
            elif class_name is BarTool:
                self.navigation_tool_dict[tool.__name__] = tool(mainwindow=self, text=tool.textShow())
                self.addToolBar(self.navigation_tool_dict[tool.__name__].defaultToolBarArea(),
                                self.navigation_tool_dict[tool.__name__])
            elif class_name is MenuBase:
                self.menu_dict[tool.__name__] = tool(mainwindow=self)
                self.menubar.addAction(self.menu_dict[tool.__name__].menuAction())

    # -------画笔模式切换------- #
    def toggleDrawMode(self, edit=True, createMode="rectangle"):
        self.canvas.setEditing(edit)
        self.canvas.createMode = createMode
        if edit:
            # 编辑模式
            # self.navigation_tool_dict['StatusBar'].action_dict["circular_brush"].setEnabled(True)
            # self.navigation_tool_dict['StatusBar'].action_dict["triangular_brush"].setEnabled(True)
            self.navigation_tool_dict['StatusBar'].action_dict["rectangular_brush"].setEnabled(True)
            # self.navigation_tool_dict['StatusBar'].action_dict["teardrop_brush"].setEnabled(True)
            # self.navigation_tool_dict['StatusBar'].action_dict["crescent_brush"].setEnabled(True)
            # self.navigation_tool_dict['StatusBar'].action_dict["grooved_brush"].setEnabled(True)
            # self.navigation_tool_dict['StatusBar'].action_dict["array_feature"].setEnabled(True)
        else:
            # 创建模式
            if createMode == "rectangle":
                print("矩形画笔")
            else:
                raise ValueError("Unsupported createMode: %s" % createMode)

    # -------Canvas信号槽函数------- #
    def newShape(self):
        """Pop-up and give focus to the label editor.

        position MUST be in global coordinates.
        """
        items = self.uniqLabelList.selectedItems()
        text = None
        if items:
            text = items[0].data(QtCore.Qt.ItemDataRole.UserRole)
        flags = {}
        group_id = None
        description = ""
        if self.config["display_label_popup"] or not text:
            previous_text = self.labelDialog.edit.text()
            text, flags, group_id, description = self.labelDialog.popUp(text)
            if not text:
                self.labelDialog.edit.setText(previous_text)

        if text and not self.validateLabel(text):
            self.errorMessage(
                "Invalid label",
                "Invalid label '{}' with validation type '{}'".format(
                    text, self.config["validate_label"]
                ),
            )
            text = ""
        if text:
            self.labelList.clearSelection()
            shape = self.canvas.setLastLabel(text, flags)
            shape.group_id = group_id
            shape.description = description

            # 计算RGB阈值
            src_image = cv2.imread(self.filename)
            r_mean, g_mean, b_mean, cropped_image = calculate_rgb_mean(src_image, shape.shape_type, shape.points)
            shape.rgb_threshold = (r_mean, g_mean, b_mean)
            self.property_tool_dict['TricolorTool'].TricolorWidget.tirColorWidget.set_color(r_mean, g_mean, b_mean)
            self.property_tool_dict['HistogramTool'].HistogramToolWidget.histogramWidget.setImage(cropped_image)

            self.addLabel(shape)
            # TODO 设置可编辑标签按钮可用
            # self.actions.editMode.setEnabled(True)
            # self.actions.undoLastPoint.setEnabled(False)
            # self.actions.undo.setEnabled(True)
            self.setDirty()
        else:
            self.canvas.undoLastLine()
            self.canvas.shapesBackups.pop()

    def validateLabel(self, label):
        # no validation
        if self.config["validate_label"] is None:
            return True

        for i in range(self.uniqLabelList.count()):
            label_i = self.uniqLabelList.item(i).data(QtCore.Qt.ItemDataRole.UserRole)
            if self.config["validate_label"] in ["exact"]:
                if label_i == label:
                    return True
        return False

    def addLabel(self, shape):
        if shape.group_id is None:
            text = shape.label
        else:
            text = "{} ({})".format(shape.label, shape.group_id)
        # print("points")
        # print(shape.points)
        label_list_item = LabelListWidgetItem(text, shape)
        self.labelList.addItem(label_list_item)
        if self.uniqLabelList.findItemByLabel(shape.label) is None:
            item = self.uniqLabelList.createItemFromLabel(shape.label)
            self.uniqLabelList.addItem(item)
            rgb = self._get_rgb_by_label(shape.label)
            self.uniqLabelList.setItemLabel(item, shape.label, rgb)
        self.labelDialog.addLabelHistory(shape.label)

        self._update_shape_color(shape)
        label_list_item.setText(
            '{} <font color="#{:02x}{:02x}{:02x}">●</font>'.format(
                html.escape(text), *shape.fill_color.getRgb()[:3]
            )
        )

    def _update_shape_color(self, shape):
        r, g, b = self._get_rgb_by_label(shape.label)
        shape.line_color = QtGui.QColor(r, g, b)
        shape.vertex_fill_color = QtGui.QColor(r, g, b)
        shape.hvertex_fill_color = QtGui.QColor(255, 255, 255)
        shape.fill_color = QtGui.QColor(r, g, b, 128)
        shape.select_line_color = QtGui.QColor(255, 255, 255)
        shape.select_fill_color = QtGui.QColor(r, g, b, 155)

    def _get_rgb_by_label(self, label):
        if self.config["shape_color"] == "auto":
            item = self.uniqLabelList.findItemByLabel(label)
            if item is None:
                item = self.uniqLabelList.createItemFromLabel(label)
                self.uniqLabelList.addItem(item)
                rgb = self._get_rgb_by_label(label)
                self.uniqLabelList.setItemLabel(item, label, rgb)
            label_id = self.uniqLabelList.indexFromItem(item).row() + 1
            label_id += self.config["shift_auto_shape_color"]
            return LABEL_COLORMAP[label_id % len(LABEL_COLORMAP)]
        elif (
            self.config["shape_color"] == "manual"
            and self.config["label_colors"]
            and label in self.config["label_colors"]
        ):
            return self.config["label_colors"][label]
        elif self.config["default_shape_color"]:
            return self.config["default_shape_color"]
        return 0, 255, 0

    # -------页面相关------- #
    def scaleFitWindow(self):
        """Figure out the size of the pixmap to fit the main widget."""
        e = 2.0  # So that no scrollbars are generated.
        w1 = self.centralWidget().width() - e
        h1 = self.centralWidget().height() - e
        a1 = w1 / h1
        # Calculate a new scale value based on the pixmap's aspect ratio.
        w2 = self.canvas.pixmap.width() - 0.0
        h2 = self.canvas.pixmap.height() - 0.0
        a2 = w2 / h2
        return w1 / w2 if a2 >= a1 else h1 / h2

    def scaleFitWidth(self):
        # The epsilon does not seem to work too well here.
        w = self.centralWidget().width() - 2.0
        return w / self.canvas.pixmap.width()

    def paintCanvas(self):
        assert not self.image.isNull(), "cannot paint null image"
        self.canvas.scale = 0.01 * self.zoomWidget.value()
        self.canvas.adjustSize()
        self.canvas.update()
    #
    #     def addRecentFile(self, filename):
    #         if filename in self.recentFiles:
    #             self.recentFiles.remove(filename)
    #         elif len(self.recentFiles) >= self.maxRecent:
    #             self.recentFiles.pop()
    #         self.recentFiles.insert(0, filename)

    # -------工具函数------- #
    # 错误消息弹窗
    def errorMessage(self, title, message):
        return QtWidgets.QMessageBox.critical(
            self, title, "<p><b>%s</b></p>%s" % (title, message)
        )

    # 底部状态栏消息
    def status(self, message, delay=5000):
        self.statusBar().showMessage(message, delay)

    # -------文件相关------- #
    # 关闭前判断是否需要保存文件标注信息
    def mayContinue(self):
        if not self.dirty:
            return True
        mb = QtWidgets.QMessageBox
        # TODO format(self.filename)需要引用自己的文件名（xxxx.jpg)
        msg = '关闭之前保存标注信息到 "{}"?'.format(self.filename)
        answer = mb.question(
            self,
            "保存标注信息?",
            msg,
            mb.StandardButton.Save | mb.StandardButton.Discard | mb.StandardButton.Cancel,
            mb.StandardButton.Save,
        )
        if answer == mb.StandardButton.Discard:
            return True
        elif answer == mb.StandardButton.Save:
            # 需要实现保存文件的逻辑self.saveFile()
            # self.saveFile()
            self.navigation_tool_dict['ViewBar'].action_dict["save"].trigger()
            return True
        else:  # answer == mb.Cancel
            return False

    # 更新窗口信息
    def setClean(self):
        self.dirty = False
        # print(f"Current file:{self.filename}")
        title = __appname__
        if self.filename is not None:
            title = "{} - {}".format(title, self.filename)
        self.setWindowTitle(title)

    def setDirty(self):
        if self.config["auto_save"]:
            label_file = osp.splitext(self.imagePath)[0] + ".json"
            if self.output_dir:
                label_file_without_path = osp.basename(label_file)
                label_file = osp.join(self.output_dir, label_file_without_path)
            # self.saveLabels(label_file) 自动保存标签文件
            return
        self.dirty = True
        # 设置保存、撤销按钮为可用状态
        self.navigation_tool_dict['ViewBar'].action_dict["save"].setEnabled(True)
        self.navigation_tool_dict['ViewBar'].action_dict["rollback"].setEnabled(True)
        title = __appname__
        if self.filename is not None:
            title = "{} - {}*".format(title, self.filename)
        self.setWindowTitle(title)

    # 获取文件目录下的图片文件列表
    @property
    def imageList(self):
        lst = []
        for i in range(self.fileListWidget.count()):
            item = self.fileListWidget.item(i)
            lst.append(item.text())
        return lst

    # 打开文件
    def loadFile(self, filename=None):
        """Load the specified file, or the last opened file if None."""
        # changing fileListWidget loads file
        if filename in self.imageList and (
                self.fileListWidget.currentRow() != self.imageList.index(filename)
        ):
            self.fileListWidget.setCurrentRow(self.imageList.index(filename))
            self.fileListWidget.repaint()
            # return

        self.resetState()
        self.canvas.setEnabled(False)
        if filename is None:
            filename = self.settings.value("filename", "")
        filename = str(filename)
        if not QtCore.QFile.exists(filename):
            self.errorMessage("文件打开错误", "不存在文件:<b>%s</b>" % filename)
            return False
        # 假定是相同的名称，但是JSON扩展名
        self.status(
            str("加载中 %s...") % osp.basename(str(filename))
        )
        label_file = osp.splitext(filename)[0] + ".json"
        if self.output_dir:
            label_file_without_path = osp.basename(label_file)
            label_file = osp.join(self.output_dir, label_file_without_path)
        if QtCore.QFile.exists(label_file) and LabelFile.is_label_file(
                label_file
        ):
            try:
                # 加载标签文件(Json格式)
                self.labelFile = LabelFile(label_file)
            except LabelFileError as e:
                self.errorMessage(
                    "打开文件错误",
                    "<p><b>%s</b></p><p>检查<i>%s</i>是否为有效的标注文件" % (e, label_file)
                )
                self.status("读取文件出错: %s" % label_file)
                return False
            self.imageData = self.labelFile.imageData
            self.imagePath = osp.join(
                osp.dirname(label_file),
                self.labelFile.imagePath,
            )
            self.otherData = self.labelFile.otherData
        else:
            self.imageData = LabelFile.load_image_file(filename)
            if self.imageData:
                self.imagePath = filename
            self.labelFile = None
        image = QtGui.QImage.fromData(self.imageData)

        if image.isNull():
            formats = [
                "*.{}".format(fmt.data().decode())
                for fmt in QtGui.QImageReader.supportedImageFormats()
            ]
            self.errorMessage(
                "打开文件错误",
                "<p>检查<i>{0}</i>是有效的图片文件。<br/>支持的图片格式为: {1}</p>".format(filename, ",".join(formats)),
            )
            self.status("读取文件出错: %s" % filename)
            return False
        self.image = image
        self.filename = filename
        # if self._config["keep_prev"]:
        #     prev_shapes = self.Canvas.shapes

        # 将图片转换为QPixmap并加载到容器canvas
        self.canvas.loadPixmap(QtGui.QPixmap.fromImage(self.image))

        # 加载可使用的画笔
        self.toggleDrawMode(True)

        # 绘制整张图片的直方图
        src = cv.imread(self.filename)
        # point11 = (127.27272727272727,
        #            57.4025974025974)
        # point22 = (164.67532467532467,
        #            75.58441558441558)
        # r_mean, g_mean, b_mean, cropped_image = calculate_rgb_mean(src, point11, point22)
        # print(r_mean, g_mean, b_mean)
        self.property_tool_dict['HistogramTool'].HistogramToolWidget.histogramWidget.setImage(src)
        self.navigation_tool_dict['StatusBar'].action_dict["rectangular_brush"].setChecked(False)
        self.navigation_tool_dict['ViewBar'].action_dict["save"].setEnabled(False)

        # flags = {k: False for k in self._config["flags"] or []}
        # if self.labelFile:
        #     self.loadLabels(self.labelFile.shapes)
        #     if self.labelFile.flags is not None:
        #         flags.update(self.labelFile.flags)
        # self.loadFlags(flags)
        # if self._config["keep_prev"] and self.noShapes():
        #     self.loadShapes(prev_shapes, replace=False)
        #     self.setDirty()
        # else:
        #     self.setClean()
        self.setClean()
        self.canvas.setEnabled(True)

        # set zoom values
        is_initial_load = not self.zoom_values
        if self.filename in self.zoom_values:
            self.zoomMode = self.zoom_values[self.filename][0]
            self.setZoom(self.zoom_values[self.filename][1])
        # elif is_initial_load or not self._config["keep_prev_scale"]:
        elif is_initial_load or not False:
            self.adjustScale(initial=True)
        # set scroll values
        for orientation in self.scroll_values:
            if self.filename in self.scroll_values[orientation]:
                self.setScroll(
                    orientation, self.scroll_values[orientation][self.filename]
                )
        self.paintCanvas()
        # self.addRecentFile(self.filename)
        self.canvas.setFocus()
        self.status(str("Loaded %s") % osp.basename(str(filename)))
        return True

    def resetState(self):
        self.labelList.clear()
        self.filename = None
        self.imagePath = None
        self.imageData = None
        self.labelFile = None
        self.otherData = None
        self.canvas.resetState()

    def adjustScale(self, initial=False):
        value = self.scaler[self.FIT_WINDOW if initial else self.zoomMode]()
        value = int(100 * value)
        self.zoomWidget.setValue(value)
        self.zoom_values[self.filename] = (self.zoomMode, value)

    # -------canvas响应函数------- #
    # 窗口缩放
    def zoomRequest(self, delta, pos):
        canvas_width_old = self.canvas.width()
        units = 1.1
        if delta < 0:
            units = 0.9
        self.addZoom(units)

        canvas_width_new = self.canvas.width()
        self.paintCanvas()
        if canvas_width_old != canvas_width_new:
            canvas_scale_factor = canvas_width_new / canvas_width_old

            x_shift = round(pos.x() * canvas_scale_factor) - pos.x()
            y_shift = round(pos.y() * canvas_scale_factor) - pos.y()

            self.setScroll(
                "Horizontal",
                self.scrollBars["Horizontal"].value() + x_shift,
            )
            self.setScroll(
                "Vertical",
                self.scrollBars["Vertical"].value() + y_shift,
            )

    def addZoom(self, increment=1.1):
        zoom_value = self.zoomWidget.value() * increment
        if increment > 1:
            zoom_value = math.ceil(zoom_value)
        else:
            zoom_value = math.floor(zoom_value)
        self.setZoom(zoom_value)

    def setZoom(self, value):
        self.zoomMode = self.MANUAL_ZOOM
        self.zoomWidget.setValue(value)
        self.zoom_values[self.filename] = (self.zoomMode, value)

    def scrollRequest(self, delta, orientation):
        units = -delta * 0.1  # natural scroll
        bar = self.scrollBars[orientation]
        value = bar.value() + bar.singleStep() * units
        self.setScroll(orientation, value)

    def setScroll(self, orientation, value):
        self.scrollBars[orientation].setValue(int(value))
        self.scroll_values[orientation][self.filename] = value
