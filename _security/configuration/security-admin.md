---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "將變更套用至組態檔案"
parent: Configuration
nav_order: 25
has_children: true
has_toc: false
redirect_from:
  - /security-plugin/configuration/security-admin/
---

# 將變更套用至組態檔案

在 **Windows** 上，請使用 **securityadmin.bat** 取代 **securityadmin.sh**。如需詳細資訊，請參閱 [Windows 用法](#windows-usage)。
{: .note}

Security 外掛程式會將其組態（包括使用者、角色、權限與後端設定）儲存在 OpenSearch 叢集上的 [系統索引]({{site.url}}{{site.baseurl}}/security/configuration/system-indices/) 中。將這些設定儲存在索引中，可讓您在不重新啟動叢集的情況下變更設定，也不必在每一個節點上編輯組態檔案。這是透過執行 `securityadmin.sh` 指令碼來完成的。

指令碼的第一項工作是初始化 `.opendistro_security` 索引。它會使用 `/config/opensearch-security` 中的組態檔案，將您的初始組態載入索引。`.opendistro_security` 索引初始化之後，您可以使用 OpenSearch Dashboards 或 REST API 管理使用者、角色與權限。

指令碼位於 `/plugins/opensearch-security/tools/securityadmin.sh`。這是顯示 `securityadmin.sh` 指令碼所在位置的相對路徑。絕對路徑取決於您安裝 OpenSearch 的目錄。例如，若您使用 Docker 安裝 OpenSearch，路徑會類似下列內容：`/usr/share/opensearch/plugins/opensearch-security/tools/securityadmin.sh`。

`securityadmin.sh` 指令碼要求您的 OpenSearch 叢集啟用 SSL/TLS HTTP。繼續之前，請在 `opensearch.yml` 檔案中設定 `plugins.security.ssl.http.enabled: true`。若叢集未在 HTTP 層使用 SSL/TLS，但需要 `securityadmin.sh`，請在單一節點（例如 `ingest` 節點）上啟用 SSL/TLS，然後在該節點上執行 `securityadmin.sh`。請只在一個節點上設定 [REST 層 TLS]({{site.url}}{{site.baseurl}}/security/configuration/tls/#rest-layer-tls) 設定，以啟用此設定。變更 `opensearch.yml` 檔案之後，必須重新啟動該節點上的 OpenSearch。
{: .note}

## 提醒

若您變更 `config/opensearch-security` 中的組態檔案，OpenSearch _不會_ 自動套用這些變更。您必須執行 `securityadmin.sh`，才能將更新後的檔案載入索引。`securityadmin.sh` 檔案位於 `<OPENSEARCH_HOME>/plugins/opensearch-security/tools/securityadmin.[sh|bat]`。

執行 `securityadmin.sh` 會**覆寫** `.opendistro_security` 索引的一個或多個部分。請格外小心地執行，以免失去現有的資源。請考慮下列範例：

1. 您初始化 `.opendistro_security` 索引。
1. 您使用 REST API 建立十個使用者。
1. 您決定使用位於 `<OPENSEARCH_HOME>/config/opensearch-security/` 目錄中的 `internal_users.yml`，建立新的 [保留使用者]({{site.url}}{{site.baseurl}}/security/access-control/api/#reserved-and-hidden-resources)。
1. 您再次執行 `securityadmin.sh`，將新的保留使用者載入索引。
1. 您會失去先前使用 REST API 建立的全部十個使用者。

為避免這種情況，請在變更並重新執行指令碼之前，先備份目前的組態：

```bash
./securityadmin.sh -backup my-backup-directory \
  -icl \
  -nhnv \
  -cacert ../../../config/root-ca.pem \
  -cert ../../../config/kirk.pem \
  -key ../../../config/kirk-key.pem
```

您也可以讓 OpenSearch 保留安全性組態的歷程，以便在意外變更之後還原較早的版本。如需詳細資訊，請參閱 [安全性組態版本 API]({{site.url}}{{site.baseurl}}/security/api/configuration-versions/)。

若您使用 `-f` 引數而非 `-cd`，可以將單一 YAML 檔案載入索引，而不必載入整個 YAML 檔案目錄。例如，若您建立十個新角色，可以安全地將 `internal_users.yml` 載入索引，而不會失去這些角色；只有內部使用者會被覆寫。

```bash
./securityadmin.sh -f ../../../config/opensearch-security/internal_users.yml \
  -t internalusers \
  -icl \
  -nhnv \
  -cacert ../../../config/root-ca.pem \
  -cert ../../../config/kirk.pem \
  -key ../../../config/kirk-key.pem
```

若要在套用安全性組態之前解析所有環境變數，請使用 `-rev` 參數。

```bash
./securityadmin.sh -cd ../../../config/opensearch-security/ \
  -rev \
  -cacert ../../../config/root-ca.pem \
  -cert ../../../config/kirk.pem \
  -key ../../../config/kirk-key.pem
```

下列範例顯示 `config.yml` 檔案中的環境變數：

```yml
password: ${env.LDAP_PASSWORD}
```

## 設定管理員憑證

若要使用 `securityadmin.sh`，您必須將所有管理員憑證的辨別名稱（DN）新增至 `opensearch.yml`。例如，若您使用示範憑證，`opensearch.yml` 可能包含 `kirk` 憑證的下列幾行：

```yml
plugins.security.authcz.admin_dn:
  - CN=kirk,OU=client,O=client,L=test,C=DE
```

您不能將節點憑證用作管理員憑證。兩者必須分開。另外，請勿在 DN 的各部分之間加入空白。
{: .warning }


## 基本用法

`securityadmin.sh` 工具可以在任何能存取 OpenSearch 叢集 HTTP 連接埠的機器上執行（預設連接埠為 9200）。您可以變更 Security 外掛程式組態，而不必透過 SSH 存取節點。


每個節點也會在 `plugins/opensearch-security/tools/securityadmin.sh` 包含此工具。執行之前，您可能需要將指令碼設為可執行：

```bash
chmod +x plugins/opensearch-security/tools/securityadmin.sh
```

若要印出所有可用的命令列選項，請在不帶引數的情況下執行指令碼：

```bash
./plugins/opensearch-security/tools/securityadmin.sh
```

## 搭配 PEM 檔案使用 `securityadmin`

若要載入初始組態（所有 YAML 檔案），您可以使用下列命令：

```bash
./securityadmin.sh -cd ../../../config/opensearch-security/ -icl -nhnv \
  -cacert ../../../config/root-ca.pem \
  -cert ../../../config/kirk.pem \
  -key ../../../config/kirk-key.pem
```

- `-cd` 選項指定 Security 外掛程式組態檔案的位置。
- `-icl`（`--ignore-clustername`）選項會指示指令碼無論叢集名稱為何都上傳組態。這是預設行為。若要在指令碼進行任何變更之前驗證叢集名稱，請改用 `-cn`（`--clustername`）選項指定預期的叢集名稱。
- 由於示範憑證是自我簽署的，此命令會使用 `-nhnv`（`--disable-host-name-verification`）選項停用主機名稱驗證。
- `-cacert`、`-cert` 與 `-key` 選項定義根 CA 憑證、管理員憑證，以及管理員憑證私密金鑰的位置。若私密金鑰設有密碼，請使用 `-keypass` 選項指定。

下表顯示 PEM 選項。

名稱 | 說明
:--- | :---
`-cert` | 包含管理員憑證及所有中繼憑證（若有）的 PEM 檔案位置。您可以使用絕對或相對路徑。相對路徑會相對於 `securityadmin.sh` 的執行目錄解析。
`-key` | 包含管理員憑證私密金鑰的 PEM 檔案位置。您可以使用絕對或相對路徑。相對路徑會相對於 `securityadmin.sh` 的執行目錄解析。金鑰必須為 PKCS#8 格式。
`-keypass` | 管理員憑證私密金鑰的密碼（若有）。
`-cacert` | 包含根憑證的 PEM 檔案位置。您可以使用絕對或相對路徑。相對路徑會相對於 `securityadmin.sh` 的執行目錄解析。

## 搭配金鑰儲存庫與信任儲存庫檔案使用 `securityadmin`

JKS 格式的金鑰儲存庫檔案與 `securityadmin.sh` 相容，如下列範例設定所示：

```bash
./securityadmin.sh -cd ../../../config/opensearch-security -icl -nhnv \
  -ts <path/to/truststore> -tspass <truststore password> \
  -ks <path/to/keystore> -kspass <keystore password>
```

請使用下列選項控制金鑰儲存庫與信任儲存庫設定。

名稱 | 說明
:--- | :---
`-ks` | 包含管理員憑證及所有中繼憑證（如有）的金鑰儲存庫位置。您可以使用絕對路徑或相對路徑。相對路徑會相對於 `securityadmin.sh` 執行目錄進行解析。
`-kspass` | 金鑰儲存庫密碼。
`-kst` | 金鑰儲存庫類型，為 JKS 或 PKCS#12/PFX。若未指定，Security 外掛程式會嘗試根據副檔名判斷類型。
`-ksalias` | 管理員憑證的別名（如有）。
`-ts` | 包含根憑證的信任儲存庫位置。您可以使用絕對路徑或相對路徑。相對路徑會相對於 `securityadmin.sh` 執行目錄進行解析。
`-tspass` | 信任儲存庫密碼。
`-tst` | 信任儲存庫類型，為 JKS 或 PKCS#12/PFX。若未指定，Security 外掛程式會嘗試根據副檔名判斷類型。

簽署 `admin` 憑證的憑證授權單位 (CA) 可以不同於用來簽署傳輸或 HTTP 憑證的憑證授權單位。不過，仍須將該 CA 加入信任儲存庫，才能驗證憑證。如需詳細資訊，請參閱[產生節點與用戶端憑證]({{site.url}}{{site.baseurl}}/security/configuration/generate-certificates/#optional-generate-node-and-client-certificates)。
{: .note}

## 範例命令

使用 PEM 憑證套用 `config/opensearch-security/` 中的所有 YAML 檔案：

```bash
/usr/share/opensearch/plugins/opensearch-security/tools/securityadmin.sh \
  -cacert /etc/opensearch/root-ca.pem \
  -cert /etc/opensearch/kirk.pem \
  -key /etc/opensearch/kirk-key.pem \
  -cd /usr/share/opensearch/config/opensearch-security/
```

使用 PEM 憑證套用單一 YAML 檔案 (`config.yml`)：

```bash
./securityadmin.sh \
  -f ../../../config/opensearch-security/config.yml \
  -icl -nhnv -cert /etc/opensearch/kirk.pem \
  -cacert /etc/opensearch/root-ca.pem \
  -key /etc/opensearch/kirk-key.pem \
  -t config
```

使用金鑰儲存庫與信任儲存庫檔案套用 `config/opensearch-security/` 中的所有 YAML 檔案：

```bash
./securityadmin.sh \
  -cd /usr/share/opensearch/config/opensearch-security/ \
  -ks /path/to/keystore.jks \
  -kspass changeit \
  -ts /path/to/truststore.jks \
  -tspass changeit \
  -nhnv \
  -icl
```


### OpenSearch 設定

若您在預設 OpenSearch 安裝的節點上執行 `securityadmin.sh`，且該節點在連接埠 9200 上接聽 `localhost`，則可以省略 `-h` 與 `-p` 設定。否則，請使用下列參數指定 OpenSearch 設定。

名稱 | 說明
:--- | :---
`-h` | OpenSearch 主機名稱。預設為 `localhost`。
`-p` | OpenSearch 連接埠。預設為 9200
`-cn` | 預期的叢集名稱。若已指定，指令碼會在進行任何變更之前，確認已連線到具有此名稱的叢集。不能與 `-icl` 併用。預設不會檢查叢集名稱。
`-icl` | 忽略叢集名稱。此為預設行為。不能與 `-cn` 併用。
`-arc,--accept-red-cluster` | 即使叢集狀態為紅色，仍執行 `securityadmin.sh`。預設為 `false`，表示指令碼不會在紅色叢集上執行。


### 憑證驗證設定

請使用下列選項控制憑證驗證。

名稱 | 說明
:--- | :---
`-nhnv` | 不驗證主機名稱。預設為 `false`。


### 組態檔案設定

下列參數定義要推送至 Security 外掛程式的組態檔案。您可以推送單一檔案，或指定包含一或多個組態檔案的目錄。

名稱 | 說明
:--- | :---
`-cd` | 包含多個 Security 外掛程式組態檔案的目錄。
`-f` | 單一組態檔案。不能與 `-cd` 併用。
`-t` | 檔案類型。若未指定，指令碼會從檔案的 `_meta.type` 欄位讀取類型。
`-rl` | 重新載入目前的組態並排清內部快取。
`-vc` | 驗證以 `-cd` 或 `-f` 指定的組態檔案並結束。指令碼不會連線至叢集，因此您不需要指定憑證。

若要上傳目錄中的所有組態檔案，請使用以下方式：

```bash
./securityadmin.sh -cd ../../../config/opensearch-security -ts ... -tspass ... -ks ... -kspass ...
```

若要推送單一組態檔案，請使用以下方式：

```bash
./securityadmin.sh -f ../../../config/opensearch-security/internal_users.yml -t internalusers  \
    -ts ... -tspass ... -ks ... -kspass ...
```

檔案類型必須為下列其中之一：

* `actiongroups`
* `allowlist`
* `audit`
* `config`
* `internalusers`
* `nodesdn`
* `roles`
* `rolesmapping`
* `tenants`


### 加密套件設定

您大概不需要變更加密套件設定。如有需要，請使用下列選項。

名稱 | 說明
:--- | :---
`-ec` | 已啟用 TLS 加密套件的逗號分隔清單。
`-ep` | 已啟用 TLS 通訊協定的逗號分隔清單。


### 備份、還原與遷移

您可以使用下列命令，從叢集下載所有目前的組態檔案：

```bash
./securityadmin.sh -backup my-backup-directory -ts ... -tspass ... -ks ... -kspass ...
```

此命令會將叢集中目前的 Security 外掛程式組態傾印至您指定目錄中的個別檔案。您可以將這些檔案用作備份，或用來將組態載入另一個叢集。將概念驗證移至正式環境，或需要新增其他[保留或隱藏資源]({{site.url}}{{site.baseurl}}/security/access-control/api/#reserved-and-hidden-resources) 時，此命令很有用：

```bash
./securityadmin.sh \
  -backup my-backup-directory \
  -icl \
  -nhnv \
  -cacert ../../../config/root-ca.pem \
  -cert ../../../config/kirk.pem \
  -key ../../../config/kirk-key.pem
```

若要將傾印的檔案上傳到另一個叢集：

```bash
./securityadmin.sh -h production.example.com -p 9301 -cd /etc/backup/ -ts ... -tspass ... -ks ... -kspass ...
```

名稱 | 說明
:--- | :---
`-backup` | 從執行中的叢集擷取目前的 Security 外掛程式組態，並儲存至指定目錄。


### 其他選項

名稱 | 說明
:--- | :---
`-dci` | 刪除 Security 外掛程式組態索引並結束。若叢集狀態因 Security 外掛程式索引損毀而為紅色，此選項很有用。
`-dg,--diagnose` | 將診斷追蹤記錄到檔案。指令碼會印出所產生檔案的位置。
`-esa` | 啟用分片配置並結束。若您在執行完整叢集重新啟動時停用了分片配置，且需要重新建立 Security 外掛程式索引，此選項很有用。
`-w` | 顯示所用管理員憑證的資訊。
`-rl` | 預設情況下，Security 外掛程式會將已驗證的使用者及其角色與權限快取一小時。此選項會重新載入儲存在叢集中的目前 Security 外掛程式組態，並使任何已快取的使用者、角色與權限失效。
`-i` | Security 外掛程式索引名稱。預設為 `.opendistro_security`。
`-er` | 為 `.opendistro_security` 索引設定明確的副本數量或自動擴展運算式。
`-era` | 啟用副本自動擴展。
`-dra` | 停用副本自動擴展。
`-us` | 更新副本設定。

## Windows 用法

在 Windows 上，`securityadmin.sh` 的對應項目是位於 `\path\to\opensearch-{{site.opensearch_version}}\plugins\opensearch-security\tools\` 目錄中的 `securityadmin.bat` 指令碼。

執行前述各節的範例命令時，請使用 **command prompt** 或 **Powershell**。在工作列 **Start** 旁的搜尋方塊中輸入 `cmd` 可開啟 command prompt，或輸入 `powershell` 可開啟 Powershell。

例如，若要印出所有可用的命令列選項，請在不帶引數的情況下執行此指令碼：

```bat
.\plugins\opensearch-security\tools\securityadmin.bat
```

輸入多行命令時，請使用插入號 (`^`) 字元來跳脫命令列中的下一個字元。

例如，若要載入您的初始組態（所有 YAML 檔案），請使用下列命令：

```bat
.\securityadmin.bat -cd ..\..\..\config\opensearch-security\ -icl -nhnv ^
  -cacert ..\..\..\config\root-ca.pem ^
  -cert ..\..\..\config\kirk.pem ^
  -key ..\..\..\config\kirk-key.pem
```

## 疑難排解

- 如需常見 `securityadmin.sh` 組態問題的解決方案，請參閱 [疑難排解 securityadmin.sh]({{site.url}}{{site.baseurl}}/security/configuration/troubleshoot-security-admin/)。
