-- ============================================
-- 借贷指标查询系统 - 数据库初始化脚本
-- 数据库: MySQL 8.0+
-- 字符集: utf8mb4
-- ============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS lending_system 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE lending_system;

-- ============================================
-- 用户管理模块
-- ============================================

-- 用户表
CREATE TABLE IF NOT EXISTS `sys_user` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `password` VARCHAR(128) NOT NULL COMMENT '密码',
    `last_login` DATETIME(6) NULL COMMENT '最后登录时间',
    `is_superuser` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否超级用户',
    `username` VARCHAR(150) NOT NULL UNIQUE COMMENT '用户名',
    `first_name` VARCHAR(150) NOT NULL DEFAULT '' COMMENT '名',
    `last_name` VARCHAR(150) NOT NULL DEFAULT '' COMMENT '姓',
    `email` VARCHAR(254) NOT NULL UNIQUE COMMENT '邮箱',
    `phone` VARCHAR(11) NULL COMMENT '手机号',
    `role` VARCHAR(20) NOT NULL DEFAULT 'user' COMMENT '角色: admin-管理员, user-普通用户',
    `is_staff` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否员工',
    `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '账户状态',
    `last_login_ip` VARCHAR(39) NULL COMMENT '最后登录IP',
    `date_joined` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '加入时间',
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间',
    `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6) COMMENT '更新时间',
    INDEX `idx_created_at` (`created_at`),
    INDEX `idx_email` (`email`),
    INDEX `idx_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- 用户资料表
CREATE TABLE IF NOT EXISTS `sys_user_profile` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `user_id` BIGINT NOT NULL UNIQUE COMMENT '用户ID',
    `avatar` VARCHAR(255) NULL COMMENT '头像',
    `department` VARCHAR(100) NULL COMMENT '部门',
    `position` VARCHAR(100) NULL COMMENT '职位',
    FOREIGN KEY (`user_id`) REFERENCES `sys_user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户资料表';

-- ============================================
-- 权限管理模块
-- ============================================

-- 菜单表
CREATE TABLE IF NOT EXISTS `sys_menu` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL COMMENT '菜单名称',
    `path` VARCHAR(255) NOT NULL COMMENT '路由路径',
    `icon` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '图标',
    `parent_id` BIGINT NULL COMMENT '父菜单ID',
    `sort_order` INT NOT NULL DEFAULT 0 COMMENT '排序',
    `is_external` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否外部链接',
    `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否启用',
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间',
    INDEX `idx_parent_id` (`parent_id`),
    INDEX `idx_sort_order` (`sort_order`),
    FOREIGN KEY (`parent_id`) REFERENCES `sys_menu`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='菜单表';

-- 用户组表
CREATE TABLE IF NOT EXISTS `sys_user_group` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE COMMENT '组名',
    `description` TEXT NOT NULL DEFAULT '' COMMENT '描述',
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户组表';

-- 用户组-菜单关联表
CREATE TABLE IF NOT EXISTS `sys_user_group_menus` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `usergroup_id` BIGINT NOT NULL COMMENT '用户组ID',
    `menu_id` BIGINT NOT NULL COMMENT '菜单ID',
    UNIQUE KEY `unique_group_menu` (`usergroup_id`, `menu_id`),
    FOREIGN KEY (`usergroup_id`) REFERENCES `sys_user_group`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`menu_id`) REFERENCES `sys_menu`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户组菜单关联表';

-- 用户组-用户关联表
CREATE TABLE IF NOT EXISTS `sys_user_group_users` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `usergroup_id` BIGINT NOT NULL COMMENT '用户组ID',
    `user_id` BIGINT NOT NULL COMMENT '用户ID',
    UNIQUE KEY `unique_group_user` (`usergroup_id`, `user_id`),
    FOREIGN KEY (`usergroup_id`) REFERENCES `sys_user_group`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`user_id`) REFERENCES `sys_user`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户组用户关联表';

-- ============================================
-- 企业信息模块
-- ============================================

-- 企业信息表
CREATE TABLE IF NOT EXISTS `company_info` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    -- 基础标识信息
    `firm_id` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '企业ID',
    `firm_eid` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '企业EID',
    
    -- 企业基本信息
    `name` VARCHAR(255) NOT NULL COMMENT '企业名称',
    `firm_name_sh` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '企业简称',
    `firm_name_en` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '企业英文名称',
    
    -- 统一代码信息
    `credit_code` VARCHAR(50) NOT NULL UNIQUE COMMENT '统一社会信用代码',
    `reg_no` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '注册号',
    `org_no` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '组织机构代码',
    `tax_no` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '税务编号',
    
    -- 企业分类
    `firm_category` VARCHAR(10) NOT NULL DEFAULT '' COMMENT '企业类别: E-企业, P-个体户',
    `firm_type` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '企业类型',
    `firm_type_code` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '企业类型编码',
    `firm_org_type` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '企业组织类型',
    `firm_properties` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '企业性质',
    `firm_scale` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '企业规模',
    
    -- 经营状态
    `ope_status` VARCHAR(10) NOT NULL DEFAULT '' COMMENT '经营状态: 1-在营, 2-注销',
    `status` VARCHAR(50) NOT NULL DEFAULT '在营' COMMENT '企业状态',
    
    -- 法定代表人信息
    `legal_person` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '法定代表人',
    `legal_rep_id` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '法定代表人ID',
    `legal_rep_type` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '法定代表人类型',
    `legal_rep_category` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '法定代表人类别',
    
    -- 注册资本
    `registered_capital` DECIMAL(20, 6) NULL COMMENT '注册资本',
    `reg_cap_cur` VARCHAR(10) NOT NULL DEFAULT 'CNY' COMMENT '注册资本币种',
    `rec_cap` DECIMAL(20, 6) NULL COMMENT '实收资本',
    
    -- 日期信息
    `establishment_date` DATE NULL COMMENT '成立日期',
    `open_date` DATE NULL COMMENT '开业日期',
    `close_date` DATE NULL COMMENT '营业结束日期',
    `cancel_date` DATE NULL COMMENT '注销日期',
    `cancel_reason` TEXT NOT NULL DEFAULT '' COMMENT '注销原因',
    `rev_date` DATE NULL COMMENT '吊销日期',
    `rev_certificates` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '吊销凭证',
    `appr_date` DATE NULL COMMENT '核准日期',
    `ope_period` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '营业期限',
    
    -- 登记机关
    `reg_agency` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '登记机关',
    `reg_agency_area_code` VARCHAR(20) NOT NULL DEFAULT '' COMMENT '登记机关区域代码',
    
    -- 地理位置信息
    `province` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '省份',
    `city` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '城市',
    `district` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '区县',
    `usc_code_area_code` VARCHAR(20) NOT NULL DEFAULT '' COMMENT '信用代码区域代码',
    `ope_addr_code` VARCHAR(20) NOT NULL DEFAULT '' COMMENT '经营地址代码',
    `reg_addr_code` VARCHAR(20) NOT NULL DEFAULT '' COMMENT '注册地址代码',
    
    -- 地址信息
    `ope_address` VARCHAR(500) NOT NULL DEFAULT '' COMMENT '经营地址',
    `reg_address` VARCHAR(500) NOT NULL DEFAULT '' COMMENT '注册地址',
    `address` VARCHAR(500) NOT NULL DEFAULT '' COMMENT '详细地址',
    
    -- 坐标信息
    `bd_longitude` DECIMAL(12, 8) NULL COMMENT '百度经度',
    `bd_latitude` DECIMAL(12, 8) NULL COMMENT '百度纬度',
    `gd_longitude` DECIMAL(12, 8) NULL COMMENT '高德经度',
    `gd_latitude` DECIMAL(12, 8) NULL COMMENT '高德纬度',
    `longitude` DECIMAL(12, 8) NULL COMMENT '经度',
    `latitude` DECIMAL(12, 8) NULL COMMENT '纬度',
    
    -- 行业信息
    `ind_econ_code` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '行业经济代码',
    `ind_econ_name` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '行业经济名称',
    
    -- 经营范围
    `business_scope` TEXT NOT NULL DEFAULT '' COMMENT '经营范围',
    `ope_scope` TEXT NOT NULL DEFAULT '' COMMENT '经营范围详情',
    
    -- 人员信息
    `emp_num` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '员工人数',
    `insured_emp_num` INT NULL COMMENT '参保人数',
    
    -- 上级机构
    `parent_name` VARCHAR(255) NOT NULL DEFAULT '' COMMENT '上级机构名称',
    `parent_type` INT NULL COMMENT '上级机构类型',
    
    -- 企业简介和标识
    `profile` TEXT NOT NULL DEFAULT '' COMMENT '企业简介',
    `logo_url` VARCHAR(500) NOT NULL DEFAULT '' COMMENT '企业Logo地址',
    `firm_name_used` TEXT NOT NULL DEFAULT '' COMMENT '曾用名(JSON格式)',
    
    -- 系统字段
    `is_history` INT NOT NULL DEFAULT 0 COMMENT '是否历史记录',
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间',
    `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6) COMMENT '更新时间',
    
    INDEX `idx_name` (`name`),
    INDEX `idx_credit_code` (`credit_code`),
    INDEX `idx_legal_person` (`legal_person`),
    INDEX `idx_city_district` (`city`, `district`),
    INDEX `idx_establishment_date` (`establishment_date`),
    INDEX `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='企业信息表';

-- 立案信息表
CREATE TABLE IF NOT EXISTS `case_info` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `company_id` BIGINT NOT NULL COMMENT '企业ID',
    `case_number` VARCHAR(100) NOT NULL COMMENT '案号',
    `case_date` DATE NOT NULL COMMENT '立案日期',
    `case_reason` VARCHAR(255) NOT NULL COMMENT '案由',
    `court` VARCHAR(255) NOT NULL COMMENT '法院',
    `role` VARCHAR(20) NOT NULL COMMENT '涉案角色: plaintiff-原告, defendant-被告, third_party-第三人',
    `amount` DECIMAL(15, 2) NULL COMMENT '涉案金额(元)',
    `case_status` VARCHAR(50) NOT NULL DEFAULT '审理中' COMMENT '案件状态',
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间',
    INDEX `idx_company_id` (`company_id`),
    INDEX `idx_case_date` (`case_date`),
    INDEX `idx_case_number` (`case_number`),
    FOREIGN KEY (`company_id`) REFERENCES `company_info`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='立案信息表';

-- 风险指标表
CREATE TABLE IF NOT EXISTS `risk_indicator` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `company_id` BIGINT NOT NULL UNIQUE COMMENT '企业ID',
    
    -- 近1年指标
    `case_count_1y` INT NOT NULL DEFAULT 0 COMMENT '近1年立案次数',
    `case_amount_1y` DECIMAL(15, 2) NOT NULL DEFAULT 0.00 COMMENT '近1年涉案金额',
    `execution_count_1y` INT NOT NULL DEFAULT 0 COMMENT '近1年被执行次数',
    `judgment_count_1y` INT NOT NULL DEFAULT 0 COMMENT '近1年裁判次数',
    
    -- 近2年指标
    `case_count_2y` INT NOT NULL DEFAULT 0 COMMENT '近2年立案次数',
    `case_amount_2y` DECIMAL(15, 2) NOT NULL DEFAULT 0.00 COMMENT '近2年涉案金额',
    `execution_count_2y` INT NOT NULL DEFAULT 0 COMMENT '近2年被执行次数',
    `judgment_count_2y` INT NOT NULL DEFAULT 0 COMMENT '近2年裁判次数',
    
    -- 近3年指标
    `case_count_3y` INT NOT NULL DEFAULT 0 COMMENT '近3年立案次数',
    `case_amount_3y` DECIMAL(15, 2) NOT NULL DEFAULT 0.00 COMMENT '近3年涉案金额',
    `execution_count_3y` INT NOT NULL DEFAULT 0 COMMENT '近3年被执行次数',
    `judgment_count_3y` INT NOT NULL DEFAULT 0 COMMENT '近3年裁判次数',
    
    `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6) COMMENT '更新时间',
    FOREIGN KEY (`company_id`) REFERENCES `company_info`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='风险指标表';

-- 企业评级基础数据表
CREATE TABLE IF NOT EXISTS `company_rating_basis` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `company_id` VARCHAR(100) NOT NULL UNIQUE COMMENT '企业唯一标识',
    `name` VARCHAR(255) NOT NULL COMMENT '企业名称',
    
    -- 裁判次数（近1-3年）
    `cai_1` INT NOT NULL DEFAULT 0 COMMENT '近1年被裁判次数',
    `cai_2` INT NOT NULL DEFAULT 0 COMMENT '近2年被裁判次数',
    `cai_3` INT NOT NULL DEFAULT 0 COMMENT '近3年被裁判次数',
    
    -- 涉案数量（近1-3年）
    `s_an_1` INT NOT NULL DEFAULT 0 COMMENT '近1年涉案数量',
    `s_an_2` INT NOT NULL DEFAULT 0 COMMENT '近2年涉案数量',
    `s_an_3` INT NOT NULL DEFAULT 0 COMMENT '近3年涉案数量',
    
    -- 立案次数（近1-3年）
    `li_an_1` INT NOT NULL DEFAULT 0 COMMENT '近1年立案次数',
    `li_an_2` INT NOT NULL DEFAULT 0 COMMENT '近2年立案次数',
    `li_an_3` INT NOT NULL DEFAULT 0 COMMENT '近3年立案次数',
    
    -- 执行次数（近1-3年）
    `zhi_1` INT NOT NULL DEFAULT 0 COMMENT '近1年被执行次数',
    `zhi_2` INT NOT NULL DEFAULT 0 COMMENT '近2年被执行次数',
    `zhi_3` INT NOT NULL DEFAULT 0 COMMENT '近3年被执行次数',
    
    -- 企业基本信息
    `f_ren` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '法定代表人',
    `zhuce_money` DECIMAL(20, 6) NULL COMMENT '注册资本',
    `jing_fan` TEXT NOT NULL DEFAULT '' COMMENT '经营范围',
    `qiye_type` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '企业类型',
    
    -- 数据行标识
    `id_num` INT NULL COMMENT '数据行标识',
    
    -- 系统字段
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '创建时间',
    `updated_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6) COMMENT '更新时间',
    
    INDEX `idx_company_id` (`company_id`),
    INDEX `idx_name` (`name`),
    INDEX `idx_f_ren` (`f_ren`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='企业评级基础数据表';

-- ============================================
-- 风险评估模块
-- ============================================

-- 风险评估表
CREATE TABLE IF NOT EXISTS `risk_assessment` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `company_id` BIGINT NOT NULL COMMENT '企业ID',
    `assessor_id` BIGINT NULL COMMENT '评估人ID',
    
    `risk_score` DECIMAL(5, 2) NOT NULL COMMENT '风险得分',
    `risk_level` VARCHAR(20) NOT NULL COMMENT '风险等级: low-低风险, medium-中风险, high-高风险',
    `suggestion` VARCHAR(20) NOT NULL COMMENT '放贷建议: approve-建议授信, review-谨慎授信, reject-暂缓授信',
    
    -- 各维度得分
    `case_score` DECIMAL(5, 2) NOT NULL DEFAULT 0.00 COMMENT '立案次数得分',
    `amount_score` DECIMAL(5, 2) NOT NULL DEFAULT 0.00 COMMENT '涉案金额得分',
    `execution_score` DECIMAL(5, 2) NOT NULL DEFAULT 0.00 COMMENT '执行记录得分',
    `judgment_score` DECIMAL(5, 2) NOT NULL DEFAULT 0.00 COMMENT '裁判结果得分',
    
    `report_content` TEXT NOT NULL DEFAULT '' COMMENT '评估报告内容',
    `created_at` DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) COMMENT '评估时间',
    
    INDEX `idx_company_id` (`company_id`),
    INDEX `idx_assessor_id` (`assessor_id`),
    INDEX `idx_created_at` (`created_at`),
    INDEX `idx_risk_level` (`risk_level`),
    FOREIGN KEY (`company_id`) REFERENCES `company_info`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`assessor_id`) REFERENCES `sys_user`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='风险评估表';

-- ============================================
-- 初始化数据
-- ============================================

-- 插入默认管理员用户 (密码: admin123)
INSERT INTO `sys_user` (`username`, `email`, `password`, `role`, `is_staff`, `is_superuser`, `is_active`) 
VALUES ('admin', 'admin@example.com', 'pbkdf2_sha256$600000$placeholder$hash', 'admin', 1, 1, 1);

-- 插入默认菜单
INSERT INTO `sys_menu` (`name`, `path`, `icon`, `parent_id`, `sort_order`) VALUES
('首页', '/dashboard', 'HomeFilled', NULL, 1),
('企业管理', '/companies', 'OfficeBuilding', NULL, 2),
('风险评估', '/risk-assessment', 'Warning', NULL, 3),
('风险报告', '/risk-reports', 'Document', NULL, 4),
('企业地图', '/map', 'Location', NULL, 5),
('数据统计', '/statistics', 'DataAnalysis', NULL, 6),
('系统管理', '/admin', 'Setting', NULL, 7);

-- 插入子菜单
INSERT INTO `sys_menu` (`name`, `path`, `icon`, `parent_id`, `sort_order`) VALUES
('用户管理', '/users', 'User', (SELECT id FROM (SELECT id FROM sys_menu WHERE path='/admin') AS tmp), 1),
('权限管理', '/permissions', 'Lock', (SELECT id FROM (SELECT id FROM sys_menu WHERE path='/admin') AS tmp), 2),
('数据导入', '/data-import', 'Upload', (SELECT id FROM (SELECT id FROM sys_menu WHERE path='/admin') AS tmp), 3);

-- 创建默认用户组
INSERT INTO `sys_user_group` (`name`, `description`) VALUES
('管理员组', '拥有所有权限的管理员组'),
('普通用户组', '普通用户权限组');

-- ============================================
-- 视图和存储过程
-- ============================================

-- 企业风险统计视图
CREATE OR REPLACE VIEW `v_company_risk_stats` AS
SELECT 
    c.id,
    c.name,
    c.credit_code,
    c.legal_person,
    c.city,
    c.district,
    c.establishment_date,
    ri.case_count_1y,
    ri.case_amount_1y,
    ri.execution_count_1y,
    ri.judgment_count_1y,
    CASE 
        WHEN ri.case_count_1y = 0 AND ri.execution_count_1y = 0 THEN 'low'
        WHEN ri.case_count_1y <= 3 AND ri.execution_count_1y <= 1 THEN 'medium'
        ELSE 'high'
    END AS risk_level
FROM company_info c
LEFT JOIN risk_indicator ri ON c.id = ri.company_id
WHERE c.status = '在营';

-- 地区企业统计视图
CREATE OR REPLACE VIEW `v_region_company_stats` AS
SELECT 
    province,
    city,
    district,
    COUNT(*) as company_count,
    SUM(CASE WHEN status = '在营' THEN 1 ELSE 0 END) as active_count,
    SUM(CASE WHEN status != '在营' THEN 1 ELSE 0 END) as inactive_count
FROM company_info
GROUP BY province, city, district;

-- ============================================
-- 完成
-- ============================================