import os
import os.path as osp
import natsort

from PySide6 import QtGui, QtWidgets, QtCore

from UI.Core.ActionBase import LibBase
from UI.Widgets.FileDialogPreview import FileDialogPreview
from __init__ import __appname__
from label_file import LabelFile, LabelFileError


class ViewLib(LibBase):
    """docstring for ViewLib """

    def __init__(self, mainwindow=None):
        super(ViewLib, self).__init__()
        self.mainWindow = mainwindow

    def open_file(self, _value=False):
        if not self.mainWindow.mayContinue():
            return
        path = osp.dirname(str(self.mainWindow.filename)) if self.mainWindow.filename else "../../../../"
        formats = [
            "*.{}".format(fmt.data().decode())
            for fmt in QtGui.QImageReader.supportedImageFormats()
        ]
        filters = "图片与标注文件 (%s)" % " ".join(
            formats + ["*%s" % LabelFile.suffix]
        )
        fileDialog = FileDialogPreview(self.mainWindow)
        fileDialog.setFileMode(FileDialogPreview.FileMode.ExistingFile)
        fileDialog.setNameFilter(filters)
        fileDialog.setWindowTitle(
            "%s - 选择图片或标注文件" % __appname__,
        )
        fileDialog.setWindowFilePath(path)
        fileDialog.setViewMode(FileDialogPreview.ViewMode.Detail)
        if fileDialog.exec_():
            fileName = fileDialog.selectedFiles()[0]
            if fileName:
                self.mainWindow.loadFile(fileName)

    # 打开文件夹
    def open_folder(self, _value=False, dirpath=None):

        if not self.mainWindow.mayContinue():
            return

        defaultOpenDirPath = dirpath if dirpath else "."
        if self.mainWindow.lastOpenDir and osp.exists(self.mainWindow.lastOpenDir):
            defaultOpenDirPath = self.mainWindow.lastOpenDir
        else:
            defaultOpenDirPath = (
                osp.dirname(self.mainWindow.filename) if self.mainWindow.filename else "."
            )

        targetDirPath = str(
            QtWidgets.QFileDialog.getExistingDirectory(
                self.mainWindow,
                "%s - 打开目录" % __appname__,
                defaultOpenDirPath,
                QtWidgets.QFileDialog.Option.ShowDirsOnly
                | QtWidgets.QFileDialog.Option.DontResolveSymlinks,
            )
        )
        self.importDirImages(targetDirPath)

    def importDirImages(self, dirpath, pattern=None, load=True):
        self.mainWindow.navigation_tool_dict['ViewBar'].action_dict["prev_page"].setEnabled(True)
        self.mainWindow.navigation_tool_dict['ViewBar'].action_dict["next_page"].setEnabled(True)
        if not self.mainWindow.mayContinue() or not dirpath:
            return

        self.mainWindow.lastOpenDir = dirpath
        self.mainWindow.filename = None
        self.mainWindow.fileListWidget.clear()

        for filename in self.scanAllImages(dirpath):
            if pattern and pattern not in filename:
                continue
            label_file = osp.splitext(filename)[0] + ".json"
            if self.mainWindow.output_dir:
                label_file_without_path = osp.basename(label_file)
                label_file = osp.join(self.mainWindow.output_dir, label_file_without_path)
            item = QtWidgets.QListWidgetItem(filename)
            item.setFlags(QtCore.Qt.ItemFlag.ItemIsEnabled | QtCore.Qt.ItemFlag.ItemIsSelectable)
            if QtCore.QFile.exists(label_file) and LabelFile.is_label_file(
                label_file
            ):
                item.setCheckState(QtCore.Qt.CheckState.Checked)
            else:
                item.setCheckState(QtCore.Qt.CheckState.Unchecked)
            self.mainWindow.fileListWidget.addItem(item)
        self.openNextImg(load=load)

    def scanAllImages(self, folderPath):
        extensions = [
            ".%s" % fmt.data().decode().lower()
            for fmt in QtGui.QImageReader.supportedImageFormats()
        ]

        images = []
        for root, dirs, files in os.walk(folderPath):
            for file in files:
                if file.lower().endswith(tuple(extensions)):
                    relativePath = osp.join(root, file)
                    # 将反斜杠转换为正斜杠
                    relativePath = relativePath.replace('\\', '/')
                    images.append(relativePath)
        images = natsort.os_sorted(images)
        return images

    def openNextImg(self, _value=False, load=True):
        # print(self.mainWindow.filename)
        # print(self.mainWindow.output_dir)
        # print(self.mainWindow.output_file)
        # keep_prev = self.mainWindow.config["keep_prev"]
        # print(keep_prev)
        # print(len(self.mainWindow.imageList))
        # if QtWidgets.QApplication.keyboardModifiers() == (
        #     QtCore.Qt.KeyboardModifier.ControlModifier | QtCore.Qt.KeyboardModifier.ShiftModifier
        # ):
        #     self.mainWindow.config["keep_prev"] = True

        if not self.mainWindow.mayContinue():
            return

        if len(self.mainWindow.imageList) <= 0:
            return

        filename = None
        if self.mainWindow.filename is None:
            filename = self.mainWindow.imageList[0]
        elif self.mainWindow.filename in self.mainWindow.imageList:
            currIndex = self.mainWindow.imageList.index(self.mainWindow.filename)
            if currIndex + 1 < len(self.mainWindow.imageList):
                filename = self.mainWindow.imageList[currIndex + 1]
            else:
                filename = self.mainWindow.imageList[-1]
        else:
            filename = self.mainWindow.imageList[0]
        self.mainWindow.filename = filename

        if self.mainWindow.filename and load:
            self.mainWindow.loadFile(self.mainWindow.filename)

        # self.mainWindow.config["keep_prev"] = keep_prev

    def openPrevImg(self, _value=False):
        # keep_prev = self.mainWindow.config["keep_prev"]
        # print(len(self.mainWindow.imageList))
        # if QtWidgets.QApplication.keyboardModifiers() == (
        #     QtCore.Qt.KeyboardModifier.ControlModifier | QtCore.Qt.KeyboardModifier.ShiftModifier
        # ):
        #     self.mainWindow.config["keep_prev"] = True
        if not self.mainWindow.mayContinue():
            return

        if len(self.mainWindow.imageList) <= 0:
            return

        if self.mainWindow.filename is None:
            return

        currIndex = self.mainWindow.imageList.index(self.mainWindow.filename)
        if currIndex - 1 >= 0:
            filename = self.mainWindow.imageList[currIndex - 1]
            if filename:
                self.mainWindow.loadFile(filename)

        # self.mainWindow.config["keep_prev"] = keep_prev

    def open_prev(self):
        self.openPrevImg()

    def open_next(self):
        self.openNextImg(load=True)

    # -----------保存文件相关------------- #
    def save(self, _value=False):
        assert not self.mainWindow.image.isNull(), "cannot save empty image"
        if self.mainWindow.labelFile:
            # DL20180323 - overwrite when in directory
            self._saveFile(self.mainWindow.labelFile.filename)
        elif self.mainWindow.output_file:
            self._saveFile(self.mainWindow.output_file)
            self.mainWindow.close()
        else:
            self._saveFile(self.saveFileDialog())

    def _saveFile(self, filename):
        if filename and self.saveLabels(filename):
            # self.addRecentFile(filename)
            self.mainWindow.setClean()

    def saveLabels(self, filename):
        lf = LabelFile()

        def format_shape(s):
            data = s.other_data.copy()
            data.update(
                dict(
                    label=s.label,
                    points=[(p.x(), p.y()) for p in s.points],
                    rgb_threshold=s.rgb_threshold,
                    group_id=s.group_id,
                    description=s.description,
                    shape_type=s.shape_type,
                    flags=s.flags,
                )
            )
            return data

        shapes = [format_shape(item.shape()) for item in self.mainWindow.labelList]
        flags = {}
        for i in range(self.mainWindow.flag_widget.count()):
            item = self.mainWindow.flag_widget.item(i)
            key = item.text()
            flag = item.checkState() == QtCore.Qt.CheckState.Checked
            flags[key] = flag
        try:
            imagePath = osp.relpath(self.mainWindow.imagePath, osp.dirname(filename))
            imageData = self.mainWindow.imageData if self.mainWindow.config["store_data"] else None
            if osp.dirname(filename) and not osp.exists(osp.dirname(filename)):
                os.makedirs(osp.dirname(filename))
            lf.save(
                filename=filename,
                shapes=shapes,
                imagePath=imagePath,
                imageData=imageData,
                imageHeight=self.mainWindow.image.height(),
                imageWidth=self.mainWindow.image.width(),
                otherData=self.mainWindow.otherData,
                flags=flags,
            )
            self.mainWindow.labelFile = lf
            items = self.mainWindow.fileListWidget.findItems(
                self.mainWindow.imagePath, QtCore.Qt.MatchFlag.MatchExactly
            )
            if len(items) > 0:
                if len(items) != 1:
                    raise RuntimeError("There are duplicate files.")
                items[0].setCheckState(QtCore.Qt.CheckState.Checked)
            # disable allows next and previous image to proceed
            # self.filename = filename
            return True
        except LabelFileError as e:
            self.mainWindow.errorMessage(
                "Error saving label data", "<b>%s</b>" % e
            )
            return False

    def saveFileDialog(self):
        caption = "%s - Choose File" % __appname__
        filters = "Label files (*%s)" % LabelFile.suffix
        if self.mainWindow.output_dir:
            dlg = QtWidgets.QFileDialog(
                self.mainWindow, caption, self.mainWindow.output_dir, filters
            )
        else:
            dlg = QtWidgets.QFileDialog(
                self.mainWindow, caption, self.currentPath(), filters
            )
        dlg.setDefaultSuffix(LabelFile.suffix[1:])
        dlg.setAcceptMode(QtWidgets.QFileDialog.AcceptMode.AcceptSave)
        dlg.setOption(QtWidgets.QFileDialog.Option.DontConfirmOverwrite, False)
        dlg.setOption(QtWidgets.QFileDialog.Option.DontUseNativeDialog, False)
        basename = osp.basename(osp.splitext(self.mainWindow.filename)[0])
        if self.mainWindow.output_dir:
            default_labelfile_name = osp.join(
                self.mainWindow.output_dir, basename + LabelFile.suffix
            )
        else:
            default_labelfile_name = osp.join(
                self.currentPath(), basename + LabelFile.suffix
            )
        filename = dlg.getSaveFileName(
            self.mainWindow,
            "Choose File",
            default_labelfile_name,
            "Label files (*%s)" % LabelFile.suffix,
        )
        if isinstance(filename, tuple):
            filename, _ = filename
        return filename

    def currentPath(self):
        return osp.dirname(str(self.mainWindow.filename)) if self.mainWindow.filename else "."

    def delete(self):
        print("delete")

    # -----------撤销相关------------- #
    def rollback(self):
        self.undoShapeEdit()

    def undoShapeEdit(self):
        self.mainWindow.canvas.restoreShape()
        self.mainWindow.labelList.clear()
        self.loadShapes(self.mainWindow.canvas.shapes)
        self.mainWindow.navigation_tool_dict['ViewBar'].action_dict["rollback"].setEnabled(self.mainWindow.canvas.isShapeRestorable)

    def loadShapes(self, shapes, replace=True):
        self.mainWindow.noSelectionSlot = True
        for shape in shapes:
            self.mainWindow.addLabel(shape)
        self.mainWindow.labelList.clearSelection()
        self.mainWindow.noSelectionSlot = False
        self.mainWindow.canvas.loadShapes(shapes, replace=replace)

    def quit(self):
        if not self.mainWindow.mayContinue():
            return
        # 退出程序
        self.mainWindow.close()
