-- ==============================
-- Database Schema for QuickDocs 
-- ==============================

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;

-- 1. Processes Table
CREATE TABLE processes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'inactive')), -- must be one of these
    created_date DATE DEFAULT CURRENT_DATE
);

-- 2. Document Types Table
CREATE TABLE document_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    -- Template for OCR-required fields (NOT actual extracted data)
    required_fields JSON NOT NULL
);

-- 3. Customers Table
CREATE TABLE customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(15),
    registration_date DATE DEFAULT CURRENT_DATE
);

-- 4. Process Assignments Table
CREATE TABLE process_assignments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    process_id INTEGER NOT NULL,
    assignment_date DATE DEFAULT CURRENT_DATE,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'completed')), -- must be one of these
    completion_percentage INTEGER DEFAULT 0,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (process_id) REFERENCES processes(id)
);

-- 5. Document Submissions Table
CREATE TABLE document_submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    process_id INTEGER NOT NULL,
    document_type_name TEXT NOT NULL, 
    upload_date DATE DEFAULT CURRENT_DATE,
    file_url TEXT,
    -- Actual OCR-extracted data from the uploaded file
    ocr_data JSON,
    validation_status TEXT NOT NULL DEFAULT 'pending' CHECK (validation_status IN ('pending', 'approved', 'rejected')),
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (process_id) REFERENCES processes(id),
    FOREIGN KEY (document_type_name) REFERENCES document_types(name)
);
