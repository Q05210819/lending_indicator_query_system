# ER图 (Entity-Relationship Diagram)

## 借贷指标查询系统数据库ER图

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

## 实体说明

### 核心实体

1. **User (用户)**
   - 系统用户信息
   - 支持管理员和普通用户角色
   - 关联用户资料、权限、评估记录

2. **Company (企业)**
   - 企业基本信息
   - 包含注册信息、地址、坐标等
   - 关联案件信息、风险指标、评估记录

3. **CaseInfo (案件信息)**
   - 企业涉及的司法案件
   - 记录案号、案由、涉案金额等
   - 多对一关联企业

4. **RiskIndicator (风险指标)**
   - 企业风险统计指标
   - 按1年、2年、3年维度统计
   - 一对一关联企业

5. **RiskAssessment (风险评估)**
   - 风险评估记录
   - 包含评分、等级、建议
   - 关联企业和评估人

6. **CompanyRatingBasis (评级基础数据)**
   - 企业评级的基础数据
   - 用于风险评估计算
   - 一对一关联企业

### 关系说明

- User 与 UserProfile: 一对一关系
- User 与 RiskAssessment: 一对多关系（一个用户可创建多个评估）
- Company 与 CaseInfo: 一对多关系（一个企业可有多个案件）
- Company 与 RiskIndicator: 一对一关系
- Company 与 RiskAssessment: 一对多关系（一个企业可被多次评估）
- Company 与 CompanyRatingBasis: 一对一关系
