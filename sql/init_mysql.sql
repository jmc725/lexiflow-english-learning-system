-- ============================================================
-- 拾词 LexiFlow · 英语学习系统 · MySQL 8 / TiDB Cloud 建库脚本
-- 运行方式：mysql -u root -p < sql/init_mysql.sql
-- 或在 TiDB Cloud 控制台中执行本文件（可去掉 CREATE DATABASE 语句）。
-- 脚本可重复执行：表用 IF NOT EXISTS，演示词条用 INSERT IGNORE。
-- ============================================================

SET NAMES utf8mb4;

CREATE DATABASE IF NOT EXISTS lexiflow
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE lexiflow;

CREATE TABLE IF NOT EXISTS words (
        id INT NOT NULL AUTO_INCREMENT,
        word VARCHAR(80) NOT NULL,
        phonetic VARCHAR(120) NOT NULL DEFAULT '',
        part_of_speech VARCHAR(20) NOT NULL DEFAULT '',
        meaning_zh VARCHAR(255) NOT NULL,
        example_en VARCHAR(500) NOT NULL DEFAULT '',
        example_zh VARCHAR(500) NOT NULL DEFAULT '',
        category VARCHAR(40) NOT NULL DEFAULT '未分类',
        difficulty VARCHAR(10) NOT NULL DEFAULT '中等',
        created_at DATETIME NOT NULL,
        updated_at DATETIME NOT NULL,
        PRIMARY KEY (id),
        UNIQUE KEY uq_words_word (word),
        KEY idx_words_category (category),
        KEY idx_words_difficulty (difficulty)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS study_records (
        id BIGINT NOT NULL AUTO_INCREMENT,
        word_id INT NOT NULL,
        question_type VARCHAR(20) NOT NULL,
        user_answer VARCHAR(255) NOT NULL DEFAULT '',
        is_correct TINYINT NOT NULL DEFAULT 0,
        answered_at DATETIME NOT NULL,
        PRIMARY KEY (id),
        KEY idx_records_word_time (word_id, answered_at),
        KEY idx_records_answered_at (answered_at),
        CONSTRAINT fk_study_records_word FOREIGN KEY (word_id)
            REFERENCES words (id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 内置演示词库：4 个分类 × 12 个词条，共 48 条
INSERT IGNORE INTO words (word, phonetic, part_of_speech, meaning_zh, example_en, example_zh, category, difficulty, created_at, updated_at) VALUES
    ('abundant', '/əˈbʌndənt/', 'adj.', '丰富的；充裕的', 'The region is abundant in natural resources.', '该地区自然资源丰富。', '四六级', '中等', NOW(), NOW()),
    ('acquire', '/əˈkwaɪə(r)/', 'v.', '获得；学到', 'You can acquire new skills through practice.', '你可以通过练习获得新技能。', '四六级', '简单', NOW(), NOW()),
    ('ambitious', '/æmˈbɪʃəs/', 'adj.', '有雄心的；有抱负的', 'She is ambitious and works hard for her goals.', '她很有抱负，并为自己的目标努力。', '四六级', '中等', NOW(), NOW()),
    ('compensate', '/ˈkɒmpenseɪt/', 'v.', '补偿；弥补', 'Nothing can compensate for the loss of time.', '没有什么能弥补时间的损失。', '四六级', '困难', NOW(), NOW()),
    ('conscious', '/ˈkɒnʃəs/', 'adj.', '有意识的；察觉到的', 'He was conscious of the risks involved.', '他意识到了其中的风险。', '四六级', '中等', NOW(), NOW()),
    ('contribute', '/kənˈtrɪbjuːt/', 'v.', '贡献；促成', 'Everyone can contribute to protecting the environment.', '每个人都能为保护环境做出贡献。', '四六级', '简单', NOW(), NOW()),
    ('convenient', '/kənˈviːniənt/', 'adj.', '方便的；便利的', 'Online shopping is convenient for busy people.', '网上购物对忙碌的人来说很方便。', '四六级', '简单', NOW(), NOW()),
    ('decline', '/dɪˈklaɪn/', 'v./n.', '下降；拒绝', 'Sales declined sharply last year.', '去年销售额急剧下降。', '四六级', '中等', NOW(), NOW()),
    ('efficient', '/ɪˈfɪʃnt/', 'adj.', '高效的；效率高的', 'The new system is more efficient than the old one.', '新系统比旧系统更高效。', '四六级', '简单', NOW(), NOW()),
    ('emphasize', '/ˈemfəsaɪz/', 'v.', '强调；重视', 'The teacher emphasized the importance of practice.', '老师强调了练习的重要性。', '四六级', '中等', NOW(), NOW()),
    ('inevitable', '/ɪnˈevɪtəbl/', 'adj.', '不可避免的', 'Change is inevitable in a growing company.', '在成长中的公司里，变化是不可避免的。', '四六级', '困难', NOW(), NOW()),
    ('reluctant', '/rɪˈlʌktənt/', 'adj.', '不情愿的；勉强的', 'She was reluctant to ask for help.', '她不愿意寻求帮助。', '四六级', '中等', NOW(), NOW()),
    ('advocate', '/ˈædvəkeɪt/', 'v.', '提倡；拥护', 'Many experts advocate a balanced diet.', '许多专家提倡均衡饮食。', '考研', '中等', NOW(), NOW()),
    ('comprehensive', '/ˌkɒmprɪˈhensɪv/', 'adj.', '全面的；综合的', 'The report gives a comprehensive analysis of the market.', '这份报告对市场进行了全面分析。', '考研', '中等', NOW(), NOW()),
    ('controversial', '/ˌkɒntrəˈvɜːʃl/', 'adj.', '有争议的', 'The new policy remains controversial.', '新政策仍然存在争议。', '考研', '困难', NOW(), NOW()),
    ('deteriorate', '/dɪˈtɪəriəreɪt/', 'v.', '恶化；变坏', 'His health began to deteriorate under pressure.', '在压力下，他的健康开始恶化。', '考研', '困难', NOW(), NOW()),
    ('distinguish', '/dɪˈstɪŋɡwɪʃ/', 'v.', '区分；辨别', 'It is hard to distinguish between the two twins.', '很难分辨这对双胞胎。', '考研', '简单', NOW(), NOW()),
    ('elaborate', '/ɪˈlæbəreɪt/', 'v.', '详细说明；阐述', 'Could you elaborate on your proposal?', '你能详细说明一下你的提议吗？', '考研', '困难', NOW(), NOW()),
    ('formulate', '/ˈfɔːmjuleɪt/', 'v.', '制定；构想', 'The team formulated a clear plan.', '团队制定了一个清晰的计划。', '考研', '困难', NOW(), NOW()),
    ('implement', '/ˈɪmplɪment/', 'v.', '实施；执行', 'The school will implement the new rules next term.', '学校下学期将实施新规定。', '考研', '中等', NOW(), NOW()),
    ('inherent', '/ɪnˈhɪərənt/', 'adj.', '固有的；内在的', 'Risk is inherent in any investment.', '任何投资都存在固有风险。', '考研', '困难', NOW(), NOW()),
    ('prevail', '/prɪˈveɪl/', 'v.', '盛行；占优势', 'Justice will prevail in the end.', '正义终将获胜。', '考研', '困难', NOW(), NOW()),
    ('profound', '/prəˈfaʊnd/', 'adj.', '深刻的；深远的', 'Technology has had a profound impact on education.', '科技对教育产生了深远影响。', '考研', '中等', NOW(), NOW()),
    ('undermine', '/ˌʌndəˈmaɪn/', 'v.', '削弱；损害', 'Lack of sleep can undermine your concentration.', '睡眠不足会削弱你的注意力。', '考研', '中等', NOW(), NOW()),
    ('biodiversity', '/ˌbaɪəʊdaɪˈvɜːsəti/', 'n.', '生物多样性', 'The forest is home to rich biodiversity.', '这片森林拥有丰富的生物多样性。', '雅思', '困难', NOW(), NOW()),
    ('catastrophic', '/ˌkætəˈstrɒfɪk/', 'adj.', '灾难性的', 'The flood caused catastrophic damage to the town.', '洪水给小镇造成了灾难性的破坏。', '雅思', '困难', NOW(), NOW()),
    ('demographic', '/ˌdeməˈɡræfɪk/', 'adj.', '人口统计的；人口结构的', 'The country is facing a major demographic shift.', '这个国家正面临重大的人口结构变化。', '雅思', '困难', NOW(), NOW()),
    ('sustainable', '/səˈsteɪnəbl/', 'adj.', '可持续的', 'Cities need more sustainable forms of transport.', '城市需要更可持续的交通方式。', '雅思', '中等', NOW(), NOW()),
    ('infrastructure', '/ˈɪnfrəstrʌktʃə(r)/', 'n.', '基础设施', 'Good infrastructure supports economic growth.', '良好的基础设施支撑经济增长。', '雅思', '中等', NOW(), NOW()),
    ('urbanization', '/ˌɜːbənaɪˈzeɪʃn/', 'n.', '城市化', 'Rapid urbanization has changed the landscape.', '快速城市化改变了地貌。', '雅思', '困难', NOW(), NOW()),
    ('renewable', '/rɪˈnjuːəbl/', 'adj.', '可再生的', 'Solar power is a renewable source of energy.', '太阳能是一种可再生能源。', '雅思', '中等', NOW(), NOW()),
    ('emissions', '/ɪˈmɪʃnz/', 'n.', '排放物；排放', 'Countries are working to cut carbon emissions.', '各国正在努力减少碳排放。', '雅思', '中等', NOW(), NOW()),
    ('nutrition', '/njuˈtrɪʃn/', 'n.', '营养；营养学', 'Good nutrition is essential for a healthy life.', '良好的营养对健康生活至关重要。', '雅思', '简单', NOW(), NOW()),
    ('literacy', '/ˈlɪtərəsi/', 'n.', '读写能力；素养', 'Digital literacy is important in modern society.', '数字素养在现代社会很重要。', '雅思', '中等', NOW(), NOW()),
    ('habitat', '/ˈhæbɪtæt/', 'n.', '栖息地', 'The wetland provides a habitat for many birds.', '这片湿地为许多鸟类提供栖息地。', '雅思', '简单', NOW(), NOW()),
    ('consumption', '/kənˈsʌmpʃn/', 'n.', '消费；消耗', 'Water consumption increases in summer.', '夏季用水量会增加。', '雅思', '中等', NOW(), NOW()),
    ('appreciate', '/əˈpriːʃieɪt/', 'v.', '感激；欣赏', 'I really appreciate your help.', '我非常感谢你的帮助。', '日常英语', '简单', NOW(), NOW()),
    ('commute', '/kəˈmjuːt/', 'v./n.', '通勤；上下班往返', 'I commute to work by subway every day.', '我每天乘地铁上班。', '日常英语', '简单', NOW(), NOW()),
    ('errand', '/ˈerənd/', 'n.', '差事；跑腿', 'I need to run a few errands this afternoon.', '我今天下午要去办几件杂事。', '日常英语', '中等', NOW(), NOW()),
    ('grocery', '/ˈɡrəʊsəri/', 'n.', '食品杂货', 'We buy fresh produce at the grocery store.', '我们在杂货店买新鲜农产品。', '日常英语', '简单', NOW(), NOW()),
    ('hesitate', '/ˈhezɪteɪt/', 'v.', '犹豫；踌躇', 'Don''t hesitate to ask if you have questions.', '如果有问题，请尽管问。', '日常英语', '简单', NOW(), NOW()),
    ('ingredient', '/ɪnˈɡriːdiənt/', 'n.', '原料；成分', 'Fresh ingredients make the dish taste better.', '新鲜的食材让这道菜更好吃。', '日常英语', '简单', NOW(), NOW()),
    ('laundry', '/ˈlɔːndri/', 'n.', '待洗衣物；洗衣', 'I usually do the laundry on weekends.', '我通常在周末洗衣服。', '日常英语', '简单', NOW(), NOW()),
    ('neighborhood', '/ˈneɪbəhʊd/', 'n.', '街区；邻里', 'There is a quiet park in my neighborhood.', '我住的街区有一个安静的公园。', '日常英语', '简单', NOW(), NOW()),
    ('receipt', '/rɪˈsiːt/', 'n.', '收据；小票', 'Please keep the receipt in case you need a refund.', '请保留收据，以备退款之需。', '日常英语', '中等', NOW(), NOW()),
    ('recommendation', '/ˌrekəmenˈdeɪʃn/', 'n.', '推荐；建议', 'Do you have any restaurant recommendations?', '你有什么餐厅推荐吗？', '日常英语', '中等', NOW(), NOW()),
    ('schedule', '/ˈʃedjuːl/', 'v./n.', '安排；日程表', 'Let''s schedule a meeting for Friday morning.', '我们把会议安排在周五上午吧。', '日常英语', '简单', NOW(), NOW()),
    ('utensil', '/juːˈtensl/', 'n.', '餐具；器具', 'Please put the cooking utensils back in the drawer.', '请把厨具放回抽屉。', '日常英语', '困难', NOW(), NOW());
