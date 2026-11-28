CREATE DATABASE IF NOT EXISTS support_copilot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE support_copilot;

CREATE TABLE IF NOT EXISTS knowledge_base (
  id            INT PRIMARY KEY,
  category      VARCHAR(100) NOT NULL,
  topic         VARCHAR(255) NOT NULL,
  content_text  TEXT NOT NULL,
  keywords      VARCHAR(500),
  last_updated  DATE,
  status        VARCHAR(20) DEFAULT 'Active'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS chat_logs (
  id            INT PRIMARY KEY AUTO_INCREMENT,
  session_id    VARCHAR(64) NOT NULL,
  question      TEXT NOT NULL,
  answer        TEXT NOT NULL,
  kb_id         INT NULL,
  confidence    FLOAT,
  answered      TINYINT(1) DEFAULT 1,
  provider      VARCHAR(30),
  latency_ms    INT,
  feedback      TINYINT NULL,
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_session (session_id),
  INDEX idx_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tickets (
  id            INT PRIMARY KEY AUTO_INCREMENT,
  chat_log_id   INT NULL,
  question      TEXT NOT NULL,
  email         VARCHAR(255),
  status        VARCHAR(20) DEFAULT 'Open',
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
