CREATE DATABASE IF NOT EXISTS securetask;

USE securetask;

CREATE TABLE IF NOT EXISTS tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO tasks (title, status) VALUES
('Audit Docker images', 'pending'),
('Configure Kubernetes RBAC', 'pending'),
('Implement Network Policies', 'pending');