-- ============================================================
-- GroupItem - 在线考试系统 数据库初始化脚本
-- 适用 MySQL 8.0+
-- ============================================================

-- 设置连接字符集
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;
SET character_set_connection=utf8mb4;

-- 1. 创建数据库
CREATE DATABASE IF NOT EXISTS `groupitem` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `groupitem`;

-- ============================================================
-- 2. 创建表结构
-- ============================================================

-- ------------------------------------------------------------
-- 用户表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `users` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `username`       VARCHAR(50)  NOT NULL COMMENT '用户名',
    `password_hash`  VARCHAR(255) NOT NULL COMMENT '密码哈希(bcrypt)',
    `nickname`       VARCHAR(100) DEFAULT NULL COMMENT '昵称',
    `email`          VARCHAR(200) DEFAULT NULL COMMENT '邮箱',
    `phone`          VARCHAR(20)  DEFAULT NULL COMMENT '手机号',
    `avatar`         VARCHAR(500) DEFAULT NULL COMMENT '头像URL',
    `role`           VARCHAR(20)  NOT NULL DEFAULT 'student' COMMENT '角色: admin/teacher/student',
    `is_active`      TINYINT(1)   NOT NULL DEFAULT 1 COMMENT '是否启用: 1=启用 0=禁用',
    `last_login_at`  DATETIME     DEFAULT NULL COMMENT '最后登录时间',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX `idx_username` (`username`),
    INDEX `idx_role` (`role`),
    INDEX `idx_is_active` (`is_active`),
    INDEX `idx_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ------------------------------------------------------------
-- 题目表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `questions` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `question_type`  VARCHAR(10)  NOT NULL COMMENT '题目类型: single/multiple',
    `content`        TEXT         NOT NULL COMMENT '题目内容',
    `option_a`       VARCHAR(500) NOT NULL COMMENT '选项A',
    `option_b`       VARCHAR(500) NOT NULL COMMENT '选项B',
    `option_c`       VARCHAR(500) DEFAULT NULL COMMENT '选项C',
    `option_d`       VARCHAR(500) DEFAULT NULL COMMENT '选项D',
    `option_e`       VARCHAR(500) DEFAULT NULL COMMENT '选项E',
    `option_f`       VARCHAR(500) DEFAULT NULL COMMENT '选项F',
    `answer`         VARCHAR(10)  NOT NULL COMMENT '正确答案, 如 A / ABD',
    `score`          INT          NOT NULL DEFAULT 1 COMMENT '分值',
    `explanation`    TEXT         DEFAULT NULL COMMENT '答案解析',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_question_type` (`question_type`),
    INDEX `idx_content` (`content`(100))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='题目表';

-- ------------------------------------------------------------
-- 考试/试卷表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `exams` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `title`          VARCHAR(200) NOT NULL COMMENT '考试标题',
    `description`    TEXT         DEFAULT NULL COMMENT '考试说明',
    `time_limit`     INT          DEFAULT NULL COMMENT '限时(分钟), NULL表示不限时',
    `total_score`    INT          NOT NULL DEFAULT 100 COMMENT '试卷总分',
    `pass_score`     INT          NOT NULL DEFAULT 60 COMMENT '及格分数',
    `max_attempts`   INT          NOT NULL DEFAULT 1 COMMENT '最大答题次数',
    `status`         VARCHAR(20)  NOT NULL DEFAULT 'draft' COMMENT '状态: draft/published/closed',
    `is_open`        TINYINT(1)   NOT NULL DEFAULT 1 COMMENT '是否开放模式(无需登录)',
    `is_active`      TINYINT(1)   NOT NULL DEFAULT 1 COMMENT '是否启用',
    `start_time`     DATETIME     DEFAULT NULL COMMENT '考试开始时间',
    `end_time`       DATETIME     DEFAULT NULL COMMENT '考试结束时间',
    `created_by`     INT          DEFAULT NULL COMMENT '创建者用户ID',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_status` (`status`),
    INDEX `idx_is_active` (`is_active`),
    INDEX `idx_created_by` (`created_by`),
    CONSTRAINT `fk_exam_creator` FOREIGN KEY (`created_by`) REFERENCES `users`(`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='考试/试卷表';

-- ------------------------------------------------------------
-- 考试-题目关联表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `exam_questions` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `exam_id`        INT NOT NULL COMMENT '考试ID',
    `question_id`    INT NOT NULL COMMENT '题目ID',
    `sort_order`     INT NOT NULL DEFAULT 0 COMMENT '题目排序序号',
    `created_at`     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE INDEX `idx_exam_question` (`exam_id`, `question_id`),
    INDEX `idx_question` (`question_id`),
    CONSTRAINT `fk_eq_exam`     FOREIGN KEY (`exam_id`)     REFERENCES `exams`(`id`)     ON DELETE CASCADE,
    CONSTRAINT `fk_eq_question` FOREIGN KEY (`question_id`) REFERENCES `questions`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='考试-题目关联表';

-- ------------------------------------------------------------
-- 用户答题记录表(每次考试提交生成一条记录)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user_answers` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`        INT          DEFAULT NULL COMMENT '用户ID, 开放模式下为NULL',
    `exam_id`        INT          NOT NULL COMMENT '考试ID',
    `session_id`     VARCHAR(64)  DEFAULT NULL COMMENT '答题会话ID',
    `username`       VARCHAR(50)  DEFAULT NULL COMMENT '用户名(开放模式)',
    `participant_name` VARCHAR(100) DEFAULT NULL COMMENT '参与者姓名(开放模式)',
    `score`          INT          NOT NULL DEFAULT 0 COMMENT '得分',
    `total_score`    INT          NOT NULL DEFAULT 0 COMMENT '试卷总分',
    `correct_count`  INT          NOT NULL DEFAULT 0 COMMENT '答对题数',
    `wrong_count`    INT          NOT NULL DEFAULT 0 COMMENT '答错题数',
    `accuracy`       DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT '正确率(百分比)',
    `is_passed`      TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '是否通过',
    `duration`       INT          DEFAULT NULL COMMENT '答题用时(秒)',
    `started_at`     DATETIME     DEFAULT NULL COMMENT '开始答题时间',
    `submitted_at`   DATETIME     NULL COMMENT '提交时间',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_exam_id` (`exam_id`),
    INDEX `idx_submitted_at` (`submitted_at`),
    INDEX `idx_user_exam` (`user_id`, `exam_id`),
    CONSTRAINT `fk_ua_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_ua_exam` FOREIGN KEY (`exam_id`) REFERENCES `exams`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户答题记录表';

-- ------------------------------------------------------------
-- 用户答题详情表(每道题的作答记录)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user_answer_details` (
    `id`              INT AUTO_INCREMENT PRIMARY KEY,
    `user_answer_id`  INT          NOT NULL COMMENT '答题记录ID',
    `question_id`     INT          NOT NULL COMMENT '题目ID',
    `user_answer`     VARCHAR(20)  DEFAULT NULL COMMENT '用户答案, 如 A / ABD, NULL表示未作答',
    `is_correct`      TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '是否正确: 1=正确 0=错误',
    `score_earned`    INT          NOT NULL DEFAULT 0 COMMENT '获得分数',
    `created_at`      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_user_answer_id` (`user_answer_id`),
    INDEX `idx_question_id` (`question_id`),
    CONSTRAINT `fk_uad_user_answer` FOREIGN KEY (`user_answer_id`) REFERENCES `user_answers`(`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_uad_question`    FOREIGN KEY (`question_id`)    REFERENCES `questions`(`id`)  ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户答题详情表';

-- ============================================================
-- 3. 创建视图
-- ============================================================

-- ------------------------------------------------------------
-- 用户统计视图: 汇总每个用户的答题次数、平均分、通过率
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW `v_user_stats` AS
SELECT
    u.id                                          AS user_id,
    u.username,
    u.nickname,
    u.role,
    COUNT(ua.id)                                  AS exam_count,
    ROUND(AVG(ua.score), 1)                       AS avg_score,
    MAX(ua.score)                                 AS max_score,
    MIN(ua.score)                                 AS min_score,
    ROUND(AVG(ua.accuracy), 1)                    AS avg_accuracy,
    ROUND(
        IF(COUNT(ua.id) > 0,
           SUM(CASE WHEN ua.is_passed = 1 THEN 1 ELSE 0 END) / COUNT(ua.id) * 100,
           0
        ), 1
    )                                             AS pass_rate,
    MAX(ua.submitted_at)                          AS last_exam_at
FROM `users` u
LEFT JOIN `user_answers` ua ON ua.user_id = u.id
GROUP BY u.id, u.username, u.nickname, u.role;

-- ------------------------------------------------------------
-- 试卷统计视图: 汇总每份试卷的答题人数、平均分、通过率
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW `v_exam_stats` AS
SELECT
    e.id                                           AS exam_id,
    e.title,
    e.status,
    e.total_score,
    e.pass_score,
    e.time_limit,
    COUNT(DISTINCT eq.question_id)                 AS question_count,
    COUNT(ua.id)                                   AS submit_count,
    ROUND(AVG(ua.score), 1)                        AS avg_score,
    MAX(ua.score)                                  AS max_score,
    MIN(ua.score)                                  AS min_score,
    ROUND(AVG(ua.accuracy), 1)                     AS avg_accuracy,
    ROUND(
        IF(COUNT(ua.id) > 0,
           SUM(CASE WHEN ua.is_passed = 1 THEN 1 ELSE 0 END) / COUNT(ua.id) * 100,
           0
        ), 1
    )                                              AS pass_rate
FROM `exams` e
LEFT JOIN `exam_questions` eq ON eq.exam_id = e.id
LEFT JOIN `user_answers` ua  ON ua.exam_id = e.id
GROUP BY e.id, e.title, e.status, e.total_score, e.pass_score, e.time_limit;

-- ============================================================
-- 4. 插入默认数据
-- ============================================================

-- ------------------------------------------------------------
-- 默认管理员账号
-- 用户名: admin  密码: admin123 (bcrypt 哈希)
-- ------------------------------------------------------------
INSERT INTO `users` (`username`, `password_hash`, `nickname`, `email`, `role`)
VALUES (
    'admin',
    '$2b$12$DP9Z/JeQXwdv1yxtv83tkes56/BGbirIPUmXYOz9w7Or4F.VftJJa',
    '系统管理员',
    'admin@groupitem.com',
    'admin'
) ON DUPLICATE KEY UPDATE `username` = `username`;

-- ------------------------------------------------------------
-- 示例试卷
-- ------------------------------------------------------------
INSERT INTO `exams` (`id`, `title`, `description`, `time_limit`, `total_score`, `pass_score`, `max_attempts`, `status`, `is_open`, `created_by`)
VALUES
    (1, 'Python基础知识测验', '涵盖Python基础语法、数据类型、函数定义等知识点。适合初学者自测。', 30, 100, 60, 3, 'published', 1, 1),
    (2, 'Web前端开发考试', 'HTML/CSS/JavaScript综合测试，考察前端开发核心能力。', 60, 100, 60, 1, 'published', 0, 1),
    (3, '数据库原理期中测试', 'SQL语法、数据库设计、索引优化等内容的综合测试。', 45, 50, 30, 2, 'published', 1, 1)
ON DUPLICATE KEY UPDATE `title` = `title`;

-- ------------------------------------------------------------
-- 示例题目
-- ------------------------------------------------------------
INSERT INTO `questions` (`id`, `question_type`, `content`, `option_a`, `option_b`, `option_c`, `option_d`, `answer`, `score`, `explanation`)
VALUES
    -- Python基础 (试卷1)
    (1, 'single',  'Python中哪个关键字用于定义函数？', 'function', 'def', 'func', 'define', 'B', 5, 'Python使用 def 关键字定义函数，例如 def my_func():'),
    (2, 'single',  'Python中以下哪个不是合法的变量名？', 'my_var', '_count', '2nd_value', '__init__', 'C', 5, '变量名不能以数字开头，2nd_value 是非法变量名'),
    (3, 'multiple', '以下哪些是Python的内置数据类型？', 'list', 'dict', 'array', 'tuple', 'ABD', 10, 'list、dict、tuple 是Python内置类型，array 需要导入 numpy 模块'),
    (4, 'single',  'Python中用于循环遍历的关键字是？', 'while', 'for', 'loop', 'repeat', 'B', 5, 'Python使用 for 关键字进行遍历循环，例如 for i in range(10):'),
    (5, 'multiple', '以下哪些是Python的合法运算符？', '**', '//', '++', '%', 'ABD', 10, '**(幂运算)、//(整除)、%(取模)是合法运算符，Python不支持 ++ 运算符'),

    -- Web前端 (试卷2)
    (6, 'single',  'HTTP状态码200表示什么？', '未找到', '服务器错误', '请求成功', '重定向', 'C', 5, 'HTTP 200 OK 表示请求成功'),
    (7, 'single',  'HTML中用于定义超链接的标签是？', '<link>', '<a>', '<href>', '<url>', 'B', 5, '<a> 标签用于定义超链接，配合 href 属性使用'),
    (8, 'multiple', '以下哪些是JavaScript的基本数据类型？', 'String', 'Number', 'Array', 'Boolean', 'ABD', 10, 'String、Number、Boolean 是基本类型，Array 是引用类型'),
    (9, 'single',  'CSS中设置元素外边距的属性是？', 'padding', 'border', 'margin', 'outline', 'C', 5, 'margin 设置外边距，padding 设置内边距'),
    (10, 'single', 'Vue.js中用于双向数据绑定的指令是？', 'v-bind', 'v-on', 'v-model', 'v-show', 'C', 5, 'v-model 指令用于在表单元素上创建双向数据绑定'),

    -- 数据库 (试卷3)
    (11, 'single', 'SQL中用于查询数据的关键字是？', 'GET', 'SELECT', 'FIND', 'QUERY', 'B', 5, 'SELECT 语句用于从数据库中查询数据'),
    (12, 'single', 'MySQL中默认使用的端口号是？', '3306', '5432', '27017', '6379', 'A', 5, 'MySQL默认端口3306，PostgreSQL默认5432，MongoDB默认27017，Redis默认6379'),
    (13, 'multiple', '以下哪些是SQL的聚合函数？', 'COUNT', 'SUM', 'COLLECT', 'AVG', 'ABD', 10, 'COUNT(计数)、SUM(求和)、AVG(平均值)是聚合函数，COLLECT不是SQL标准函数'),
    (14, 'single', 'SQL中用于删除表的语句是？', 'DELETE TABLE', 'REMOVE TABLE', 'DROP TABLE', 'DESTROY TABLE', 'C', 5, 'DROP TABLE 用于删除整个表结构，DELETE FROM 用于删除表中的数据'),
    (15, 'single', '数据库中用于保证数据完整性的约束是？', 'INDEX', 'VIEW', 'TRIGGER', 'FOREIGN KEY', 'D', 5, 'FOREIGN KEY 外键约束用于维护表之间的引用完整性')
ON DUPLICATE KEY UPDATE `content` = `content`;

-- ------------------------------------------------------------
-- 考试-题目关联
-- ------------------------------------------------------------
INSERT INTO `exam_questions` (`exam_id`, `question_id`, `sort_order`)
VALUES
    -- 试卷1: Python基础知识测验 (题目1-5)
    (1, 1,  1),
    (1, 2,  2),
    (1, 3,  3),
    (1, 4,  4),
    (1, 5,  5),
    -- 试卷2: Web前端开发考试 (题目6-10)
    (2, 6,  1),
    (2, 7,  2),
    (2, 8,  3),
    (2, 9,  4),
    (2, 10, 5),
    -- 试卷3: 数据库原理期中测试 (题目11-15)
    (3, 11, 1),
    (3, 12, 2),
    (3, 13, 3),
    (3, 14, 4),
    (3, 15, 5)
ON DUPLICATE KEY UPDATE `sort_order` = VALUES(`sort_order`);

-- ------------------------------------------------------------
-- 错题本表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `wrong_questions` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`        INT NOT NULL COMMENT '用户ID',
    `question_id`    INT NOT NULL COMMENT '题目ID',
    `exam_id`        INT NOT NULL COMMENT '试卷ID',
    `user_answer`    VARCHAR(20) DEFAULT NULL COMMENT '用户答案',
    `created_at`     DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_user_question` (`user_id`, `question_id`),
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`question_id`) REFERENCES `questions`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`exam_id`) REFERENCES `exams`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='错题本表';

-- ------------------------------------------------------------
-- 收藏题目表
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `favorite_questions` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`        INT NOT NULL COMMENT '用户ID',
    `question_id`    INT NOT NULL COMMENT '题目ID',
    `created_at`     DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    UNIQUE KEY `uk_user_question` (`user_id`, `question_id`),
    FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE CASCADE,
    FOREIGN KEY (`question_id`) REFERENCES `questions`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='收藏题目表';

-- ============================================================
-- 完成
-- ============================================================
SELECT 'Database initialization completed successfully!' AS message;
