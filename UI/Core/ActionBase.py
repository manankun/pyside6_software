import uuid

from PySide6 import QtGui
from PySide6.QtGui import QAction


class ActionBase(QAction):
    """Base class for all editor tools

    .. py:method:: name()
        :staticmethod:

        Returns name of this tool
    """

    def __init__(self):
        super(ActionBase, self).__init__()
        self.uid = uuid.uuid4()
        self.triggered.connect(self.onTrigger)

    def onTrigger(self):
        """Called when tool is triggered
        """
        pass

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
        return "ActionBase"

    @staticmethod
    def getIcon():
        return QtGui.QIcon.fromTheme("go-home")

    @staticmethod
    def sortOrder():
        return 1

    @staticmethod
    def type():
        return "class"


class LibBase:
    """Base class for LibBase

    .. py:method:: name()
        :staticmethod:

        Returns name of this tool
    """

    def __init__(self):
        super(LibBase, self).__init__()
        self.uid = uuid.uuid4()

    def setAppInstance(self, mainWindow):
        if self.mainWindow is None:
            self.mainWindow = mainWindow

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
        return "LibBase"
