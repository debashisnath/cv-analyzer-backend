-- SQL script to create CV-related tables
-- Run this script to add CV Analyzer tables to your existing database

USE auth_db;

-- Create CVs table
CREATE TABLE IF NOT EXISTS cvs (
    id VARCHAR(36) PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INT NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'uploaded' NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create CV Analyses table
CREATE TABLE IF NOT EXISTS cv_analyses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    cv_id VARCHAR(36) NOT NULL,
    summary TEXT,
    key_skills JSON,
    experience_years INT,
    education JSON,
    strengths JSON,
    recommendations JSON,
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    FOREIGN KEY (cv_id) REFERENCES cvs(id) ON DELETE CASCADE,
    INDEX idx_cv_id (cv_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Verify tables were created
SHOW TABLES;

-- Made with Bob
