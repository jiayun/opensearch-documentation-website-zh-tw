---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: RPM
parent: Installing OpenSearch Dashboards
nav_order: 25
redirect_from: 
  - /dashboards/install/rpm/
---

{% comment %}
The following liquid syntax declares a variable, major_version_mask, which is transformed into "N.x" where "N" is the major version number. This is required for proper versioning references to the Yum repo.
{% endcomment %}
{% assign version_parts = site.opensearch_major_minor_version | split: "." %}
{% assign major_version_mask = version_parts[0] | append: ".x" %}

# 使用 RPM 安裝 OpenSearch Dashboards

您可以使用 RPM 套件管理員 (RPM Package Manager，RPM)，在以 RPM 為基礎的 Linux 發行版（例如 Red Hat Enterprise Linux、Amazon Linux、Alma Linux 和 Rocky Linux）上安裝 OpenSearch Dashboards。請安裝您從 OpenSearch 下載頁面或 OpenSearch Dashboards YUM 儲存庫下載的套件。套件管理員會設定安裝路徑及組態檔案的位置，並建立由 `systemd` 管理的 `opensearch-dashboards` 服務。

## 先決條件

安裝 OpenSearch。如需詳細資訊，請參閱[使用 RPM 安裝 OpenSearch]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/rpm/)。

## 從套件安裝 OpenSearch Dashboards

1. 直接從 [OpenSearch 下載頁面](https://opensearch.org/downloads.html){:target='\_blank'}下載所需版本的 RPM 套件。RPM 套件同時提供 **x64** 和 **arm64** 架構版本。
1. 匯入公開 GPG 金鑰。此金鑰用於驗證您的 OpenSearch 執行個體已經過簽署。
    ```bash
    sudo rpm --import https://artifacts.opensearch.org/publickeys/opensearch-release.pgp
    ```
    {% include copy.html %}

1. 您可以在命令列介面 (CLI) 中使用 `rpm` 或 `yum` 安裝套件。

    **x64**

    使用 yum 安裝 x64 套件：
    ```bash
    sudo yum install opensearch-dashboards-{{site.opensearch_dashboards_version}}-linux-x64.rpm
    ```
    {% include copy.html %}

    使用 rpm 安裝 x64 套件：
    ```bash
    sudo rpm -ivh opensearch-dashboards-{{site.opensearch_dashboards_version}}-linux-x64.rpm
    ```
    {% include copy.html %}

    **arm64**

    使用 yum 安裝 arm64 套件：
    ```bash
    sudo yum install opensearch-dashboards-{{site.opensearch_dashboards_version}}-linux-arm64.rpm
    ```
    {% include copy.html %}

    使用 rpm 安裝 arm64 套件：
    ```bash
    sudo rpm -ivh opensearch-dashboards-{{site.opensearch_dashboards_version}}-linux-arm64.rpm
    ```
    {% include copy.html %}

    若是全新安裝 OpenSearch Dashboards 3.7 及更新版本，您可以在安裝命令前加上 `DISABLE_SECURITY_DASHBOARDS_PLUGIN=true` 環境變數並搭配 `env` 關鍵字，以停用 Security Dashboards 外掛程式：
    ```bash
    sudo env DISABLE_SECURITY_DASHBOARDS_PLUGIN=true rpm -ivh opensearch-dashboards-{{site.opensearch_dashboards_version}}-linux-x64.rpm
    ```
    {% include copy.html %}

1. 安裝成功後，將 OpenSearch Dashboards 啟用為服務：
    ```bash
    sudo systemctl enable opensearch-dashboards
    ```
    {% include copy.html %}

1. 啟動 OpenSearch Dashboards：
    ```bash
    sudo systemctl start opensearch-dashboards
    ```
    {% include copy.html %}

1. 確認 OpenSearch Dashboards 已正確啟動：
    ```bash
    sudo systemctl status opensearch-dashboards
    ```
    {% include copy.html %}

1. 在網頁瀏覽器中前往 `http://localhost:5601`，並使用您安裝 OpenSearch 時設定的[自訂管理員密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/#setting-the-initial-admin-password)，以 `admin` 使用者身分登入。如果 OpenSearch Dashboards 在遠端主機上執行，請將 `localhost` 替換為該主機的 IP 位址或 DNS 名稱。如需詳細資訊，請參閱[存取 OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/install-and-configure/install-dashboards/index/#accessing-opensearch-dashboards)。

## 從本機 YUM 儲存庫安裝 OpenSearch Dashboards

YUM 是 Red Hat 系列作業系統的主要套件管理工具，可讓您從 YUM 儲存庫程式庫下載並安裝 RPM 套件。 

1. 為 OpenSearch Dashboards 建立本機儲存庫檔案：
   ```bash
   sudo curl -SL https://artifacts.opensearch.org/releases/bundle/opensearch-dashboards/{{major_version_mask}}/opensearch-dashboards-{{major_version_mask}}.repo -o /etc/yum.repos.d/opensearch-dashboards-{{major_version_mask}}.repo
   ```
   {% include copy.html %}

1. 確認儲存庫已成功建立：
    ```bash
    sudo yum repolist
    ```
    {% include copy.html %}

1. 清除 YUM 快取，以確保安裝順利進行：
   ```bash
   sudo yum clean all
   ```
   {% include copy.html %}

1. 下載儲存庫檔案後，列出 OpenSearch-Dashboards 的所有可用版本：
   ```bash
   sudo yum list opensearch-dashboards --showduplicates
   ```
   {% include copy.html %}

1. 選擇您要安裝的 OpenSearch Dashboards 版本：
   - 除非另有指定，否則會安裝 OpenSearch 的最高次要版本：
   ```bash
   sudo yum install opensearch-dashboards
   ```
   {% include copy.html %}

   - 若要安裝特定版本的 OpenSearch Dashboards：
   ```bash
   sudo yum install 'opensearch-dashboards-{{site.opensearch_dashboards_version}}'
   ```
   {% include copy.html %}

1. YUM 第一次下載儲存庫中繼資料時（例如在您列出可用版本時），以及在安裝期間，YUM 會提示您匯入 GPG 金鑰並顯示金鑰指紋。請確認資訊與下列內容相符：
   ```text
   Fingerprint: A8B2 D9E0 4CD5 1FEF 6AA2 DB53 BA81 D999 8119 1457
   ```

    - 如果正確，請輸入 `yes` 或 `y`。OpenSearch 安裝將會繼續進行。
1. 啟動 OpenSearch Dashboards：
    ```bash
    sudo systemctl start opensearch-dashboards
    ```
    {% include copy.html %}

1. 在網頁瀏覽器中前往 `http://localhost:5601`，並使用您安裝 OpenSearch 時設定的[自訂管理員密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/#setting-the-initial-admin-password)，以 `admin` 使用者身分登入。如果 OpenSearch Dashboards 在遠端主機上執行，請將 `localhost` 替換為該主機的 IP 位址或 DNS 名稱。如需詳細資訊，請參閱[存取 OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/install-and-configure/install-dashboards/index/#accessing-opensearch-dashboards)。

## 升級至較新版本

使用 RPM 或 YUM 安裝的 OpenSearch Dashboards 執行個體可以輕鬆升級至較新版本。我們建議使用 YUM，但您也可以選擇 RPM。


### 使用 RPM 手動升級

直接從 [OpenSearch Project 下載頁面](https://opensearch.org/downloads.html){:target='\_blank'}下載所需升級版本的 RPM 套件。

前往包含該發行版本的目錄，並執行下列命令：

```bash
sudo rpm -Uvh opensearch-dashboards-{{site.opensearch_dashboards_version}}-linux-x64.rpm
```
{% include copy.html %}

### 使用 YUM 升級

若要使用 YUM 升級至最新版本的 OpenSearch Dashboards，請執行下列命令：

```bash
sudo yum update opensearch-dashboards
```
{% include copy.html %}

您也可以提供版本號碼，以升級至特定的 OpenSearch Dashboards 版本：
 
 ```bash
 sudo yum update opensearch-dashboards-<version-number>
 ```
 {% include copy.html %}

### 套件升級後自動重新啟動服務

OpenSearch Dashboards RPM 套件不支援在套件升級後自動重新啟動服務。升級會停止 OpenSearch Dashboards，因此請在升級完成後啟動服務：

```bash
sudo systemctl start opensearch-dashboards
```
{% include copy.html %}

## 相關文件

- [為生產環境準備 OpenSearch Dashboards]({{site.url}}{{site.baseurl}}/install-and-configure/install-dashboards/index/#preparing-opensearch-dashboards-for-production)
