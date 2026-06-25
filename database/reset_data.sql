-- 清空表数据
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE user_answer_details;
TRUNCATE TABLE user_answers;
TRUNCATE TABLE exam_questions;
TRUNCATE TABLE questions;
TRUNCATE TABLE exams;
TRUNCATE TABLE users;
SET FOREIGN_KEY_CHECKS = 1;

-- 设置连接字符集
SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

-- 重新插入数据
INSERT INTO users (username, password_hash, nickname, email, role) VALUES
('admin', '$2b$12$DP9Z/JeQXwdv1yxtv83tkes56/BGbirIPUmXYOz9w7Or4F.VftJJa', '系统管理员', 'admin@groupitem.com', 'admin');

INSERT INTO exams (id, title, description, time_limit, total_score, pass_score, max_attempts, status, is_open, created_by) VALUES
(1, 'Python基础知识测验', '涵盖Python基础语法、数据类型、函数定义等知识点。适合初学者自测。', 30, 100, 60, 3, 'published', 1, 1),
(2, 'Web前端开发考试', 'HTML/CSS/JavaScript综合测试，考察前端开发核心能力。', 60, 100, 60, 1, 'published', 0, 1),
(3, '数据库原理期中测试', 'SQL语法、数据库设计、索引优化等内容的综合测试。', 45, 50, 30, 2, 'published', 1, 1);

INSERT INTO questions (id, question_type, content, option_a, option_b, option_c, option_d, answer, score, explanation) VALUES
(1, 'single', 'Python中哪个关键字用于定义函数？', 'function', 'def', 'func', 'define', 'B', 5, 'Python使用def关键字定义函数'),
(2, 'single', 'Python中以下哪个不是合法的变量名？', 'my_var', '_count', '2nd_value', '__init__', 'C', 5, '变量名不能以数字开头'),
(3, 'multiple', '以下哪些是Python的内置数据类型？', 'list', 'dict', 'array', 'tuple', 'ABD', 10, 'list、dict、tuple是Python内置类型'),
(4, 'single', 'Python中用于循环遍历的关键字是？', 'while', 'for', 'loop', 'repeat', 'B', 5, 'Python使用for关键字进行遍历循环'),
(5, 'multiple', '以下哪些是Python的合法运算符？', '**', '//', '++', '%', 'ABD', 10, '**(幂运算)、//(整除)、%(取模)是合法运算符'),
(6, 'single', 'HTTP状态码200表示什么？', '未找到', '服务器错误', '请求成功', '重定向', 'C', 5, 'HTTP 200 OK表示请求成功'),
(7, 'single', 'HTML中用于定义超链接的标签是？', '<link>', '<a>', '<href>', '<url>', 'B', 5, '<a>标签用于定义超链接'),
(8, 'multiple', '以下哪些是JavaScript的基本数据类型？', 'String', 'Number', 'Array', 'Boolean', 'ABD', 10, 'String、Number、Boolean是基本类型'),
(9, 'single', 'CSS中设置元素外边距的属性是？', 'padding', 'border', 'margin', 'outline', 'C', 5, 'margin设置外边距，padding设置内边距'),
(10, 'single', 'Vue.js中用于双向数据绑定的指令是？', 'v-bind', 'v-on', 'v-model', 'v-show', 'C', 5, 'v-model指令用于创建双向数据绑定'),
(11, 'single', 'SQL中用于查询数据的关键字是？', 'GET', 'SELECT', 'FIND', 'QUERY', 'B', 5, 'SELECT语句用于从数据库中查询数据'),
(12, 'single', 'MySQL中默认使用的端口号是？', '3306', '5432', '27017', '6379', 'A', 5, 'MySQL默认端口3306'),
(13, 'multiple', '以下哪些是SQL的聚合函数？', 'COUNT', 'SUM', 'COLLECT', 'AVG', 'ABD', 10, 'COUNT、SUM、AVG是聚合函数'),
(14, 'single', 'SQL中用于删除表的语句是？', 'DELETE TABLE', 'REMOVE TABLE', 'DROP TABLE', 'DESTROY TABLE', 'C', 5, 'DROP TABLE用于删除整个表结构'),
(15, 'single', '数据库中用于保证数据完整性的约束是？', 'INDEX', 'VIEW', 'TRIGGER', 'FOREIGN KEY', 'D', 5, 'FOREIGN KEY外键约束用于维护引用完整性');

INSERT INTO exam_questions (exam_id, question_id, sort_order) VALUES
(1, 1, 1), (1, 2, 2), (1, 3, 3), (1, 4, 4), (1, 5, 5),
(2, 6, 1), (2, 7, 2), (2, 8, 3), (2, 9, 4), (2, 10, 5),
(3, 11, 1), (3, 12, 2), (3, 13, 3), (3, 14, 4), (3, 15, 5);
