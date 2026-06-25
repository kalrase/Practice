-- GroupItem Database Schema
-- Migration 001: Create initial tables
-- See database/init.sql for the full initialization script with seed data.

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

CREATE TABLE IF NOT EXISTS `user_answers` (
    `id`             INT AUTO_INCREMENT PRIMARY KEY,
    `user_id`        INT          DEFAULT NULL COMMENT '用户ID, 开放模式下为NULL',
    `exam_id`        INT          NOT NULL COMMENT '考试ID',
    `participant_name` VARCHAR(100) DEFAULT NULL COMMENT '参与者姓名(开放模式)',
    `score`          INT          NOT NULL DEFAULT 0 COMMENT '得分',
    `total_score`    INT          NOT NULL DEFAULT 0 COMMENT '试卷总分',
    `correct_count`  INT          NOT NULL DEFAULT 0 COMMENT '答对题数',
    `wrong_count`    INT          NOT NULL DEFAULT 0 COMMENT '答错题数',
    `accuracy`       DECIMAL(5,2) NOT NULL DEFAULT 0.00 COMMENT '正确率(百分比)',
    `is_passed`      TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '是否通过',
    `duration`       INT          DEFAULT NULL COMMENT '答题用时(秒)',
    `started_at`     DATETIME     DEFAULT NULL COMMENT '开始答题时间',
    `submitted_at`   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX `idx_user_id` (`user_id`),
    INDEX `idx_exam_id` (`exam_id`),
    INDEX `idx_submitted_at` (`submitted_at`),
    INDEX `idx_user_exam` (`user_id`, `exam_id`),
    CONSTRAINT `fk_ua_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_ua_exam` FOREIGN KEY (`exam_id`) REFERENCES `exams`(`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户答题记录表';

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
