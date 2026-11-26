---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "設定示範組態"
parent: Configuration
nav_order: 10
---

# 設定安全性示範組態

示範組態會使用示範憑證與預設設定來設定 Security 外掛程式，讓您可以測試安全性功能。示範組態包含安全性相關元件的設定，例如內部使用者、角色、角色對應、稽核組態、基本驗證、租用戶與允許清單。示範憑證與設定並不安全，因此請勿在生產環境中使用示範組態。如需為生產環境設定安全性的資訊，請參閱 [安全性組態]({{site.url}}{{site.baseurl}}/security/configuration/)。

示範組態工具會執行下列工作：

1. 設定安全性設定，然後將其載入安全性索引。
2. 產生示範憑證。
3. 將安全性相關設定新增至 `opensearch.yml` 檔案。

## 管理員密碼需求

自 OpenSearch 2.12 起，示範組態需要自訂管理員密碼，您需在 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 環境變數中提供此密碼。密碼必須符合下列所有需求：

- 包含 8 到 100 個字元。
- 至少包含一個大寫字母、一個小寫字母、一個數字與一個特殊字元。
- 從 [`zxcvbn`](https://github.com/dropbox/zxcvbn) 密碼強度評估工具獲得 `strong` 或更高的評等。
- 不得與使用者名稱 `admin` 相似。

`zxcvbn` 評等會衡量熵，因此密碼即使符合每一項字元需求，仍可能被拒絕。常見單字、日期、`1234` 或 `qwerty` 這類序列，以及以 `3` 取代 `E` 這類可預測的字元替換，都會降低評等，而長度與不可預測性則會提高評等。若要在使用密碼前檢查其評等，請使用 [`zxcvbn` 示範](https://lowe.github.io/tryzxcvbn)。

若密碼不符合這些需求，安裝會失敗，OpenSearch 會在記錄檔中報告未符合的需求。

這些需求內建於示範組態安裝程式，無法變更。`opensearch.yml` 中的 [密碼設定]({{site.url}}{{site.baseurl}}/security/configuration/yaml/#password-settings) 僅適用於透過 REST API 或 OpenSearch Dashboards 建立的密碼。
{: .note}

若要在安裝後變更管理員密碼，以及概覽叢集中的其他密碼，請參閱 [管理密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/)。

## 安裝示範組態

示範組態會在每個受支援的 OpenSearch 發行版本的設定程序中自動呼叫。以下是各發行版本的說明。

安裝示範組態時必須提供自訂管理員密碼。若未提供，叢集將無法啟動。既有叢集不受影響，因為它們已設定 `opensearch.yml`，因此安裝工具不會執行。
{: .note}

### Docker

請使用下列步驟，透過 Docker 設定 Security 外掛程式：

1. 下載 [`docker-compose.yml`](https://opensearch.org/downloads.html)。
2. 執行下列命令：

```bash
docker compose up
```
{% include copy.html %}

若要在使用 Docker 時停用 Security 外掛程式，請在 `docker-compose.yml` 檔案中將 `DISABLE_SECURITY_PLUGIN` 環境變數設為 `true`。不建議停用 Security 外掛程式。如需詳細資訊，請參閱 GitHub 上的 [Docker 映像發行版本 README](https://github.com/opensearch-project/opensearch-build/tree/main/docker/release#disable-security-plugin-security-dashboards-plugin-security-demo-configurations-and-related-configurations)。

### 設定自訂管理員密碼
您必須在安裝前設定初始管理員密碼。若要設定管理員密碼，請採取下列步驟：

1. 下載下列範例 [`docker-compose.yml`](https://github.com/opensearch-project/documentation-website/blob/{{site.opensearch_major_minor_version}}/assets/examples/docker-compose.yml) 檔案。
2. 建立 `.env` 檔案。
3. 新增變數 `OPENSEARCH_INITIAL_ADMIN_PASSWORD`，並將其設為符合 [管理員密碼需求](#admin-password-requirements) 的密碼。
4. 確認 Docker 正在您的本機上執行。
5. 在同時包含 `docker-compose.yml` 檔案與 `.env` 檔案的檔案目錄中執行 `docker compose up`。

<!-- vale off -->
### TAR（Linux）與 macOS

針對 Linux 上的 TAR 發行版本，請從 OpenSearch 的 [下載與入門](https://opensearch.org/downloads.html) 頁面下載 Linux 設定檔案。
<!-- vale on --> 請使用下列命令，在安裝前設定自訂管理員密碼：

```bash
export OPENSEARCH_INITIAL_ADMIN_PASSWORD=<custom-admin-password>
```
{% include copy.html %}

然後使用下列命令執行示範組態：

```bash
./opensearch-tar-install.sh
```
{% include copy.html %}

### Windows

針對 Windows 上的 ZIP 發行版本，請下載並解壓縮設定檔案，然後在安裝前設定自訂管理員密碼。

在命令提示字元中，使用下列命令：

```bat
set OPENSEARCH_INITIAL_ADMIN_PASSWORD=<custom-admin-password>
```
{% include copy.html %}

在 PowerShell 中，使用下列命令：

```powershell
$env:OPENSEARCH_INITIAL_ADMIN_PASSWORD="<custom-admin-password>"
```
{% include copy.html %}

然後執行下列命令：

```powershell
.\opensearch-windows-install.bat
```
{% include copy.html %}

### Helm

針對 Helm 套件（chart），示範組態會在安裝 OpenSearch 時自動安裝。請依照 [管理員密碼需求](#admin-password-requirements)，在 `values.yaml` 的 `extraEnvs` 區段中設定管理員密碼：

```yaml
extraEnvs:
  - name: OPENSEARCH_INITIAL_ADMIN_PASSWORD
    value: <custom-admin-password>
```

### RPM

針對 RPM 套件，請執行下列命令以安裝 OpenSearch、設定自訂管理員密碼，並設定示範組態：

```bash
sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<custom-admin-password> yum install opensearch-{{site.opensearch_version}}-linux-x64.rpm
```
{% include copy.html %}

### DEB

針對 DEB 套件，請執行下列命令以安裝 OpenSearch、設定自訂管理員密碼，並設定示範組態：

```bash
sudo env OPENSEARCH_INITIAL_ADMIN_PASSWORD=<custom-admin-password> dpkg -i opensearch-{{site.opensearch_version}}-linux-arm64.deb
```
{% include copy.html %}

## 本機發行版本

若您正在建置本機發行版本，請參閱 [DEVELOPER_GUIDE.md](https://github.com/opensearch-project/security/blob/main/docs/DEVELOPER_GUIDE.md)，以取得為 Security 外掛程式建置本機二進位檔的說明。

請確認您在安裝前設定符合 [管理員密碼需求](#admin-password-requirements) 的管理員密碼。
