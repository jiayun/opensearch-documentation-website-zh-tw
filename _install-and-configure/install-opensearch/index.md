---
# Modified by the jiayun zh-TW fork: Taiwan Traditional Chinese translation and website adaptations.
layout: default
title: "安裝 OpenSearch"
nav_order: 2
has_children: true
redirect_from:
  - /opensearch/install/
  - /opensearch/install/compatibility/
  - /opensearch/install/important-settings/
  - /opensearch/install/index/
  - /install-and-configure/install-opensearch/
---

# 安裝 OpenSearch

您可以使用 Docker、Helm、OpenSearch Kubernetes Operator、tarball、RPM、Debian 套件或 Ansible 安裝 OpenSearch，也可以在 Windows 上安裝。每種方法都需要在主機上[開啟特定連接埠](#network-requirements)，並設定[重要設定](#important-settings)。

若要在您的電腦上試用 OpenSearch，請參閱[安裝快速入門]({{site.url}}{{site.baseurl}}/getting-started/quickstart/)。

如需作業系統相容性資訊，請參閱[相容的作業系統]({{site.url}}{{site.baseurl}}/install-and-configure/os-comp/)。

## 安裝步驟

安裝步驟因部署方法而異。如需您的部署方式專屬的步驟，請參閱下列安裝指南：

- [Docker]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/docker/)
- [OpenSearch Kubernetes Operator]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/operator/)
- [Helm]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/helm/)
- [Debian]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/debian/)
- [RPM]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/rpm/)
- [Tarball]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/tar/)
- [Ansible playbook]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/ansible/)
- [Windows]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/windows/)

## 為正式環境準備叢集

[安裝快速入門]({{site.url}}{{site.baseurl}}/getting-started/quickstart/)以及大多數指南中的預設安裝，都會建立使用示範安全性組態的叢集。示範組態使用自我簽署的示範憑證，內部使用者也使用已知的密碼，因此僅供測試使用。在正式環境中使用叢集之前，請完成下列工作：

- 將示範憑證替換為由您自己的憑證授權單位核發的憑證。如需詳細資訊，請參閱[設定 TLS 憑證]({{site.url}}{{site.baseurl}}/security/configuration/tls/)。
- 設定使用者的驗證方式。您可以使用 Security 外掛程式的內部使用者資料庫，或連接外部身分識別提供者以進行單一登入，例如 [SAML]({{site.url}}{{site.baseurl}}/security/authentication-backends/saml/)、[OpenID Connect]({{site.url}}{{site.baseurl}}/security/authentication-backends/openid-connect/) 或 [LDAP]({{site.url}}{{site.baseurl}}/security/authentication-backends/ldap/)。如需詳細資訊，請參閱[設定安全性後端]({{site.url}}{{site.baseurl}}/security/configuration/configuration/)。
- 將使用者或身分識別提供者所提供的後端角色，對應到可授予叢集存取權的角色。如需詳細資訊，請參閱[定義使用者與角色]({{site.url}}{{site.baseurl}}/security/access-control/users-roles/)。
- 替換示範內部使用者的預設密碼，或移除您不需要的使用者。如需詳細資訊，請參閱[示範組態密碼]({{site.url}}{{site.baseurl}}/security/configuration/passwords/#demo-configuration-passwords)。
- 在每部主機上設定[重要設定](#important-settings)。
- 執行多個節點（包括專用的叢集管理員節點），讓叢集在某個節點故障時仍可使用。如需詳細資訊，請參閱[建立叢集]({{site.url}}{{site.baseurl}}/tuning-your-cluster/creating-a-cluster/)。
- 使用快照備份您的資料。如需詳細資訊，請參閱[快照]({{site.url}}{{site.baseurl}}/tuning-your-cluster/availability-and-recovery/snapshots/index/)。

如需更多安全性建議，請參閱 [OpenSearch 安全性最佳做法]({{site.url}}{{site.baseurl}}/security/configuration/best-practices/)。

## 檔案系統建議

在正式環境的工作流程中，請避免使用網路檔案系統作為節點儲存空間。使用網路檔案系統作為節點儲存空間，可能會因網路狀況（例如延遲或輸送量有限）或讀寫速度等因素，導致叢集發生效能問題。請盡可能使用安裝在主機上的固態硬碟 (SSD) 作為節點儲存空間。

## Java 相容性

適用於 Linux 的 OpenSearch 發行版本在 `jdk` 目錄中隨附相容的 [Adoptium JDK](https://adoptium.net/) Java 版本。若要查看 JDK 版本，請執行 `./jdk/bin/java -version`。例如，OpenSearch 1.0.0 tarball 隨附 Java 15.0.1+9（非 LTS），OpenSearch 1.3.0 隨附 Java 11.0.14.1+1 (LTS)，OpenSearch 2.0.0 則隨附 Java 17.0.2+8 (LTS)。OpenSearch 已使用所有相容的 Java 版本進行測試。

OpenSearch 版本 | 相容的 Java 版本 | 最新版本隨附的 Java 版本
:---------- | :-------- | :-----------
1.0--1.2.x    | 11, 15     | 15.0.1+9
1.3.x          | 8, 11, 14  | 11.0.25+9
2.0.0--2.11.x    | 11, 17     | 17.0.2+8
2.12.0--2.19.x        | 11, 17, 21 | 21.0.13.1+2
3.0.0--3.1.x        | 21 | 21.0.7+6
3.2.0--3.3.x        | 21, 24 | 24.0.2+12
3.4.0--3.6.0   | 21, 25 | 25.0.2+10
3.7.0--3.10.x  | 21, 25, 26 | 25.0.5.1+2

若要使用其他的 Java 安裝，請將 `OPENSEARCH_JAVA_HOME` 或 `JAVA_HOME` 環境變數設為 Java 的安裝位置。例如：

```bash
export OPENSEARCH_JAVA_HOME=/path/to/opensearch-{{site.opensearch_version}}/jdk
```
{% include copy.html %}

## 網路需求

OpenSearch 元件需要開啟下列 TCP 連接埠。

連接埠號碼 | OpenSearch 元件
:--- | :--- 
443 | 在 AWS OpenSearch Service 中使用傳輸中加密 (TLS) 的 OpenSearch Dashboards
5601 | OpenSearch Dashboards
9200 | OpenSearch REST API
9300 | 節點通訊與傳輸（內部）、跨叢集搜尋

不會使用任何 UDP 連接埠。
{: .note}

## 重要設定

下列設定適用於每一部執行 OpenSearch 的 Linux 主機。部分安裝方法會為您設定這些項目，詳見各節說明。[Java 堆積大小](#java-heap-size)設定也適用於 Windows。

如果 OpenSearch 繫結到非迴路位址（例如使用 `network.host: 0.0.0.0`），除非 `discovery.type` 設為 `single-node`，否則 OpenSearch 會在啟動時執行啟動程序檢查 (bootstrap checks)。如果 `vm.max_map_count`、Java 堆積大小或檔案描述元限制不符合本節的需求，或 `bootstrap.memory_lock` 為 `true` 但 OpenSearch 無法鎖定記憶體，OpenSearch 就會無法啟動。

### `vm.max_map_count`

對於在 Linux 上執行的正式環境工作負載，請確認 [Linux 設定](https://www.kernel.org/doc/Documentation/sysctl/vm.txt) `vm.max_map_count` 至少設為 `262144`。

RPM 與 Debian 套件在安裝時會使用 `/usr/lib/sysctl.d/opensearch.conf` 檔案，將 `vm.max_map_count` 設為 `262144`。Helm chart（Helm 套件）與 OpenSearch Kubernetes Operator 可以使用 init 容器設定此值。若使用其他安裝方法，請手動設定此值。

即使您使用 Docker 映像檔，也要在主機上設定此值。若要檢查目前的值，請執行下列命令：

```bash
cat /proc/sys/vm/max_map_count
```
{% include copy.html %}

若要提高此值，請將下列這一行新增至 `/etc/sysctl.conf`：

```
vm.max_map_count=262144
```
{% include copy.html %}

然後重新載入設定：

```bash
sudo sysctl -p
```
{% include copy.html %}

對於 Windows 工作負載，請在 Docker Desktop WSL 發行版本中設定 `vm.max_map_count`。首先，在該發行版本中開啟 shell：

```bash
wsl -d docker-desktop
```
{% include copy.html %}

然後設定此值：

```bash
sysctl -w vm.max_map_count=262144
```
{% include copy.html %}

### 記憶體鎖定

交換 (swapping) 可能會大幅降低效能與穩定性，因此請確保在正式環境叢集中，OpenSearch 堆積絕不會被交換到磁碟。若要將堆積鎖定在記憶體中，請在 `opensearch.yml` 中將 `bootstrap.memory_lock` 設為 `true`，並允許執行 OpenSearch 的使用者鎖定不限數量的記憶體。設定記憶體鎖定限制的方式取決於安裝方法：

- 如果您使用 Docker，[範例 `docker-compose.yml`]({{site.url}}{{site.baseurl}}/install-and-configure/install-opensearch/docker/#sample-docker-composeyml) 檔案會設定 `bootstrap.memory_lock=true`，並將 `memlock` ulimit 設為 `-1`（不限制）。
- 如果您從 RPM 或 Debian 套件安裝 OpenSearch，`opensearch` systemd 服務不會設定記憶體鎖定限制。若要新增此限制，請執行 `sudo systemctl edit opensearch` 並新增下列幾行：

  ```
  [Service]
  LimitMEMLOCK=infinity
  ```
  {% include copy.html %}

  接著執行 `sudo systemctl restart opensearch` 以重新啟動 OpenSearch。

- 如果您從 tarball 安裝 OpenSearch，請在 `/etc/security/limits.conf` 中設定限制，如[為 tarball 安裝設定限制](#setting-limits-for-tarball-installations)所述。

或者，執行 `sudo swapoff -a` 以停用主機上的交換。

啟用記憶體鎖定後，JVM 會在啟動時保留所需的所有記憶體。[Java SE Hotspot VM 垃圾回收調校指南](https://docs.oracle.com/javase/9/gctuning/other-considerations.htm#JSGCT-GUID-B29C9153-3530-4C15-9154-E74F44E3DAD9)記載了預設會為類別中繼資料保留 1 GB（gigabyte）的原生記憶體。在記憶體有限的虛擬機器上，此保留量加上 Java 堆積可能會耗盡原生記憶體並導致錯誤。為避免錯誤，請使用 `-XX:CompressedClassSpaceSize` 或 `-XX:MaxMetaspaceSize` 限制保留的記憶體大小，並確保主機有足夠的記憶體供 Java 堆積使用。

### Java 堆積大小

OpenSearch 預設使用 1 GB 的 Java 堆積（`-Xms1g -Xmx1g`）。我們建議將堆積大小設為系統 RAM 的一半。請將初始堆積大小（`-Xms`）與最大堆積大小（`-Xmx`）設為相同的值。您可以在下列任一位置設定堆積大小：

- OpenSearch 組態目錄中的 `jvm.options` 檔案（tarball 與 Windows 安裝為 `config/`，RPM 與 Debian 安裝為 `/etc/opensearch/`）。
- `OPENSEARCH_JAVA_OPTS` 環境變數，例如 `OPENSEARCH_JAVA_OPTS="-Xms4g -Xmx4g"`。範例 `docker-compose.yml` 檔案使用此變數。

預設的 `-Xms1g -Xmx1g` 值優先於使用百分比表示法（`-XX:MinRAMPercentage`、`-XX:MaxRAMPercentage`）指定的堆積大小。例如，如果您設定 `OPENSEARCH_JAVA_OPTS=-XX:MinRAMPercentage=30 -XX:MaxRAMPercentage=70`，OpenSearch 會使用 1 GB 的堆積。若要設定堆積大小，請使用 `-Xms` 與 `-Xmx` 表示法。
{: .note}

請勿在多個位置宣告相同的 JVM 選項，因為這可能導致非預期的行為，或使 OpenSearch 服務無法啟動。如果您使用環境變數（例如 `OPENSEARCH_JAVA_OPTS=-Xms3g -Xmx3g`）宣告 JVM 選項，請將 `jvm.options` 中對該 JVM 選項的所有參照註解掉。反之，如果您在 `jvm.options` 中定義 JVM 選項，請勿再使用環境變數定義這些 JVM 選項。
{: .note}

### 檔案描述元

OpenSearch 要求執行它的使用者至少能開啟 65,535 個檔案。設定此限制的方式取決於安裝方法：

- 如果您使用 Docker，範例 `docker-compose.yml` 檔案會將 `nofile` ulimit 設為 `65536`。
- 如果您從 RPM 或 Debian 套件安裝 OpenSearch，`opensearch` systemd 服務會設定 `LimitNOFILE=65535`，因此不需要採取任何動作。
- 如果您從 tarball 安裝 OpenSearch，請在 `/etc/security/limits.conf` 中設定限制，如[為 tarball 安裝設定限制](#setting-limits-for-tarball-installations)所述。

### 為 tarball 安裝設定限制

沒有 root 權限的使用者無法使用 `ulimit` 將限制提高到超過其硬性限制，因此請在 `/etc/security/limits.conf` 中為執行 OpenSearch 的使用者設定限制。請新增下列幾行，並將 `opensearch` 取代為該使用者的名稱。只有在您將 `bootstrap.memory_lock` 設為 `true` 時，才需加入 `memlock` 這一行：

```
opensearch  -  nofile   65535
opensearch  -  memlock  unlimited
```
{% include copy.html %}

這些限制會套用至新的登入工作階段，因此請先登出並重新登入，再啟動 OpenSearch。若要驗證限制，請以該使用者身分執行 `ulimit -n` 與 `ulimit -l`。

## 重要的系統屬性

OpenSearch 有許多系統屬性（列於下表），您可以使用 `-D` 命令列引數表示法，在 `config/jvm.options` 或 `OPENSEARCH_JAVA_OPTS` 中指定這些屬性。

屬性 | 說明
:---------- | :-------- 
`opensearch.xcontent.string.length.max=<value>` | 根據預設，OpenSearch 不會對 JSON/YAML/CBOR/Smile 字串欄位的最大長度施加任何限制。為了保護您的叢集免於潛在的分散式阻斷服務 (DDoS) 攻擊或記憶體問題，您可以將 `opensearch.xcontent.string.length.max` 系統屬性設為合理的限制（最大值為 2,147,483,647），例如 `-Dopensearch.xcontent.string.length.max=5000000`。  | 
`opensearch.xcontent.fast_double_writer=[true|false]` | 根據預設，OpenSearch 會使用 Java Runtime Environment 提供的預設實作來序列化浮點數。將此值設為 `true` 即可使用 Schubfach 演算法，其速度較快，但可能導致精確度上的些微差異。預設值為 `false`。 |
`opensearch.xcontent.name.length.max=<value>` | 根據預設，OpenSearch 不會對 JSON/YAML/CBOR/Smile 欄位名稱的最大長度施加任何限制。為了保護您的叢集免於潛在的 DDoS 攻擊或記憶體問題，您可以將 `opensearch.xcontent.name.length.max` 系統屬性設為合理的限制（最大值為 2,147,483,647），例如 `-Dopensearch.xcontent.name.length.max=50000`。 |
`opensearch.xcontent.depth.max=<value>` | 根據預設，OpenSearch 不會對 JSON/YAML/CBOR/Smile 文件的最大巢狀深度施加任何限制。為了保護您的叢集免於潛在的 DDoS 攻擊或記憶體問題，您可以將 `opensearch.xcontent.depth.max` 系統屬性設為合理的限制（最大值為 2,147,483,647），例如 `-Dopensearch.xcontent.depth.max=1000`。 |
`opensearch.xcontent.codepoint.max=<value>` | 根據預設，OpenSearch 會將 YAML 文件的大小上限（以碼位 (code point) 計）限制為 `52428800`。為了保護您的叢集免於潛在的 DDoS 攻擊或記憶體問題，您可以將 `opensearch.xcontent.codepoint.max` 系統屬性變更為合理的限制（最大值為 2,147,483,647）。例如 `-Dopensearch.xcontent.codepoint.max=5000000`。 |
`opensearch.xcontent.recycler.pool=<value>` | 控制用於 XContent 剖析與序列化的 Jackson 緩衝區回收器集區。請在啟動前於 `config/jvm.options` 或 `OPENSEARCH_JAVA_OPTS` 中將此屬性設為 JVM 選項（例如 `-Dopensearch.xcontent.recycler.pool=thread_local`）。OpenSearch 會在類別初始化期間讀取此值一次。有效值為：<br> - `thread_local`（預設）：使用執行緒區域集區，以避免跨執行緒爭用。<br> - `default` 或 `concurrent_deque`：使用 Jackson 3 的預設並行雙向佇列集區。<br> - `shared_concurrent_deque`：使用在整個 JVM 中共用的單一並行雙向佇列集區。 |

## 常見問題

使用任何安裝方式都可能發生下列問題。

### 錯誤訊息：「max virtual memory areas vm.max_map_count [65530] is too low」

如果主機的 `vm.max_map_count` 設定過低，OpenSearch 將無法在 Linux 上啟動。OpenSearch 記錄檔會包含下列錯誤：

```
ERROR: [1] bootstrap checks failed
[1]: max virtual memory areas vm.max_map_count [65530] is too low, increase to at least [262144]
```

若要修正此錯誤，請依照[重要設定](#important-settings)中的說明，將 `vm.max_map_count` 設定為至少 `262144`。如果您使用 Docker，請在主機上設定此值，而不是在容器中設定。

### 錯誤訊息：「NotSslRecordException: not an SSL/TLS record」

示範安全性組態會透過 HTTPS 提供 REST API。如果用戶端透過 HTTP 傳送請求，用戶端會收到空白回覆，而 OpenSearch 會針對每個請求記錄下列錯誤：

```
io.netty.handler.ssl.NotSslRecordException: not an SSL/TLS record: 474554202f20485454502f312e310d0a...
```

若要修正此錯誤，請將請求傳送至 `https://localhost:9200`，而不是 `http://localhost:9200`。請檢查每個連線至 OpenSearch 的用戶端，包括監控工具，以及主機上依排程傳送請求的其他服務。

### 錯誤訊息：「Password failed validation」

如果 `OPENSEARCH_INITIAL_ADMIN_PASSWORD` 的值不是強式密碼，OpenSearch 將不會啟動。OpenSearch 記錄檔會包含類似下列內容的錯誤：

```
Password admin failed validation: "Password is too short". Please re-try with a minimum 8 character password and must contain at least one uppercase letter, one lowercase letter, one digit, and one special character that is strong.
```

若要修正此錯誤，請選擇符合[管理員密碼要求]({{site.url}}{{site.baseurl}}/security/configuration/demo-configuration/#admin-password-requirements)的密碼。

### 訊息：「Please define an environment variable 'OPENSEARCH_INITIAL_ADMIN_PASSWORD'」

每次執行示範安全性組態安裝程式時，無論是否已設定 `OPENSEARCH_INITIAL_ADMIN_PASSWORD`，OpenSearch 都會顯示下列訊息：

```
OpenSearch 2.12.0 onwards, the OpenSearch Security Plugin a change that requires an initial password for 'admin' user.
Please define an environment variable 'OPENSEARCH_INITIAL_ADMIN_PASSWORD' with a strong password string.
If a password is not provided, the setup will quit.
```

如果安裝程式設定了密碼，接下來的輸出會包含 `Admin password set successfully`。如果已設定此變數，但設定程序仍在此訊息之後停止，請檢查安裝程式所使用的 Java 安裝。如果已設定 `OPENSEARCH_JAVA_HOME`，安裝程式會從該處執行 Java，其次是 `JAVA_HOME`；只有在兩個變數皆未設定時，才會使用隨附的 JDK。如果任一變數指向您的 OpenSearch 版本不支援的 Java 版本，設定程序就會失敗。若要修正此問題，請取消設定該變數以使用隨附的 JDK，或將其指向相容的 Java 安裝。如需詳細資訊，請參閱 [Java 相容性](#java-compatibility)。

### 錯誤訊息：「the default discovery settings are unsuitable for production use」

當 OpenSearch 繫結至 `localhost` 以外的位址時（例如，您將 `network.host` 設定為 `0.0.0.0` 以便其他主機可以連線至 OpenSearch 之後），OpenSearch 會強制執行啟動檢查。如果節點沒有任何探索設定，OpenSearch 將無法啟動，並記錄下列錯誤：

```
bound or publishing to a non-loopback address, enforcing bootstrap checks
ERROR: [1] bootstrap checks failed
[1]: the default discovery settings are unsuitable for production use; at least one of [discovery.seed_hosts, discovery.seed_providers, cluster.initial_cluster_manager_nodes / cluster.initial_master_nodes] must be configured
```

若要修正此錯誤，請在 `opensearch.yml` 中設定探索：

- 若為單一節點叢集，請設定 `discovery.type: single-node`。
- 若為多節點叢集，請設定 `discovery.seed_hosts` 和 `cluster.initial_cluster_manager_nodes`。如需詳細資訊，請參閱[建立叢集]({{site.url}}{{site.baseurl}}/tuning-your-cluster/creating-a-cluster/)。
