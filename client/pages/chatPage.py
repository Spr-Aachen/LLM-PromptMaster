from typing import Type, Optional
from PyEasyUtils import setRichText
from PySide6.QtCore import Qt, QRect, QSize
from PySide6.QtCore import QCoreApplication as QCA
from PySide6.QtGui import QIcon, QFont
from PySide6.QtWidgets import *
from QEasyWidgets import QFunctions as QFunc
from QEasyWidgets import IconBase, Status
from QEasyWidgets.Common import FileDialogMode
from QEasyWidgets.Components import *
from QEasyWidgets import QTasks

from .common import SubPage, Page
#from assets import *
from functions import *
from usage import formatTokenCount

##############################################################################################################################

class SubChatPage(SubPage):
    """
    """
    def __init__(self, parent = None, paramsManager: ParamsManager = ...):
        super().__init__(parent)

        self.paramsManager = paramsManager

        self.assistantSources = set()

        layout = self.cleanLayout()
        layout.addWidget(self.contentWidget, 0, 0)

    def _addRoleSettingFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
    ):
        # Role&AssistantID
        self.stackedWidget_roleOrAssistant = QStackedWidget()
        # role
        page1 = QWidget()
        label_role = LabelBase()
        label_role.setText("角色")
        self.display_role = LabelBase()
        self.display_role.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))
        self.button_manageRole = HollowButton()
        self.button_manageRole.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed))
        self.button_manageRole.setIcon(IconBase.Ellipsis)
        self.button_manageRole.setToolTip("管理角色")
        self.checkbox_testMode = CheckBoxBase()
        self.checkbox_testMode.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))
        self.checkbox_testMode.setText('测试模式')
        layout_role = QHBoxLayout()
        layout_role.setSpacing(12)
        layout_role.addWidget(label_role)
        layout_role.addWidget(self.display_role)
        layout_role.addWidget(self.button_manageRole)
        layout_role.addWidget(self.checkbox_testMode)
        page1Layout = QHBoxLayout(page1)
        page1Layout.setSpacing(21)
        page1Layout.setContentsMargins(0, 0, 0, 0)
        page1Layout.addLayout(layout_role)
        # assistantID
        page2 = QWidget()
        layout_assistantID = QHBoxLayout()
        layout_assistantID.setSpacing(12)
        label_assistantID = LabelBase()
        label_assistantID.setText("助手ID")
        label_assistantID.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed))
        layout_assistantID.addWidget(label_assistantID)
        self.lineEdit_assistantID = LineEditBase()
        layout_assistantID.addWidget(self.lineEdit_assistantID)
        page2Layout = QHBoxLayout(page2)
        page2Layout.setSpacing(21)
        page2Layout.setContentsMargins(0, 0, 0, 0)
        page2Layout.addLayout(layout_assistantID)
        # merge
        self.stackedWidget_roleOrAssistant.addWidget(page1)
        self.stackedWidget_roleOrAssistant.addWidget(page2)

        # Mode
        layout_mode = QHBoxLayout()
        layout_mode.setSpacing(12)
        label_mode = LabelBase()
        label_mode.setText("调用方式")
        layout_mode.addWidget(label_mode)
        self.comboBox_mode = ComboBoxBase()
        self.comboBox_mode.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))
        layout_mode.addWidget(self.comboBox_mode)

        # Merge
        layout = QGridLayout()
        layout.addLayout(layout_mode, 0, 0)
        layout.addWidget(self.stackedWidget_roleOrAssistant, 0, 1)

        self._addToContainer(rootItemText, toolBoxText, text, layout, QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))

    def setRoleSettingFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
        manageRoleEvent: object = ...,
        assistantSources: tuple = (),
        assistantIDSection: str = ..., assistantIDOption: str = ..., assistantIDDefaultValue: str = ..., placeholderText: str = "",
        modeSection: str = ..., modeOption: str = ..., modeDefaultValue: str = ...,
    ):
        self._addRoleSettingFrame(rootItemText, toolBoxText, text)
        # role
        self.button_manageRole.clicked.connect(manageRoleEvent)
        # assistantID
        self.paramsManager.setParam(self.lineEdit_assistantID, assistantIDSection, assistantIDOption, assistantIDDefaultValue, True, placeholderText)
        # mode
        self.assistantSources = set(assistantSources)
        self._updateAvailableModes()
        self.paramsManager.setParam(self.comboBox_mode, modeSection, modeOption, modeDefaultValue)
        self._updateAvailableModes()
        self.comboBox_mode.currentIndexChanged.connect(self._updateRoleOrAssistantPage)
        self._updateRoleOrAssistantPage()

    def currentSourceName(self) -> Optional[str]:
        if not hasattr(self, "comboBox_source"):
            return None
        return self.comboBox_source.currentData() or self.comboBox_source.currentText() or None

    def currentModelName(self) -> Optional[str]:
        if not hasattr(self, "comboBox_model"):
            return None
        return self.comboBox_model.currentData() or self.comboBox_model.currentText() or None

    def currentMode(self) -> str:
        return (self.comboBox_mode.currentData() or 'chat') if hasattr(self, "comboBox_mode") else 'chat'

    def _updateAvailableModes(self, source: Optional[str] = None):
        if not hasattr(self, "comboBox_mode") or not hasattr(self, "comboBox_source"):
            return
        source = self.currentSourceName() if source is None else source
        currentMode = self.comboBox_mode.currentData() or 'chat'
        supportsAssistant = source in self.assistantSources
        self.comboBox_mode.blockSignals(True)
        self.comboBox_mode.clear()
        self.comboBox_mode.addItem("对话模型", "chat")
        self.comboBox_mode.addItem("助手", "assistant")
        assistantItem = self.comboBox_mode.model().item(1)
        assistantItem.setEnabled(False) if assistantItem is not None and not supportsAssistant else None
        self.comboBox_mode.setCurrentIndex(-1)
        self.comboBox_mode.blockSignals(False)
        index = self.comboBox_mode.findData(currentMode) if supportsAssistant else 0
        self.comboBox_mode.setCurrentIndex(index if index >= 0 else 0)
        self._updateRoleOrAssistantPage()

    def _updateRoleOrAssistantPage(self):
        if hasattr(self, "comboBox_mode"):
            self.stackedWidget_roleOrAssistant.setCurrentIndex(0 if self.currentMode() == 'chat' else 1)
            self._updateModelEnabled()

    def _updateModelEnabled(self, blocked: bool = False):
        if hasattr(self, "comboBox_model"):
            self.comboBox_model.setDisabled(blocked or self.currentMode() != 'chat')

    def _addModelSettingFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
    ):
        # Model
        layout_model = QHBoxLayout()
        layout_model.setSpacing(12)
        label_model = LabelBase()
        label_model.setText("模型")
        layout_model.addWidget(label_model)
        self.comboBox_model = ComboBoxBase()
        self.comboBox_model.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))
        layout_model.addWidget(self.comboBox_model)

        # Source
        layout_source = QHBoxLayout()
        layout_source.setSpacing(12)
        label_source = LabelBase()
        label_source.setText("来源")
        layout_source.addWidget(label_source)
        self.comboBox_source = ComboBoxBase()
        self.comboBox_source.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))
        layout_source.addWidget(self.comboBox_source)

        # Merge
        layout = QGridLayout()
        layout.addLayout(layout_source, 0, 0)
        layout.addLayout(layout_model, 0, 1)

        self._addToContainer(rootItemText, toolBoxText, text, layout, QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed))

    def setModelSettingFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
        catalog: dict = ...,
        modelSection: str = ..., modelOption: str = ..., modelDefaultValue: str = ...,
        sourceSection: str = ..., sourceOption: str = ..., sourceDefaultValue: str = ...,
    ):
        self._addModelSettingFrame(rootItemText, toolBoxText, text)

        self.comboBox_source.currentIndexChanged.connect(lambda index: self._onSourceChanged())
        providers = self._applyCatalog(catalog)
        self._populateSources(providers)
        self.paramsManager.setParam(self.comboBox_source, sourceSection, sourceOption, sourceDefaultValue)
        self._populateModels()
        self.paramsManager.setParam(self.comboBox_model, modelSection, modelOption, modelDefaultValue)

    def updateCatalog(self, catalog: dict):
        """
        用新目录刷新下拉, 保留当前来源与模型选择
        """
        if not hasattr(self, "comboBox_source"):
            return
        source = self.currentSourceName()
        model = self.currentModelName()
        providers = self._applyCatalog(catalog)
        self._populateSources(providers, preferred = source)
        self._populateModels(preferredModel = model)
        self._updateAvailableModes()

    def _applyCatalog(self, catalog: dict) -> list:
        providers = [entry for entry in (catalog.get("providers") or []) if isinstance(entry, dict) and entry.get("id")]
        self.providerLabels = {entry["id"]: entry.get("label") or entry["id"] for entry in providers}
        self.modelEntries = self._groupModelEntries(catalog)
        self.discovery = catalog.get("discovery") or {}
        return providers

    def _populateSources(self, providers: list, preferred: Optional[str] = None):
        current = self.currentSourceName() if preferred is None else preferred
        self.comboBox_source.blockSignals(True)
        self.comboBox_source.clear()
        for entry in providers:
            self.comboBox_source.addItem(entry.get("label") or entry["id"], entry["id"])
            self.comboBox_source.setItemData(
                self.comboBox_source.count() - 1,
                self._providerTooltip(entry),
                Qt.ToolTipRole,
            )
        index = self.comboBox_source.findData(current) if current else -1
        self.comboBox_source.setCurrentIndex(index if index >= 0 else (0 if self.comboBox_source.count() > 0 else -1))
        self.comboBox_source.blockSignals(False)

    @staticmethod
    def _groupModelEntries(catalog: dict) -> dict:
        grouped = {}
        for entry in catalog.get("models") or []:
            if not isinstance(entry, dict) or not entry.get("id"):
                continue
            if entry.get("kind", "chat") != "chat" or entry.get("embedding") or not entry.get("stream", True):
                continue
            grouped.setdefault(entry.get("provider"), []).append(entry)
        return grouped

    @staticmethod
    def _discoveryText(status: dict) -> str:
        state = status.get("status")
        count = status.get("modelCount") or 0
        if state == "ok":
            return f"已获取 {count} 个"
        if state == "stale":
            return f"获取失败, 使用上次结果 ({count} 个)"
        if state == "error":
            return "获取失败: " + str(status.get("error") or "未知错误")
        if state == "skipped":
            return "未触发 (缺少网关或 Key)"
        if state == "disabled":
            return "已关闭"
        return str(state or "-")

    def _providerTooltip(self, entry: dict) -> str:
        lines = [f"{entry.get('label') or entry.get('id')} ({entry.get('id')})"]
        lines.append("网关已配置" if entry.get("configured") else "网关未配置, 请在服务端 providers.yaml 中补全")
        lines.append("客户端 Key 已填写" if entry.get("credentialed") else "客户端 Key 未填写, 请在设置页填写")
        if entry.get("envs"):
            lines.append("环境: " + ", ".join(str(env) for env in entry["envs"]))
        status = (getattr(self, "discovery", {}) or {}).get(entry.get("id"))
        if status:
            lines.append("模型发现: " + self._discoveryText(status))
        return "\n".join(lines)

    def _emptyModelHint(self, source: Optional[str]) -> str:
        status = (getattr(self, "discovery", {}) or {}).get(source) or {}
        state = status.get("status")
        if state == "ok":
            return "来源未返回任何模型"
        if state in ("error", "stale", "skipped"):
            return f"未获取到模型: {status.get('error') or '请检查 Key'}"
        return "未获取到模型, 请在设置页填写 Key 后刷新"

    def _modelDisplayText(self, entry: dict) -> str:
        text = str(entry.get("label") or entry.get("id"))
        if entry.get("contextWindow"):
            text += f" · {formatTokenCount(entry['contextWindow'])}"
        if entry.get("vision"):
            text += " · vision"
        return text

    def _modelTooltip(self, entry: dict) -> str:
        provider = self.providerLabels.get(entry.get("provider"), entry.get("provider") or "-")
        lines = [f"{provider} / {entry.get('id')}"]
        for label, value in (("上下文", entry.get("contextWindow")), ("最大输出", entry.get("maxOutput"))):
            lines.append(f"{label}: {int(value):,}" if value else f"{label}: -")
        capabilities = ["流式"]
        if entry.get("vision"):
            capabilities.append("视觉")
        if entry.get("embedding"):
            capabilities.append("Embedding")
        lines.append("能力: " + ", ".join(capabilities))
        pricing = entry.get("pricing") if isinstance(entry.get("pricing"), dict) else None
        if pricing:
            lines.append(f"价格: ${pricing.get('input', '-')} / 1M 输入 · ${pricing.get('output', '-')} / 1M 输出")
        else:
            lines.append("价格: 未知")
        sourceLabels = {"static": "providers.yaml", "discovered": "provider /models"}
        if entry.get("source"):
            lines.append(f"来源: {sourceLabels.get(entry['source'], entry['source'])}")
        return "\n".join(lines)

    def _onSourceChanged(self):
        self._populateModels()
        self._updateAvailableModes()

    def _populateModels(self, source: Optional[str] = None, preferredModel: Optional[str] = None):
        if not hasattr(self, "comboBox_model"):
            return
        source = self.currentSourceName() if source is None else source
        entries = self.modelEntries.get(source, [])
        self.comboBox_model.blockSignals(True)
        self.comboBox_model.clear()
        for entry in entries:
            self.comboBox_model.addItem(self._modelDisplayText(entry), entry.get("id"))
            self.comboBox_model.setItemData(
                self.comboBox_model.count() - 1,
                self._modelTooltip(entry),
                Qt.ToolTipRole,
            )
        if entries:
            index = self.comboBox_model.findData(preferredModel) if preferredModel else -1
            self.comboBox_model.setCurrentIndex(index if index >= 0 else 0)
            self.comboBox_model.setPlaceholderText("")
            self.comboBox_model.setToolTip("")
        else:
            hint = self._emptyModelHint(source)
            self.comboBox_model.setCurrentIndex(-1)
            self.comboBox_model.setPlaceholderText(hint)
            self.comboBox_model.setToolTip(hint)
        self.comboBox_model.blockSignals(False)

    def _addChatFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
    ):
        # List
        self.listWidget_history = ListBase()
        self.button_createConversation = HollowButton()
        self.button_createConversation.setText('创建对话')
        # 
        listLayout = QGridLayout()
        listLayout.setSpacing(12)
        listLayout.setContentsMargins(12, 0, 12, 12)
        listLayout.addWidget(self.listWidget_history, 0, 0, 1, 1)
        listLayout.addWidget(self.button_createConversation, 1, 0, 1, 1)

        # Browser
        self.messageBrowser = ChatWidgetBase()
        self.messageBrowser.setMinimumSize(QSize(0, 123))
        self.messageBrowser.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding))
        self.inputEdit = TextEditBase()
        splitter = QSplitter()
        splitter.setStyleSheet("""
            QSplitter {
                background: transparent;
                border: none;
            }
            QSplitter::handle {
                background: transparent;
                border: none;
            }
        """)
        splitter.setOrientation(Qt.Orientation.Vertical)
        splitter.setHandleWidth(6)
        splitter.addWidget(self.messageBrowser)
        splitter.addWidget(self.inputEdit)
        splitter.setStretchFactor(0, 1) # 多余高度给聊天区
        splitter.setStretchFactor(1, 0) # 输入框保持自身高度 (仍可拖动调整)
        # 
        self.button_send = HollowButton()
        self.button_send.setText('发送')
        self.button_stop = HollowButton()
        self.button_stop.setText('停止')
        self.stackedWidgetPage_send = QWidget()
        stackedWidgetPage_send_layout = QGridLayout(self.stackedWidgetPage_send)
        stackedWidgetPage_send_layout.setHorizontalSpacing(12)
        stackedWidgetPage_send_layout.setVerticalSpacing(0)
        stackedWidgetPage_send_layout.setContentsMargins(0, 0, 0, 0)
        stackedWidgetPage_send_layout.addWidget(self.button_send, 0, 0, 1, 1)
        stackedWidgetPage_send_layout.addWidget(self.button_send, 0, 1, 1, 1)
        self.stackedWidgetPage_stop = QWidget()
        stackedWidgetPage_stop_layout = QGridLayout(self.stackedWidgetPage_stop)
        stackedWidgetPage_stop_layout.setSpacing(0)
        stackedWidgetPage_stop_layout.setContentsMargins(0, 0, 0, 0)
        stackedWidgetPage_stop_layout.addWidget(self.button_stop, 0, 0, 1, 1)
        self.stackedWidget_sendAndStop = QStackedWidget()
        self.stackedWidget_sendAndStop.setSizePolicy(QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed))
        self.stackedWidget_sendAndStop.addWidget(self.stackedWidgetPage_send)
        self.stackedWidget_sendAndStop.addWidget(self.stackedWidgetPage_stop)
        # 
        browserLayout = QGridLayout()
        browserLayout.setSpacing(12)
        browserLayout.setContentsMargins(12, 0, 12, 12)
        browserLayout.addWidget(splitter, 0, 0, 1, 1)
        browserLayout.addWidget(self.stackedWidget_sendAndStop, 1, 0, 1, 1)

        # Merge
        layout = QHBoxLayout()
        layout.addLayout(listLayout, 0)
        layout.addLayout(browserLayout, 1)

        self._addToContainer(rootItemText, toolBoxText, text, layout, QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding))

    def setChatFrame(self,
        rootItemText: Optional[str] = None, toolBoxText: Optional[str] = None, text: str = ...,
        listItemClickedEvent: object = ..., contextMenuActions: dict = ..., createConversationEvent: object = ...,
        inputEditTextChangedEvent: object = ..., inputEditKeyEnterPressedEvent: object = ... , inputEditPlaceholderText: str = ...,
        sendEvent: object = ..., stopEvent: object = ...,
    ):
        self._addChatFrame(rootItemText, toolBoxText, text)

        self.listWidget_history.itemClicked.connect(listItemClickedEvent)
        self.listWidget_history.setContextMenu(contextMenuActions)
        self.button_createConversation.clicked.connect(createConversationEvent)

        self.inputEdit.textChanged.connect(inputEditTextChangedEvent)
        self.inputEdit.keyEnterPressed.connect(inputEditKeyEnterPressedEvent)
        self.inputEdit.setPlaceholderText(inputEditPlaceholderText)
        self.button_send.clicked.connect(sendEvent)
        self.button_stop.clicked.connect(stopEvent)

    def blockInput(self, block: bool):
        self.comboBox_mode.setDisabled(block)
        self.comboBox_source.setDisabled(block)
        self._updateModelEnabled(block)
        self.button_manageRole.setDisabled(block)
        self.listWidget_history.setDisabled(block)
        self.button_createConversation.setDisabled(block)
        self.button_send.setDisabled(block)
        self.inputEdit.blockKeyEnter(block)


class ChatPage(Page):
    """
    """
    def __init__(self, parent = None):
        super().__init__(parent)

##############################################################################################################################