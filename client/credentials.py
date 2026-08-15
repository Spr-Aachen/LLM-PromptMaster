# -*- coding: utf-8 -*-

import os
import yaml
from pathlib import Path
from typing import Iterable, Optional

##############################################################################################################################

CREDENTIALS_FILE_VERSION = 1

# 只使用 apiKey 的来源; transsion 使用 appID/appSecret
KEY_SOURCES = ("azure", "deepseek", "openai")

TRANSISION_SOURCE = "transsion"

DEFAULT_TRANSISION_ENVS = ("uat", "prod")

##############################################################################################################################

class CredentialsStore:
    """
    客户端本地凭据: 读写 <profileDir>/config/credentials.yaml
    服务端不保存密钥, 凭据只在请求时透传
    """
    def __init__(self,
        path: str,
        keySources: Iterable[str] = KEY_SOURCES,
        transsionEnvs: Iterable[str] = DEFAULT_TRANSISION_ENVS,
    ):
        self.path = Path(path)
        self.keySources = tuple(source for source in keySources if source)
        self.transsionEnvs = tuple(env for env in transsionEnvs if env)
        self._data = self._load()

    ######################################################################

    def _defaultData(self) -> dict:
        return {
            "version": CREDENTIALS_FILE_VERSION,
            "apiKeys": {source: "" for source in self.keySources},
            "transsion": {
                "env": self.transsionEnvs[0] if self.transsionEnvs else "",
                "appID": "",
                "appSecret": "",
            },
        }

    def _load(self) -> dict:
        data = self._defaultData()
        if not self.path.is_file():
            return data
        try:
            with open(self.path, "r", encoding = "utf-8") as file:
                raw = yaml.safe_load(file) or {}
        except (OSError, yaml.YAMLError):
            return data
        if not isinstance(raw, dict):
            return data
        apiKeys = raw.get("apiKeys")
        if isinstance(apiKeys, dict):
            for source, value in apiKeys.items():
                if isinstance(source, str):
                    data["apiKeys"][source] = "" if value is None else str(value)
        transsion = raw.get("transsion")
        if isinstance(transsion, dict):
            for key in ("env", "appID", "appSecret"):
                value = transsion.get(key)
                if value is not None:
                    data["transsion"][key] = str(value)
        if self.transsionEnvs and data["transsion"].get("env") not in self.transsionEnvs:
            data["transsion"]["env"] = self.transsionEnvs[0]
        return data

    def save(self):
        """
        原子写入并尽量收紧文件权限
        """
        self.path.parent.mkdir(parents = True, exist_ok = True)
        tempPath = self.path.with_name(self.path.name + ".tmp")
        with open(tempPath, "w", encoding = "utf-8") as file:
            yaml.safe_dump(
                self._data,
                file,
                allow_unicode = True,
                sort_keys = False,
                default_flow_style = False,
            )
        os.replace(tempPath, self.path)
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass

    ######################################################################

    def apiKey(self, source: str) -> str:
        return self._data["apiKeys"].get(source, "")

    def setApiKeys(self, values: dict):
        if not isinstance(values, dict):
            return
        changed = False
        for source in self.keySources:
            if source not in values:
                continue
            value = "" if values[source] is None else str(values[source])
            if self._data["apiKeys"].get(source, "") != value:
                self._data["apiKeys"][source] = value
                changed = True
        if changed:
            self.save()

    ######################################################################

    def transsion(self) -> dict:
        return dict(self._data["transsion"])

    def updateTranssion(self, appID: Optional[str] = None, appSecret: Optional[str] = None, env: Optional[str] = None):
        changed = False
        for key, value in (("appID", appID), ("appSecret", appSecret), ("env", env)):
            if value is None:
                continue
            value = str(value)
            if self._data["transsion"].get(key) != value:
                self._data["transsion"][key] = value
                changed = True
        if changed:
            self.save()

    ######################################################################

    def envFor(self, source: str) -> Optional[str]:
        if source == TRANSISION_SOURCE:
            return self._data["transsion"].get("env", "").strip() or None
        return None

    def requestCredentials(self, source: str) -> dict:
        if source == TRANSISION_SOURCE:
            transsion = self._data["transsion"]
            return {
                "appID": transsion.get("appID", "").strip() or None,
                "appSecret": transsion.get("appSecret", "").strip() or None,
            }
        return {"apiKey": self.apiKey(source).strip() or None}

    def catalogCredentials(self) -> dict:
        payload = {}
        for source in self.keySources:
            apiKey = self.apiKey(source).strip()
            if apiKey:
                payload[source] = {"apiKey": apiKey}
        transsion = self._data["transsion"]
        appID = transsion.get("appID", "").strip()
        appSecret = transsion.get("appSecret", "").strip()
        if appID and appSecret:
            payload[TRANSISION_SOURCE] = {
                "appID": appID,
                "appSecret": appSecret,
                "env": transsion.get("env", "").strip() or None,
            }
        return payload

##############################################################################################################################