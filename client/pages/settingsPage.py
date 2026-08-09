from typing import Type, Optional
from PyEasyUtils import setRichText
from PySide6.QtCore import Qt, QRect, QSize, SignalInstance
from PySide6.QtWidgets import *
from QEasyWidgets import QFunctions as QFunc
from QEasyWidgets.Common import FileDialogMode
from QEasyWidgets.Components import *

from .common import ComponentFlag, SubPage, Page
#from assets import *
from credentials import CredentialsStore
from functions import *

##############################################################################################################################

class SubSettingsPage(SubPage):
    """
    """
    def __init__(self, parent = None, paramsManager: ParamsManager = ...):
        super().__init__(parent)

        self.paramsManager = paramsManager

        layout = self.cleanLayout()
        layout.addWidget(self.contentWidget, 0, 0)

    def _setLabelText(self, label, text, size = 12):
        QFunc.setText(
            widget = label,
            text = setRichText(
                size = size,
                text = text,
            )
        )

    def _setButtonMenu(self, menuButton: MenuButton, widget):
        menuButton.setMenu(
            actionEvents = {
                self.tr("重置"): lambda: self.paramsManager.resetParam(widget),
                self.tr("复制"): lambda: QApplication.clipboard().setText(str(Function_GetParam(widget))),
            }
        )

    def _addToChildFrame(self, *args):
        if len(args) == 1 and isinstance(args[0], QLayout): # 复合布局直接复用 SubPage 的实现
            return super()._addToChildFrame(*args)
        label, inputWidget, menuButton = args
        label.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))
        inputWidget.setMinimumSize(QSize(123, 30))
        menuButton.setFixedSize(QSize(27, 27))
        # 
        childFrame = QFrame()
        childFrame.setMinimumSize(QSize(0, 90))
        childFrame.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
            QFrame:hover {
                background-color: rgba(36, 36, 36, 12);
            }
        """)
        childFrame_layout = QGridLayout(childFrame)
        childFrame_layout.setSpacing(12)
        childFrame_layout.setContentsMargins(21, 12, 21, 12)
        childFrame_layout.addWidget(label, 0, 0)
        childFrame_layout.addWidget(inputWidget, 0, 1, Qt.AlignRight) if not isinstance(inputWidget, QTableView) else childFrame_layout.addWidget(inputWidget, 1, 0)
        childFrame_layout.addWidget(menuButton, 0, 2, Qt.AlignCenter)
        return childFrame

    def addLineEditFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ..., toolTip: Optional[str] = None,
        fileDialogMode: Optional[FileDialogMode] = None, fileType: Optional[str] = None, directory: Optional[str] = None,
        section: str = ..., option: str = ..., defaultValue: str = ..., placeholderText: str = "", paramsManager: Optional[ParamsManager] = None,
    ):
        label = LabelBase(self)
        lineEdit = LineEditBase(self)
        button = MenuButton()
        self._setLabelText(label, text)
        lineEdit.setToolTip(toolTip) if toolTip is not None else None
        lineEdit.setFileDialog(fileDialogMode, fileType, directory) if fileDialogMode is not None else None
        (paramsManager or self.paramsManager).setParam(lineEdit, section, option, defaultValue, setPlaceholderText = True, placeholderText = placeholderText)
        self._setButtonMenu(button, lineEdit)
        containerDict = self._addToContainer(rootItemText, toolBoxText, label, lineEdit, button)
        return {
            ComponentFlag.LineEdit: lineEdit,
            **containerDict
        }

    def addCheckBoxFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ..., toolTip: Optional[str] = None,
        section: str = ..., option: str = ..., defaultValue: str = ..., paramsManager: Optional[ParamsManager] = None,
    ):
        label = LabelBase()
        checkBox = CheckBoxBase(self)
        button = MenuButton()
        self._setLabelText(label, text)
        checkBox.setToolTip(toolTip) if toolTip is not None else None
        (paramsManager or self.paramsManager).setParam(checkBox, section, option, defaultValue)
        self._setButtonMenu(button, checkBox)
        containerDict = self._addToContainer(rootItemText, toolBoxText, label, checkBox, button)
        return {
            ComponentFlag.CheckBox: checkBox,
            **containerDict
        }

    def addComboBoxFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ..., toolTip: Optional[str] = None,
        items: list = ..., currentIndex: Optional[int] = None,
        signal: Optional[SignalInstance] = None, textDict: Optional[dict] = None,
        section: str = ..., option: str = ..., defaultValue: str = ..., paramsManager: Optional[ParamsManager] = None,
    ):
        label = LabelBase(self)
        comboBox = ComboBoxBase(self)
        button = MenuButton()
        self._setLabelText(label, text)
        comboBox.setToolTip(toolTip) if toolTip is not None else None
        comboBox.addItems(items)
        if signal and textDict:
            signal.connect(
                lambda val: comboBox.setCurrentText(
                    EasyUtils.findKey(textDict, val)
                ) if EasyUtils.findKey(textDict, val) != comboBox.currentText() else None
            )
            comboBox.currentIndexChanged.connect(
                lambda: (
                    (paramsManager or self.paramsManager).config.editConfig(
                        section, option, textDict.get(comboBox.currentText())
                    ),
                    signal.emit(
                        textDict.get(comboBox.currentText())
                    )
                )
            )
        else:
            (paramsManager or self.paramsManager).setParam(comboBox, section, option, defaultValue)
        comboBox.setCurrentIndex(currentIndex) if currentIndex is not None else None
        self._setButtonMenu(button, comboBox)
        containerDict = self._addToContainer(rootItemText, toolBoxText, text, label, comboBox, button)
        return {
            ComponentFlag.ComboBox: comboBox,
            **containerDict
        }

    def addAPIKeyTableFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
        headerLabels: list = ...,
        sources: list = ..., credentials: CredentialsStore = ...,
    ):
        label = LabelBase()
        table = Table_APIKeys()
        button = MenuButton()
        self._setLabelText(label, text)
        table.setHorizontalHeaderLabels(headerLabels)
        table.setValue({source: credentials.apiKey(source) for source in sources})
        table.valueChanged.connect(lambda values: credentials.setApiKeys(values))
        button.setMenu(
            actionEvents = {
                self.tr("清空"): lambda: table.setValue({source: "" for source in sources}),
            }
        )
        self.apiKeyTable = table
        containerDict = self._addToContainer(rootItemText, toolBoxText, text, label, table, button)
        return {
            ComponentFlag.Table: table,
            **containerDict
        }

    def addTranssionCredentialFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
        envs: list = ..., credentials: CredentialsStore = ...,
    ):
        current = credentials.transsion()
        envs = list(envs) or list(credentials.transsionEnvs)

        label_env = LabelBase()
        self._setLabelText(label_env, "环境", 9)
        comboBox_env = ComboBoxBase()
        comboBox_env.addItems(envs)
        env = current.get("env") or (envs[0] if envs else "")
        comboBox_env.setCurrentText(env) if env in envs else comboBox_env.setCurrentIndex(0)

        label_appID = LabelBase()
        self._setLabelText(label_appID, "App ID", 9)
        lineEdit_appID = LineEditBase()
        lineEdit_appID.setPlaceholderText("Please enter the transsion appID")
        lineEdit_appID.setText(current.get("appID", ""))

        label_appSecret = LabelBase()
        self._setLabelText(label_appSecret, "App Secret", 9)
        lineEdit_appSecret = LineEditBase()
        lineEdit_appSecret.setEchoMode(QLineEdit.EchoMode.Password)
        lineEdit_appSecret.setPlaceholderText("Please enter the transsion appSecret")
        lineEdit_appSecret.setText(current.get("appSecret", ""))

        comboBox_env.currentTextChanged.connect(lambda value: credentials.updateTranssion(env = value))
        lineEdit_appID.textChanged.connect(lambda value: credentials.updateTranssion(appID = value))
        lineEdit_appSecret.textChanged.connect(lambda value: credentials.updateTranssion(appSecret = value))

        layout = QGridLayout()
        layout.setSpacing(12)
        layout.setColumnStretch(1, 1)
        layout.addWidget(label_env, 0, 0)
        layout.addWidget(comboBox_env, 0, 1)
        layout.addWidget(label_appID, 1, 0)
        layout.addWidget(lineEdit_appID, 1, 1)
        layout.addWidget(label_appSecret, 2, 0)
        layout.addWidget(lineEdit_appSecret, 2, 1)

        self.transsionEnv = comboBox_env
        self.transsionAppID = lineEdit_appID
        self.transsionAppSecret = lineEdit_appSecret
        containerDict = self._addToContainer(rootItemText, toolBoxText, text, layout)
        return {
            ComponentFlag.ComboBox: comboBox_env,
            ComponentFlag.LineEdit: lineEdit_appID,
            **containerDict
        }


class SettingsPage(Page):
    """
    """
    def __init__(self, parent = None):
        super().__init__(parent)

##############################################################################################################################