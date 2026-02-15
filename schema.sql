-- Health and Fitness Club Management System Database Schema
-- PostgreSQL Implementation

-- Drop existing tables if they exist
DROP TABLE IF EXISTS Payment CASCADE;
DROP TABLE IF EXISTS BillLineItem CASCADE;
DROP TABLE IF EXISTS Bill CASCADE;
DROP TABLE IF EXISTS ClassRegistration CASCADE;
DROP TABLE IF EXISTS PersonalTrainingSession CASCADE;
DROP TABLE IF EXISTS GroupClass CASCADE;
DROP TABLE IF EXISTS TrainerAvailability CASCADE;
DROP TABLE IF EXISTS EquipmentMaintenance CASCADE;
DROP TABLE IF EXISTS Equipment CASCADE;
DROP TABLE IF EXISTS Room CASCADE;
DROP TABLE IF EXISTS HealthMetric CASCADE;
DROP TABLE IF EXISTS FitnessGoal CASCADE;
DROP TABLE IF EXISTS AdminStaff CASCADE;
DROP TABLE IF EXISTS Trainer CASCADE;
DROP TABLE IF EXISTS Member CASCADE;

-- Member Entity
CREATE TABLE Member (
    member_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE,
    gender VARCHAR(20),
    phone VARCHAR(20),
    address TEXT,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    membership_status VARCHAR(20) DEFAULT 'active' CHECK (membership_status IN ('active', 'suspended', 'cancelled'))
);

-- Trainer Entity
CREATE TABLE Trainer (
    trainer_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    specialization VARCHAR(255),
    certification VARCHAR(255),
    hire_date DATE DEFAULT CURRENT_DATE
);

-- Administrative Staff Entity
CREATE TABLE AdminStaff (
    admin_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    role VARCHAR(100) DEFAULT 'staff'
);

-- Fitness Goals Entity
CREATE TABLE FitnessGoal (
    goal_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
    goal_type VARCHAR(100) NOT NULL,
    target_value DECIMAL(10, 2),
    current_value DECIMAL(10, 2),
    target_date DATE,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'achieved', 'abandoned'))
);

-- Health Metrics Entity (historical tracking)
CREATE TABLE HealthMetric (
    metric_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
    recorded_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    weight DECIMAL(5, 2),
    height DECIMAL(5, 2),
    body_fat_percentage DECIMAL(5, 2),
    heart_rate INTEGER,
    blood_pressure VARCHAR(20),
    notes TEXT
);

-- Room Entity
CREATE TABLE Room (
    room_id SERIAL PRIMARY KEY,
    room_name VARCHAR(100) NOT NULL,
    capacity INTEGER NOT NULL,
    room_type VARCHAR(50),
    is_available BOOLEAN DEFAULT TRUE
);

-- Equipment Entity
CREATE TABLE Equipment (
    equipment_id SERIAL PRIMARY KEY,
    equipment_name VARCHAR(100) NOT NULL,
    room_id INTEGER REFERENCES Room(room_id) ON DELETE SET NULL,
    purchase_date DATE,
    last_maintenance_date DATE,
    status VARCHAR(50) DEFAULT 'operational' CHECK (status IN ('operational', 'under_maintenance', 'out_of_service'))
);

-- Equipment Maintenance Entity
CREATE TABLE EquipmentMaintenance (
    maintenance_id SERIAL PRIMARY KEY,
    equipment_id INTEGER NOT NULL REFERENCES Equipment(equipment_id) ON DELETE CASCADE,
    reported_by INTEGER REFERENCES AdminStaff(admin_id),
    issue_description TEXT NOT NULL,
    reported_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_date TIMESTAMP,
    maintenance_status VARCHAR(50) DEFAULT 'pending' CHECK (maintenance_status IN ('pending', 'in_progress', 'completed')),
    resolution_notes TEXT
);

-- Trainer Availability Entity
CREATE TABLE TrainerAvailability (
    availability_id SERIAL PRIMARY KEY,
    trainer_id INTEGER NOT NULL REFERENCES Trainer(trainer_id) ON DELETE CASCADE,
    day_of_week VARCHAR(20),
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    available_date DATE,
    CONSTRAINT check_time_order CHECK (end_time > start_time)
);

-- Group Class Entity
CREATE TABLE GroupClass (
    class_id SERIAL PRIMARY KEY,
    class_name VARCHAR(100) NOT NULL,
    description TEXT,
    trainer_id INTEGER REFERENCES Trainer(trainer_id) ON DELETE SET NULL,
    room_id INTEGER REFERENCES Room(room_id) ON DELETE SET NULL,
    class_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    capacity INTEGER NOT NULL,
    current_enrollment INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'completed', 'cancelled')),
    CONSTRAINT check_class_time CHECK (end_time > start_time),
    CONSTRAINT check_enrollment CHECK (current_enrollment <= capacity)
);

-- Personal Training Session Entity
CREATE TABLE PersonalTrainingSession (
    session_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
    trainer_id INTEGER NOT NULL REFERENCES Trainer(trainer_id) ON DELETE CASCADE,
    room_id INTEGER REFERENCES Room(room_id) ON DELETE SET NULL,
    session_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    status VARCHAR(20) DEFAULT 'scheduled' CHECK (status IN ('scheduled', 'completed', 'cancelled')),
    notes TEXT,
    CONSTRAINT check_session_time CHECK (end_time > start_time)
);

-- Class Registration Entity (many-to-many between Member and GroupClass)
CREATE TABLE ClassRegistration (
    registration_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
    class_id INTEGER NOT NULL REFERENCES GroupClass(class_id) ON DELETE CASCADE,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    attendance_status VARCHAR(20) DEFAULT 'registered' CHECK (attendance_status IN ('registered', 'attended', 'missed', 'cancelled')),
    UNIQUE(member_id, class_id)
);

-- Bill Entity
CREATE TABLE Bill (
    bill_id SERIAL PRIMARY KEY,
    member_id INTEGER NOT NULL REFERENCES Member(member_id) ON DELETE CASCADE,
    bill_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) DEFAULT 0.00,
    payment_status VARCHAR(20) DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'overdue', 'cancelled'))
);

-- Bill Line Item Entity
CREATE TABLE BillLineItem (
    line_item_id SERIAL PRIMARY KEY,
    bill_id INTEGER NOT NULL REFERENCES Bill(bill_id) ON DELETE CASCADE,
    description VARCHAR(255) NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    item_date DATE DEFAULT CURRENT_DATE
);

-- Payment Entity
CREATE TABLE Payment (
    payment_id SERIAL PRIMARY KEY,
    bill_id INTEGER NOT NULL REFERENCES Bill(bill_id) ON DELETE CASCADE,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    amount DECIMAL(10, 2) NOT NULL,
    payment_method VARCHAR(50) NOT NULL CHECK (payment_method IN ('cash', 'credit_card', 'debit_card', 'bank_transfer', 'online')),
    transaction_reference VARCHAR(100)
);

-- Create Indexes for Performance
CREATE INDEX idx_member_email ON Member(email);
CREATE INDEX idx_trainer_email ON Trainer(email);
CREATE INDEX idx_health_metric_member ON HealthMetric(member_id, recorded_date DESC);
CREATE INDEX idx_fitness_goal_member ON FitnessGoal(member_id, status);
CREATE INDEX idx_class_registration_member ON ClassRegistration(member_id);
CREATE INDEX idx_pt_session_member ON PersonalTrainingSession(member_id);
CREATE INDEX idx_pt_session_trainer ON PersonalTrainingSession(trainer_id);
CREATE INDEX idx_group_class_date ON GroupClass(class_date);
CREATE INDEX idx_trainer_availability ON TrainerAvailability(trainer_id, available_date);

-- Create View: Member Dashboard Summary
CREATE OR REPLACE VIEW MemberDashboard AS
SELECT 
    m.member_id,
    m.first_name,
    m.last_name,
    m.email,
    COUNT(DISTINCT cr.class_id) AS total_classes_attended,
    COUNT(DISTINCT pts.session_id) AS total_pt_sessions,
    (SELECT COUNT(*) FROM FitnessGoal WHERE member_id = m.member_id AND status = 'active') AS active_goals,
    (SELECT weight FROM HealthMetric WHERE member_id = m.member_id ORDER BY recorded_date DESC LIMIT 1) AS latest_weight,
    (SELECT heart_rate FROM HealthMetric WHERE member_id = m.member_id ORDER BY recorded_date DESC LIMIT 1) AS latest_heart_rate
FROM Member m
LEFT JOIN ClassRegistration cr ON m.member_id = cr.member_id AND cr.attendance_status = 'attended'
LEFT JOIN PersonalTrainingSession pts ON m.member_id = pts.member_id AND pts.status = 'completed'
GROUP BY m.member_id, m.first_name, m.last_name, m.email;

-- Create Trigger: Update GroupClass enrollment count automatically
CREATE OR REPLACE FUNCTION update_class_enrollment()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' AND NEW.attendance_status = 'registered' THEN
        UPDATE GroupClass 
        SET current_enrollment = current_enrollment + 1 
        WHERE class_id = NEW.class_id;
    ELSIF TG_OP = 'UPDATE' AND OLD.attendance_status = 'registered' AND NEW.attendance_status = 'cancelled' THEN
        UPDATE GroupClass 
        SET current_enrollment = current_enrollment - 1 
        WHERE class_id = NEW.class_id;
    ELSIF TG_OP = 'DELETE' AND OLD.attendance_status = 'registered' THEN
        UPDATE GroupClass 
        SET current_enrollment = current_enrollment - 1 
        WHERE class_id = OLD.class_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER class_enrollment_trigger
AFTER INSERT OR UPDATE OR DELETE ON ClassRegistration
FOR EACH ROW
EXECUTE FUNCTION update_class_enrollment();

-- Create Trigger: Update bill total amount automatically
CREATE OR REPLACE FUNCTION update_bill_total()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' OR TG_OP = 'UPDATE' THEN
        UPDATE Bill 
        SET total_amount = (
            SELECT COALESCE(SUM(amount), 0) 
            FROM BillLineItem 
            WHERE bill_id = NEW.bill_id
        )
        WHERE bill_id = NEW.bill_id;
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE Bill 
        SET total_amount = (
            SELECT COALESCE(SUM(amount), 0) 
            FROM BillLineItem 
            WHERE bill_id = OLD.bill_id
        )
        WHERE bill_id = OLD.bill_id;
        RETURN OLD;
    END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER bill_total_trigger
AFTER INSERT OR UPDATE OR DELETE ON BillLineItem
FOR EACH ROW
EXECUTE FUNCTION update_bill_total();

-- Insert Sample Data

-- Sample Members
INSERT INTO Member (email, password_hash, first_name, last_name, date_of_birth, gender, phone) VALUES
('john.doe@email.com', 'hashed_password_1', 'John', 'Doe', '1990-05-15', 'Male', '555-0101'),
('jane.smith@email.com', 'hashed_password_2', 'Jane', 'Smith', '1988-08-22', 'Female', '555-0102'),
('mike.wilson@email.com', 'hashed_password_3', 'Mike', 'Wilson', '1995-03-10', 'Male', '555-0103');

-- Sample Trainers
INSERT INTO Trainer (email, password_hash, first_name, last_name, phone, specialization, certification) VALUES
('sarah.trainer@gym.com', 'hashed_password_t1', 'Sarah', 'Johnson', '555-0201', 'Weight Training', 'NASM-CPT'),
('alex.coach@gym.com', 'hashed_password_t2', 'Alex', 'Martinez', '555-0202', 'Yoga & Pilates', 'ACE-CPT');

-- Sample Admin Staff
INSERT INTO AdminStaff (email, password_hash, first_name, last_name, phone, role) VALUES
('admin@gym.com', 'hashed_password_a1', 'Emily', 'Brown', '555-0301', 'Manager');

-- Sample Rooms
INSERT INTO Room (room_name, capacity, room_type) VALUES
('Studio A', 20, 'Group Fitness'),
('Studio B', 15, 'Yoga'),
('Training Room 1', 1, 'Personal Training'),
('Training Room 2', 1, 'Personal Training');

-- Sample Equipment
INSERT INTO Equipment (equipment_name, room_id, purchase_date, status) VALUES
('Treadmill #1', 1, '2023-01-15', 'operational'),
('Yoga Mats (Set of 20)', 2, '2023-02-01', 'operational'),
('Weight Bench', 3, '2023-03-10', 'operational');

-- Sample Fitness Goals
INSERT INTO FitnessGoal (member_id, goal_type, target_value, current_value, target_date, status) VALUES
(1, 'Weight Loss', 75.0, 85.0, '2024-06-30', 'active'),
(2, 'Body Fat Reduction', 20.0, 28.0, '2024-12-31', 'active');

-- Sample Health Metrics
INSERT INTO HealthMetric (member_id, weight, height, body_fat_percentage, heart_rate) VALUES
(1, 85.0, 175.0, 25.5, 72),
(2, 68.0, 165.0, 28.0, 68);

