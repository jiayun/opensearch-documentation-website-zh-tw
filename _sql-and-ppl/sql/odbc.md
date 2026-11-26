---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "ODBC 驅動程式"
parent: SQL
nav_order: 72
redirect_from:
  - /search-plugins/sql/odbc/
  - /search-plugins/sql/sql/odbc/
---

# ODBC 驅動程式

Open Database Connectivity (ODBC) 驅動程式是適用於 Windows、macOS 與 Linux 的唯讀驅動程式，可讓您將商業智慧 (BI) 與資料視覺化應用程式（例如 [Microsoft Excel](https://github.com/opensearch-project/sql-odbc/blob/main/docs/user/microsoft_excel_support.md) 與 [Microsoft Power BI](https://github.com/opensearch-project/sql-odbc/blob/main/bi-connectors/PowerBIConnector/README.md)）連線至 SQL 外掛程式。

如需下載與使用驅動程式的資訊，請參閱 [GitHub 上的 `sql-odbc` 儲存庫](https://github.com/opensearch-project/sql-odbc)。

## ODBC 相容性

ODBC 驅動程式與 ODBC 3.51 版相容。

## 支援的作業系統版本

支援下列作業系統。

作業系統 | 版本
:--- | :---
Windows | Windows 10, Windows 11
macOS | Mojave 10.14.6, Catalina 10.15.4, Big Sur 11.6.7, Monterey 12.4
Linux | 使用 unixODBC 的 x86_64 發行版本（從原始碼建置；已於使用 unixODBC 2.3.12 的 Ubuntu 24.04 上測試）

## 術語

設定 ODBC 驅動程式之前，請先檢閱下列術語：

- **Data Source Name (DSN)**：具名組態，用來儲存驅動程式連線資訊，因此您每次連線時都不需要指定該資訊。
- **`.tdc` 檔案**：包含組態資訊的檔案，Tableau 會將其套用至任何符合檔案中所定義之資料庫廠商名稱與驅動程式名稱的連線。請使用此檔案微調 ODBC 資料連線，並啟用或停用資料來源不支援的功能。

## 安裝 ODBC 驅動程式

若要安裝驅動程式，請下載[已封裝的發行版本安裝程式](https://opensearch.org/downloads.html)，或從原始碼建置。

### Windows

若要在 Windows 上安裝 ODBC 驅動程式，請依照下列步驟操作：

1. 開啟下載的 `OpenSearch SQL ODBC Driver-<version>-Windows.msi` 安裝程式。

   安裝程式未經簽署，並會顯示安全性對話方塊。選取 **More info**，然後選取 **Run anyway**。

2. 選取 **Next** 以繼續安裝。

3. 接受授權合約，然後選取 **Next**。

4. 安裝程式包含用於連線至各種 BI 工具的說明文件與資源檔案（例如 Tableau 的 `.tdc` 檔案）。您可以保留或移除這些資源。選取 **Next**。

5. 選取 **Install**，然後選取 **Finish**。

預設 DSN 包含下列連線設定：

<!-- vale off -->
- **Host**: `localhost`
- **Port**: `9200`
- **Auth**: `NONE`
<!-- vale on -->

若要自訂 DSN，請使用 ODBC Data Source Administrator。此工具已預先安裝於 Windows 10 與 Windows 11。

### macOS

在 macOS 上安裝 ODBC 驅動程式之前，請先安裝 iODBC Driver Manager。

若要在 macOS 上安裝 ODBC 驅動程式，請依照下列步驟操作：

1. 開啟下載的 `OpenSearch SQL ODBC Driver-<version>-Darwin.pkg` 安裝程式。

   安裝程式未經簽署，並會顯示安全性對話方塊。選取並按住（或按一下右鍵）安裝程式，然後選取 **Open**。

2. 在每個畫面選取 **Continue**，以繼續安裝程序。

3. 選取 **Destination**，以安裝驅動程式檔案。

4. 安裝程式包含用於連線至各種 BI 工具的說明文件與資源檔案（例如 Tableau 的 `.tdc` 檔案）。您可以保留或移除這些資源。選取 **Continue**。

5. 選取 **Install**，然後選取 **Close**。

安裝過程不會設定 DSN。若要手動設定，請執行下列命令以開啟 iODBC Administrator。使用 `sudo` 執行應用程式，才能儲存驅動程式與 DSN 組態。

```bash
sudo /Applications/iODBC/iODBC\ Administrator64.app/Contents/MacOS/iODBC\ Administrator64
```
{% include copy.html %}

若要設定驅動程式與 DSN，請依照下列步驟操作：

1. 選取 **ODBC Drivers** 索引標籤。

2. 選取 **Add a Driver**，然後輸入下列資訊：

   - **Description of the Driver**：輸入 ODBC 連線的驅動程式名稱（例如 `OpenSearch SQL ODBC Driver`）。若要搭配 Tableau 連接器使用此驅動程式，名稱必須以 `OpenSearch SQL ODBC` 開頭。
   - **Driver File Name**：輸入驅動程式檔案的路徑（預設：`/Library/ODBC/opensearch-sql-odbc/bin/libsqlodbc.dylib`）。
   - **Setup File Name**：輸入設定檔案的路徑（預設：`/Library/ODBC/opensearch-sql-odbc/bin/libsqlodbc.dylib`）。

3. 選取 **System**，將驅動程式註冊為系統驅動程式。

4. 選取 **OK** 以儲存驅動程式。

5. 選取 **User DSN** 索引標籤。

6. 選取 **Add**。

7. 選取您先前新增的驅動程式。

8. 在 **Data Source Name (DSN)** 欄位中，輸入資料來源的名稱（例如 `OpenSearch SQL ODBC DSN`）。

9. 在 **Comment** 欄位中，新增選用註解。

10. 使用 **+** 按鈕新增鍵值組。針對預設的本機 OpenSearch 安裝，我們建議下列設定。

    <!-- vale off -->

    鍵 | 值 | 說明
    :--- | :--- | :---
    `Host` | `localhost` | OpenSearch 伺服器端點。
    `Port` | `9200` | 伺服器連接埠。
    `Auth` | `NONE` | 驗證模式。
    `Username` | 留空。 | 用於 Basic 驗證的使用者名稱。
    `Password` | 留空。 | 用於 Basic 驗證的密碼。
    `ResponseTimeout` | `10` | 等待伺服器回應的秒數。
    `UseSSL` | `0` | 連線是否使用 SSL（`0` = 停用，`1` = 啟用）。

    <!-- vale on -->

11. 選取 **OK** 以儲存 DSN 組態。

12. 選取 **OK** 以結束 iODBC Administrator。

### Linux

驅動程式並非以 Linux 套件形式發行。Linux 支援需要驅動程式 1.7.0.0 版或更新版本，您必須從原始碼建置，並在 unixODBC 驅動程式管理員中註冊。

若要在 Linux 上安裝 ODBC 驅動程式，請依照下列步驟操作：

1. 安裝 unixODBC、CMake、C++ 工具鏈，以及 [`vcpkg`](https://vcpkg.io/)。

2. 複製驅動程式儲存庫並建置驅動程式：

   ```bash
   git clone https://github.com/opensearch-project/sql-odbc.git
   cd sql-odbc
   ./build_linux_release64.sh
   ```
   {% include copy.html %}

   編譯後的驅動程式程式庫會儲存至 `build/odbc/lib/libsqlodbc.so`。

3. 若要尋找 `odbcinst.ini` 的位置，請執行 `odbcinst -j`。將下列項目新增至該檔案：

   ```ini
   [OpenSearch SQL ODBC Driver]
   Description=OpenSearch SQL ODBC driver
   Driver=<path-to-sql-odbc>/build/odbc/lib/libsqlodbc.so
   ```
   {% include copy.html %}

4. 在 `~/.odbc.ini` 中定義資料來源。針對預設的本機 OpenSearch 安裝，我們建議下列設定：

   ```ini
   [opensearch]
   Driver=OpenSearch SQL ODBC Driver
   Host=localhost
   Port=9200
   Auth=NONE
   UseSSL=0
   ResponseTimeout=10
   ```
   {% include copy.html %}

5. 使用 `iusql`（unixODBC 套件隨附之 `isql` 工具的 Unicode 版本）驗證連線：

   ```bash
   echo "SELECT 1 AS one" | iusql -v opensearch -b
   ```
   {% include copy.html %}

## 設定 ODBC 驅動程式

驅動程式是程式庫檔案：Windows 為 `sqlodbc.dll`、macOS 為 `libsqlodbc.dylib`、Linux 為 `libsqlodbc.so`。

如果您使用與 ODBC 相容的 BI 工具，請參閱該 BI 工具的說明文件，以了解如何設定新的 ODBC 驅動程式。在 BI 工具中指定驅動程式程式庫檔案的位置，然後設定與 OpenSearch 的連線。

### 連線選項

ODBC 連線字串是以分號分隔的鍵值組，用來指定連線選項。連線字串包含下列其中一個元件：

- 包含一組預先設定選項的 DSN（`DSN=<dsn-name>;User=<username>;Password=<password>;`）。
- 以鍵值組設定的明確選項（`Host=<host>;Port=<port>;LogLevel=5;...`）。

您可以使用 DSN 或連線字串設定下列驅動程式選項。

所有選項名稱都不區分大小寫。
{: .note }

#### 基本選項

下表列出核心連線選項。

選項 | 說明 | 類型 | 預設
:--- | :--- | :--- | :---
`DSN` | 連線的資料來源名稱。 | `string` | -
`Host / Server` | 目標叢集的主機名稱或 IP 位址。 | `string` | -
`Port` | OpenSearch 叢集 REST 介面的連接埠。 | `string` | -

#### 驗證選項

下表列出驗證選項。

<!-- vale off -->

選項 | 說明 | 類型 | 預設
:--- | :--- | :--- | :---
`Auth` | 驗證機制。有效值為 `BASIC`（HTTP Basic 驗證）、`AWS_SIGV4`（AWS Signature Version 4）與 `NONE`。 | `string` | `NONE`
`User / UID` | 連線的使用者名稱。當 `Auth` 為 `BASIC` 時使用。 | `string` | -
`Password / PWD` | 連線的密碼。當 `Auth` 為 `BASIC` 時使用。 | `string` | -
`Region` | 用於簽署請求的 AWS 區域（例如 `us-west-1`）。當 `Auth` 為 `AWS_SIGV4` 時使用。 | `string` | -
`TunnelHost` | 透過 SSH 通道或 Proxy 連線時，用來簽署請求的網域端點主機名稱。將 `Host` 設為本機通道位址，並將 `TunnelHost` 設為網域端點。當 `Auth` 為 `AWS_SIGV4` 時使用。 | `string` | -

<!-- vale on -->

若要使用 `AWS_SIGV4` 驗證，請在 `~/.aws/credentials` 檔案中新增 `opensearchodbc` 設定檔。設定檔必須包含您的 AWS 存取金鑰 ID 與私密存取金鑰；若使用暫時認證資訊，還必須包含工作階段權杖。

#### 進階選項

下表列出進階連線選項。

選項 | 說明 | 類型 | 預設
:--- | :--- | :--- | :---
`UseSSL` | 是否透過 SSL/TLS 建立連線。 | 布林值（`0` 或 `1`） | `0`
`HostnameVerification` | 是否驗證 SSL/TLS 連線的憑證主機名稱。 | 布林值（`0` 或 `1`） | `1`
`ResponseTimeout` | 等待主機回應的最長時間（秒）。 | `integer` | `10`
`FetchSize` | 使用以游標為基礎的分頁時，每一頁要擷取的列數。有效值為 `-1`、`0`，或 1 到 10,000 的整數。 | `integer` | `-1`

若 `FetchSize` 為 `-1` 或 `0`，驅動程式不會對結果分頁，因此每個查詢最多傳回 `plugins.query.size_limit` 所設定的列數（預設為 10,000），且不會出現錯誤或警告。若要擷取更大的結果，請將 `FetchSize` 設為正值，例如 `1000`。驅動程式隨後會逐頁擷取整個結果。大於索引的 `index.max_result_window` 設定（預設為 10,000）的值會傳回錯誤。如需詳細資訊，請參閱 [SQL 設定]({{site.url}}{{site.baseurl}}/sql-and-ppl/settings/) 與 [結果分頁]({{site.url}}{{site.baseurl}}/sql-and-ppl/sql-and-ppl-api/#paginating-results)。

#### 記錄選項

下表列出記錄選項。

選項 | 說明 | 類型 | 預設
:--- | :--- | :--- | :---
`LogLevel` | 驅動程式記錄檔的嚴重性層級。有效值為 `0`（關閉）、`1`（致命）、`2`（錯誤）、`3`（警告）、`4`（資訊）、`5`（偵錯）、`6`（追蹤）與 `7`（全部）。 | `integer` | `3`
`LogOutput` | 存放驅動程式記錄檔的目錄。 | `string` | `C:\`（Windows）或 `/tmp`（macOS 與 Linux）

在 Windows 上，請在 ODBC Data Source Administrator 的 DSN 設定對話方塊中設定記錄目錄。

在 macOS 與 Linux 上，驅動程式載入時會從 `odbcinst.ini` 的 `[OpenSearch Unicode]` 區段讀取記錄目錄。此區段與您註冊驅動程式的區段是分開的。每次連線時，驅動程式接著會將 DSN 或連線字串中的 `LogOutput` 值寫入此區段；若兩者皆未包含 `LogOutput`，則寫入 `C:\`。因為驅動程式會先讀取該值再寫入，所以設定記錄目錄的方式取決於執行 ODBC 應用程式的作業系統帳戶是否能寫入 `odbcinst.ini`。

若帳戶無法寫入 `odbcinst.ini`（例如在 Linux 上使用註冊於 `/etc/odbcinst.ini` 的驅動程式的一般帳戶），請將下列區段新增至 `odbcinst.ini`。在此情況下，DSN 或連線字串中的 `LogOutput` 值不會生效：

```ini
[OpenSearch Unicode]
LogOutput=<path-to-log-directory>
```
{% include copy.html %}

若帳戶可以寫入 `odbcinst.ini`（例如 Linux 上的 root 帳戶，或擁有自己的 `~/Library/ODBC/odbcinst.ini` 檔案的 macOS 帳戶），請在每個 DSN 與連線字串中設定 `LogOutput`。該值會在驅動程式下次載入時生效。驅動程式會為所有 DSN 儲存一個值，因此請在每一個中指定相同的目錄。若某個連線未指定 `LogOutput`，驅動程式會在該連線之後停止寫入記錄檔。

驅動程式不會建立記錄目錄。若目錄不存在，就不會寫入任何記錄檔。

在 Windows 上，您需要系統管理權限才能變更記錄選項。
{: .note }

## 連線至 Tableau

連線至 Tableau 之前，請確認已符合下列先決條件：

- 已設定 DSN。
- OpenSearch 正在 DSN 所設定的主機與連接埠上執行。
- 已將 `.tdc` 檔案複製到 macOS 與 Windows 上的 `<user_home_directory>/Documents/My Tableau Repository/Datasources`。

若要連線至 Tableau，請遵循下列步驟：

1. 啟動 Tableau。在 **Connect** 區段中，選取 **To a Server**，然後選取 **Other Databases (ODBC)**。

2. 在 **DSN** 下拉式清單中，選取您安裝驅動程式時所設定的 OpenSearch DSN。**Connection Attributes** 會使用您新增的選項自動填入。

3. 選取 **Sign In**。Tableau 連線至 OpenSearch 後，會開啟 **Data Source** 視窗，且 **Database** 欄位會包含叢集名稱。若要列出所有索引，請選取 **Table** 中的搜尋圖示。

4. 將資料表拖曳至連線區域。選取 **Update Now** 或 **Automatically Update** 以載入資料。

<!-- vale off -->
如需詳細資訊，請參閱 [透過 Tableau Connector 將 OpenSearch 連線至 Tableau Desktop](https://github.com/opensearch-project/sql/blob/1.x/sql-odbc/docs/user/tableau_support.md)。
<!-- vale on -->

### 疑難排解

若 Tableau 無法連線至 OpenSearch，請確認 OpenSearch 正在 DSN 所設定的主機與連接埠上執行。也請確認已符合 `.tdc` 檔案的先決條件。

## 連線至 Microsoft Power BI

如需連線至 Power BI 的相關資訊，請參閱 `sql-odbc` 儲存庫中的 [安裝指示](https://github.com/opensearch-project/sql-odbc/tree/main/bi-connectors/PowerBIConnector/README.md) 與 [組態指示](https://github.com/opensearch-project/sql-odbc/blob/main/bi-connectors/PowerBIConnector/power_bi_support.md)。
