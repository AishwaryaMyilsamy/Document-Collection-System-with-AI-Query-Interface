-- ==========================
-- Sample Data for QuickDocs
-- ==========================

-- 1. Insert Processes
INSERT INTO processes (name, description)
VALUES 
('Student Loan Application', 'Application process for students seeking financial assistance for higher education. Required: ID, admission, and income proof documents'),
('Credit Card Application', 'Process to evaluate and approve applicants for a new credit card. Required: ID, address, and income proof documents');

-- 2. Insert Document Types
INSERT INTO document_types (name, description, required_fields)
VALUES
('Aadhaar Card', 'Unique Identification Authority of India card', '{"number": "", "name": "", "dob": "", "address": ""}'),
('Admission Letter', 'Official letter from the educational institution confirming admission', '{"student_name": "", "course": "", "institution": "", "admission_date": ""}'),
('Income Proof', 'Proof of Income of applicant such as salary slip or tax return', '{"type": "", "amount": "", "period": ""}'),
('PAN Card', 'Permanent Account Number card', '{"number": "", "name": "", "dob": ""}'),
('Address Proof', 'Document verifying residential address', '{"type": "", "address": "", "issued_date": ""}');

-- 3. Insert Customers
INSERT INTO customers (name, email, phone)
VALUES
('Raghav Menon', 'raghav.menon@gmail.com', '9876543210'),
('Aditi Sharma', 'aditi.sharma@gmail.com', '9823456789'),
('Sameer Kulkarni', 'sameer.kulkarni@gmail.com', '9812345678'),
('Meera Nair', 'meera.nair@gmail.com', '9898765432'),
('Arjun Bhattacharya', 'arjun.bhattacharya@gmail.com', '9876123456');
