-- Employee Management System - MySQL 8.0 schema
-- The database employee_db is created by RDS ("Initial database name") or by:
--   CREATE DATABASE IF NOT EXISTS employee_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- Run this file with:  mysql -h <host> -u <user> -p employee_db < database/schema.sql
-- (or: flask --app run init-db)

CREATE TABLE IF NOT EXISTS admins (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS departments (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255) NULL,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS employees (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    employee_code VARCHAR(20)   NOT NULL UNIQUE,
    name          VARCHAR(100)  NOT NULL,
    email         VARCHAR(150)  NOT NULL UNIQUE,
    phone         VARCHAR(20)   NOT NULL,
    department_id INT           NOT NULL,
    designation   VARCHAR(100)  NOT NULL,
    salary        DECIMAL(12,2) NOT NULL,
    joining_date  DATE          NOT NULL,
    created_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_emp_department FOREIGN KEY (department_id)
        REFERENCES departments(id) ON DELETE RESTRICT,
    INDEX idx_emp_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Starter departments (safe to run again)
INSERT IGNORE INTO departments (name, description) VALUES
    ('Human Resources', 'Hiring, payroll and staff welfare'),
    ('Engineering', 'Software development and IT'),
    ('Finance', 'Accounts and budgeting'),
    ('Sales', 'Customers and revenue');
