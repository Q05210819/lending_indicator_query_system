# 借贷指标查询系统 - 系统图表文档

本文档包含系统的用例图、ER图和程序流程图，帮助理解系统架构和业务流程。

---

## 目录

1. [用例图](#1-用例图)
2. [ER图](#2-er图)
3. [程序流程图](#3-程序流程图)
   - 3.1 [用户登录流程](#31-用户登录流程)
   - 3.2 [企业信息查询流程](#32-企业信息查询流程)
   - 3.3 [风险评估流程](#33-风险评估流程)
   - 3.4 [数据导入流程](#34-数据导入流程)
   - 3.5 [系统整体架构](#35-系统整体架构)
   - 3.6 [风险评估算法](#36-风险评估算法)

---

## 1. 用例图

用例图展示了系统的主要功能和用户角色之间的关系。

```mermaid
graph TB
    subgraph 系统边界
        UC1[登录系统]
        UC2[查询企业信息]
        UC3[查看企业详情]
        UC4[风险评估]
        UC5[查看风险报告]
        UC6[导出评估报告]
        UC7[查看企业地图]
        UC8[数据统计分析]
        UC9[用户管理]
        UC10[权限管理]
        UC11[数据导入]
        UC12[修改个人信息]
    end
    
    User[普通用户]
    Admin[管理员]
    System[外部系统/数据源]
    
    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    User --> UC8
    User --> UC12
    
    Admin --> UC1
    Admin --> UC2
    Admin --> UC3
    Admin --> UC4
    Admin --> UC5
    Admin --> UC6
    Admin --> UC7
    Admin --> UC8
    Admin --> UC9
    Admin --> UC10
    Admin --> UC11
    Admin --> UC12
    
    UC2 -.包含.-> UC1
    UC3 -.包含.-> UC2
    UC4 -.包含.-> UC3
    UC6 -.包含.-> UC5
    
    UC11 --> System
    UC4 --> System
    
    style User fill:#e1f5ff
    style Admin fill:#ffe1e1
    style System fill:#f0f0f0
```

### 角色说明

**普通用户**
- 登录系统
- 查询和查看企业信息
- 进行风险评估
- 查看和导出报告
- 查看地图和统计数据
- 管理个人信息

**管理员**
- 拥有所有普通用户权限
- 用户管理（增删改查）
- 权限分配和管理
- 批量数据导入

---

## 2. ER图

ER图展示了系统的数据库结构和实体之间的关系。

```mermaid
erDiagram
    User ||--o{ UserProfile : has
    User ||--o{ RiskAssessment : creates
    User ||--o{ Permission : has
    
    Company ||--o{ CaseInfo : has
    Company ||--o| RiskIndicator : has
    Company ||--o{ RiskAssessment : receives
    Company ||--|| CompanyRatingBasis : corresponds
    
    User {
        bigint id PK
        string username UK
        string email UK
        string phone
        string password
        enum role "admin/user"
        boolean is_active
        string last_login_ip
        datetime created_at
        datetime updated_at
    }
    
    UserProfile {
        bigint id PK
        bigint user_id FK
        string avatar
        string department
        string position
    }
    
    Company {
        bigint id PK
        string firm_id
        string name
        string credit_code UK
        string reg_no
        string legal_person
        decimal registered_capital
        date establishment_date
        string province
        string city
        string district
        string address
        decimal longitude
        decimal latitude
        string firm_type
        enum status
        text business_scope
        datetime created_at
        datetime updated_at
    }
    
    CaseInfo {
        bigint id PK
        bigint company_id FK
        string case_number
        date case_date
        string case_reason
        string court
        enum role "plaintiff/defendant/third_party"
        decimal amount
        string case_status
        datetime created_at
    }
    
    RiskIndicator {
        bigint id PK
        bigint company_id FK
        int case_count_1y
        decimal case_amount_1y
        int execution_count_1y
        int judgment_count_1y
        int case_count_2y
        decimal case_amount_2y
        int execution_count_2y
        int judgment_count_2y
        int case_count_3y
        decimal case_amount_3y
        int execution_count_3y
        int judgment_count_3y
        datetime updated_at
    }
    
    CompanyRatingBasis {
        bigint id PK
        string company_id UK
        string name
        int cai_1
        int cai_2
        int cai_3
        int s_an_1
        int s_an_2
        int s_an_3
        int li_an_1
        int li_an_2
        int li_an_3
        int zhi_1
        int zhi_2
        int zhi_3
        string f_ren
        decimal zhuce_money
        text jing_fan
        string qiye_type
        datetime created_at
        datetime updated_at
    }
    
    RiskAssessment {
        bigint id PK
        bigint company_id FK
        bigint assessor_id FK
        decimal risk_score
        enum risk_level "low/medium/high"
        enum suggestion "approve/review/reject"
        decimal case_score
        decimal amount_score
        decimal execution_score
        decimal judgment_score
        text report_content
        datetime created_at
    }
    
    Permission {
        bigint id PK
        bigint user_id FK
        string module_name
        boolean can_view
        boolean can_create
        boolean can_edit
        boolean can_delete
        datetime created_at
    }
```

### 实体关系说明

| 关系 | 类型 | 说明 |
|------|------|------|
| User - UserProfile | 1:1 | 一个用户对应一个用户资料 |
| User - RiskAssessment | 1:N | 一个用户可创建多个风险评估 |
| User - Permission | 1:N | 一个用户可有多个权限记录 |
| Company - CaseInfo | 1:N | 一个企业可有多个案件记录 |
| Company - RiskIndicator | 1:1 | 一个企业对应一个风险指标 |
| Company - RiskAssessment | 1:N | 一个企业可被多次评估 |
| Company - CompanyRatingBasis | 1:1 | 一个企业对应一个评级基础数据 |

---

## 3. 程序流程图

### 3.1 用户登录流程

```mermaid
flowchart TD
    Start([开始]) --> Input[输入用户名和密码]
    Input --> Validate{验证输入格式}
    Validate -->|格式错误| Error1[显示格式错误提示]
    Error1 --> Input
    Validate -->|格式正确| SendRequest[发送登录请求到后端]
    SendRequest --> CheckUser{验证用户名和密码}
    CheckUser -->|验证失败| Error2[返回错误信息]
    Error2 --> Input
    CheckUser -->|验证成功| CheckActive{检查账户状态}
    CheckActive -->|账户禁用| Error3[提示账户已禁用]
    Error3 --> End([结束])
    CheckActive -->|账户正常| GenerateToken[生成JWT Token]
    GenerateToken --> RecordLogin[记录登录信息和IP]
    RecordLogin --> ReturnToken[返回Token和用户信息]
    ReturnToken --> SaveLocal[保存Token到本地存储]
    SaveLocal --> UpdateStore[更新Pinia状态]
    UpdateStore --> Redirect[跳转到首页]
    Redirect --> End
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
    style Error1 fill:#ffe1e1
    style Error2 fill:#ffe1e1
    style Error3 fill:#ffe1e1
```

### 3.2 企业信息查询流程

```mermaid
flowchart TD
    Start([开始]) --> CheckAuth{检查用户认证}
    CheckAuth -->|未登录| RedirectLogin[跳转到登录页]
    RedirectLogin --> End([结束])
    CheckAuth -->|已登录| ShowSearch[显示搜索界面]
    ShowSearch --> InputSearch[输入搜索条件]
    InputSearch --> SelectFilter[选择筛选条件]
    SelectFilter --> SendQuery[发送查询请求]
    SendQuery --> QueryDB[(查询数据库)]
    QueryDB --> CheckResult{是否有结果}
    CheckResult -->|无结果| ShowEmpty[显示无数据提示]
    ShowEmpty --> InputSearch
    CheckResult -->|有结果| FormatData[格式化数据]
    FormatData --> Pagination[分页处理]
    Pagination --> DisplayList[显示企业列表]
    DisplayList --> UserAction{用户操作}
    UserAction -->|查看详情| ShowDetail[显示企业详情]
    UserAction -->|导出数据| ExportData[导出Excel]
    UserAction -->|重新搜索| InputSearch
    UserAction -->|翻页| Pagination
    ShowDetail --> End
    ExportData --> End
    ShowEmpty --> End
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
```

### 3.3 风险评估流程

```mermaid
flowchart TD
    Start([开始]) --> SelectCompany[选择要评估的企业]
    SelectCompany --> GetCompanyInfo[获取企业基本信息]
    GetCompanyInfo --> GetCaseInfo[获取案件信息]
    GetCaseInfo --> GetRiskIndicator[获取风险指标]
    GetRiskIndicator --> CheckData{数据是否完整}
    CheckData -->|数据不足| ShowWarning[显示数据不足警告]
    ShowWarning --> ConfirmContinue{是否继续评估}
    ConfirmContinue -->|取消| End([结束])
    ConfirmContinue -->|继续| Calculate
    CheckData -->|数据完整| Calculate[计算风险得分]
    
    Calculate --> CalcCase[计算立案次数得分]
    CalcCase --> CalcAmount[计算涉案金额得分]
    CalcAmount --> CalcExecution[计算执行记录得分]
    CalcExecution --> CalcJudgment[计算裁判结果得分]
    CalcJudgment --> WeightedSum[加权求和总分]
    
    WeightedSum --> DetermineLevel{确定风险等级}
    DetermineLevel -->|0-40分| SetLow[低风险]
    DetermineLevel -->|41-70分| SetMedium[中风险]
    DetermineLevel -->|71-100分| SetHigh[高风险]
    
    SetLow --> GenSuggestion1[建议授信]
    SetMedium --> GenSuggestion2[谨慎授信]
    SetHigh --> GenSuggestion3[暂缓授信]
    
    GenSuggestion1 --> GenReport[生成评估报告]
    GenSuggestion2 --> GenReport
    GenSuggestion3 --> GenReport
    
    GenReport --> SaveDB[(保存到数据库)]
    SaveDB --> DisplayResult[显示评估结果]
    DisplayResult --> UserChoice{用户选择}
    UserChoice -->|导出报告| ExportPDF[导出PDF报告]
    UserChoice -->|查看详情| ShowDetails[显示详细报告]
    UserChoice -->|返回| End
    
    ExportPDF --> End
    ShowDetails --> End
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
    style SetLow fill:#d4edda
    style SetMedium fill:#fff3cd
    style SetHigh fill:#f8d7da
```

### 3.4 数据导入流程

```mermaid
flowchart TD
    Start([开始]) --> CheckAdmin{检查管理员权限}
    CheckAdmin -->|非管理员| Error1[显示权限不足]
    Error1 --> End([结束])
    CheckAdmin -->|是管理员| SelectFile[选择Excel文件]
    SelectFile --> UploadFile[上传文件]
    UploadFile --> ValidateFile{验证文件格式}
    ValidateFile -->|格式错误| Error2[显示格式错误]
    Error2 --> SelectFile
    ValidateFile -->|格式正确| ParseFile[解析Excel文件]
    ParseFile --> ValidateData{验证数据}
    
    ValidateData -->|有错误| ShowErrors[显示错误列表]
    ShowErrors --> UserDecision{用户决定}
    UserDecision -->|修改文件| SelectFile
    UserDecision -->|跳过错误行| ProcessValid
    UserDecision -->|取消导入| End
    
    ValidateData -->|数据正确| ProcessValid[处理有效数据]
    ProcessValid --> CheckDuplicate{检查重复数据}
    CheckDuplicate -->|有重复| ShowDuplicate[显示重复记录]
    ShowDuplicate --> ChooseAction{选择处理方式}
    ChooseAction -->|跳过| FilterDuplicate[过滤重复数据]
    ChooseAction -->|覆盖| UpdateExisting[更新现有数据]
    ChooseAction -->|取消| End
    
    CheckDuplicate -->|无重复| BatchInsert
    FilterDuplicate --> BatchInsert[批量插入数据库]
    UpdateExisting --> BatchInsert
    
    BatchInsert --> Transaction{事务处理}
    Transaction -->|失败| Rollback[回滚事务]
    Rollback --> Error3[显示导入失败]
    Error3 --> End
    
    Transaction -->|成功| Commit[提交事务]
    Commit --> UpdateCache[更新缓存]
    UpdateCache --> GenReport[生成导入报告]
    GenReport --> ShowSuccess[显示导入成功]
    ShowSuccess --> End
    
    style Start fill:#e1f5ff
    style End fill:#e1f5ff
    style Error1 fill:#ffe1e1
    style Error2 fill:#ffe1e1
    style Error3 fill:#ffe1e1
    style ShowSuccess fill:#d4edda
```

### 3.5 系统整体架构

```mermaid
flowchart LR
    subgraph 前端层
        Browser[浏览器]
        Vue[Vue.js应用]
        Router[Vue Router]
        Store[Pinia状态管理]
        UI[Element Plus UI]
    end
    
    subgraph API层
        Gateway[API网关]
        Auth[JWT认证]
    end
    
    subgraph 业务层
        UserService[用户服务]
        CompanyService[企业服务]
        RiskService[风险评估服务]
        PermService[权限服务]
    end
    
    subgraph 数据层
        MySQL[(MySQL数据库)]
        Redis[(Redis缓存)]
        Celery[Celery任务队列]
    end
    
    Browser --> Vue
    Vue --> Router
    Vue --> Store
    Vue --> UI
    
    Vue --> Gateway
    Gateway --> Auth
    Auth --> UserService
    Auth --> CompanyService
    Auth --> RiskService
    Auth --> PermService
    
    UserService --> MySQL
    CompanyService --> MySQL
    RiskService --> MySQL
    PermService --> MySQL
    
    UserService --> Redis
    CompanyService --> Redis
    RiskService --> Redis
    
    RiskService --> Celery
    CompanyService --> Celery
    
    style Browser fill:#e1f5ff
    style MySQL fill:#fff3cd
    style Redis fill:#f8d7da
```

### 3.6 风险评估算法

```mermaid
flowchart TD
    Start([输入企业数据]) --> GetIndicators[获取风险指标]
    
    GetIndicators --> Process1[处理立案数据]
    Process1 --> Score1{立案次数评分}
    Score1 -->|近1年0次| S1_100[100分]
    Score1 -->|近1年1-2次| S1_80[80分]
    Score1 -->|近1年3-5次| S1_60[60分]
    Score1 -->|近1年>5次| S1_40[40分]
    
    S1_100 --> Weight1[权重25%]
    S1_80 --> Weight1
    S1_60 --> Weight1
    S1_40 --> Weight1
    
    GetIndicators --> Process2[处理涉案金额]
    Process2 --> Score2{金额评分}
    Score2 -->|<10万| S2_100[100分]
    Score2 -->|10-50万| S2_80[80分]
    Score2 -->|50-100万| S2_60[60分]
    Score2 -->|>100万| S2_40[40分]
    
    S2_100 --> Weight2[权重30%]
    S2_80 --> Weight2
    S2_60 --> Weight2
    S2_40 --> Weight2
    
    GetIndicators --> Process3[处理执行记录]
    Process3 --> Score3{执行次数评分}
    Score3 -->|0次| S3_100[100分]
    Score3 -->|1-2次| S3_70[70分]
    Score3 -->|>2次| S3_40[40分]
    
    S3_100 --> Weight3[权重25%]
    S3_70 --> Weight3
    S3_40 --> Weight3
    
    GetIndicators --> Process4[处理裁判结果]
    Process4 --> Score4{裁判次数评分}
    Score4 -->|0次| S4_100[100分]
    Score4 -->|1-3次| S4_75[75分]
    Score4 -->|>3次| S4_50[50分]
    
    S4_100 --> Weight4[权重20%]
    S4_75 --> Weight4
    S4_50 --> Weight4
    
    Weight1 --> Sum[加权求和]
    Weight2 --> Sum
    Weight3 --> Sum
    Weight4 --> Sum
    
    Sum --> FinalScore[最终得分]
    FinalScore --> Level{风险等级判定}
    Level -->|>=80分| Low[低风险 - 建议授信]
    Level -->|60-79分| Medium[中风险 - 谨慎授信]
    Level -->|<60分| High[高风险 - 暂缓授信]
    
    Low --> Output([输出评估结果])
    Medium --> Output
    High --> Output
    
    style Start fill:#e1f5ff
    style Output fill:#e1f5ff
    style Low fill:#d4edda
    style Medium fill:#fff3cd
    style High fill:#f8d7da
```

---


