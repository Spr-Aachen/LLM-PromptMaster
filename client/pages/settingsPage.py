from typing import Type, Optional
from PyEasyUtils import setRichText
from PySide6.QtCore import Qt, QRect, QSize, SignalInstance
from PySide6.QtWidgets import *
from QEasyWidgets import QFunctions as QFunc
from QEasyWidgets.Common import FileDialogMode
from QEasyWidgets.Components import *

from .common import ComponentFlag, SubPage, Page
#from assets import *
from functions import *
from credentials import CredentialsStore
from usage import USAGE_RANGES, USAGE_RANGE_LABELS, formatCost, formatTokenCount, usageTotals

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
        refreshEvent: object = None,
    ):
        label = LabelBase()
        table = Table_APIKeys()
        button = MenuButton()
        self._setLabelText(label, text)
        table.setHorizontalHeaderLabels(headerLabels)
        table.setValue({source: credentials.apiKey(source) for source in sources})
        table.valueChanged.connect(lambda values: credentials.setApiKeys(values))
        actionEvents = {
            self.tr("清空"): lambda: table.setValue({source: "" for source in sources}),
        }
        if refreshEvent is not None:
            actionEvents = {self.tr("刷新模型"): lambda: refreshEvent(), **actionEvents}
        button.setMenu(
            actionEvents = actionEvents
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

    def addUsageFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
        refreshEvent: object = ...,
    ):
        label = LabelBase()
        self._setLabelText(label, text)

        grid = QGridLayout()
        grid.setSpacing(12)
        grid.setContentsMargins(0, 0, 0, 0)
        headerLabels = ["区间", "调用", "输入 tokens", "输出 tokens", "估算成本"]
        for column, header in enumerate(headerLabels):
            headerLabel = LabelBase()
            self._setLabelText(headerLabel, header, 9)
            grid.addWidget(headerLabel, 0, column)

        self.usageCells = {}
        for row, rangeName in enumerate(USAGE_RANGES, start = 1):
            rangeLabel = LabelBase()
            self._setLabelText(rangeLabel, USAGE_RANGE_LABELS.get(rangeName, rangeName), 9)
            grid.addWidget(rangeLabel, row, 0)
            for column, field in enumerate(("calls", "tokensIn", "tokensOut", "costUsd"), start = 1):
                cell = LabelBase()
                self._setLabelText(cell, "-", 9)
                grid.addWidget(cell, row, column)
                self.usageCells[(rangeName, field)] = cell

        self.usageHint = LabelBase()
        self._setLabelText(self.usageHint, "数据来自服务端 /api/usage", 9)
        grid.addWidget(self.usageHint, len(USAGE_RANGES) + 1, 0, 1, len(headerLabels))

        button = HollowButton()
        button.setText("刷新")
        button.clicked.connect(refreshEvent)

        layout = QGridLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label, 0, 0)
        layout.addWidget(button, 0, 1, Qt.AlignRight)
        layout.addLayout(grid, 1, 0, 1, 2)

        return self._addToContainer(rootItemText, toolBoxText, text, layout)

    def setUsage(self, usage: dict):
        if not hasattr(self, "usageCells"):
            return
        estimated = False
        unavailable = False
        for rangeName in USAGE_RANGES:
            summary = usage.get(rangeName)
            if not isinstance(summary, dict):
                unavailable = True
                totals = {}
            else:
                totals = usageTotals(summary)
            estimated = estimated or int(totals.get("estimatedCalls") or 0) > 0
            values = {
                "calls": "-" if not isinstance(summary, dict) else str(int(totals.get("calls") or 0)),
                "tokensIn": formatTokenCount(totals.get("tokensIn")),
                "tokensOut": formatTokenCount(totals.get("tokensOut")),
                "costUsd": formatCost(totals.get("costUsd")),
            }
            for field, value in values.items():
                self._setLabelText(self.usageCells[(rangeName, field)], value, 9)

        if unavailable:
            hint = "部分区间不可用, 请检查服务端"
        elif estimated:
            hint = "含估算调用 (provider 未上报 usage), 数字仅供参考"
        else:
            hint = "数据来自服务端 /api/usage"
        self._setLabelText(self.usageHint, hint, 9)


class SettingsPage(Page):
    """
    """
    def __init__(self, parent = None):
        super().__init__(parent)

##############################################################################################################################