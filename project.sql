DROP DATABASE IF EXISTS flexflow_db;
CREATE DATABASE flexflow_db;
USE flexflow_db;

CREATE TABLE roles (
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(150) NOT NULL UNIQUE,
    username VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    date_joined TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

CREATE TABLE workout_plans (
    plan_id INT PRIMARY KEY AUTO_INCREMENT,
    plan_name VARCHAR(150) NOT NULL,
    difficulty_level VARCHAR(50) NOT NULL,
    goal_type VARCHAR(100) NOT NULL
);

CREATE TABLE member_profile (
    user_id INT PRIMARY KEY,
    height_cm DECIMAL(5,2) NOT NULL,
    weight_kg DECIMAL(5,2) NOT NULL,
    fitness_goal VARCHAR(100) NOT NULL,
    plan_id INT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (plan_id) REFERENCES workout_plans(plan_id) ON DELETE SET NULL
);

CREATE TABLE exercises (
    exercise_id INT PRIMARY KEY AUTO_INCREMENT,
    exercise_name VARCHAR(150) NOT NULL,
    description TEXT,
    muscle_group VARCHAR(100) NOT NULL
);

CREATE TABLE workout_logs (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    exercise_id INT NOT NULL,
    workout_date DATE NOT NULL,
    sets INT NOT NULL,
    reps INT NOT NULL,
    weight_used DECIMAL(6,2),
    FOREIGN KEY (user_id) REFERENCES member_profile(user_id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(exercise_id)
);

CREATE TABLE subscriptions (
    subscription_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    subscription_name VARCHAR(100) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    start_date DATE NOT NULL,
    expiry_date DATE NOT NULL,
    status VARCHAR(50) NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

INSERT INTO roles (role_name) VALUES
('Member'),
('Trainer'),
('Admin');

INSERT INTO users (email, username, password_hash, role_id) VALUES
('shree@example.com', 'Shree Dutt Pandey', 'pass001', 1),
('dhruv@example.com', 'Dhruv Dutt Pandey', 'pass002', 1),
('vikas@example.com', 'Vikas Sharma', 'pass003', 1),
('aryan@example.com', 'Aryan Mehta', 'pass004', 1),
('armaan@example.com', 'Armaan Khan', 'pass005', 1),
('naman@example.com', 'Naman Gupta', 'pass006', 1),
('riya@example.com', 'Riya Singh', 'pass007', 1),
('ananya@example.com', 'Ananya Verma', 'pass008', 1),
('trainer.aman@example.com', 'Aman Trainer', 'pass009', 2),
('trainer.neha@example.com', 'Neha Trainer', 'pass010', 2),
('admin@example.com', 'System Admin', 'pass011', 3);

INSERT INTO workout_plans (plan_name, difficulty_level, goal_type) VALUES
('Beginner Bulking Plan', 'Beginner', 'Bulking'),
('Intermediate Bulking Plan', 'Intermediate', 'Bulking'),
('Fat Loss Plan', 'Intermediate', 'Cutting'),
('Strength Training Plan', 'Advanced', 'Strength'),
('General Fitness Plan', 'Beginner', 'Fitness'),
('Lean Muscle Plan', 'Intermediate', 'Muscle Gain'),
('Endurance Improvement Plan', 'Beginner', 'Endurance'),
('Advanced Powerlifting Plan', 'Advanced', 'Strength');

INSERT INTO member_profile (user_id, height_cm, weight_kg, fitness_goal, plan_id) VALUES
(1, 177.00, 65.00, 'Bulking', 1),
(2, 180.00, 72.50, 'Strength', 4),
(3, 172.00, 70.00, 'Cutting', 3),
(4, 175.00, 68.00, 'Muscle Gain', 6),
(5, 169.00, 62.00, 'Fitness', 5),
(6, 178.00, 75.00, 'Bulking', 2),
(7, 163.00, 58.00, 'Endurance', 7),
(8, 166.00, 60.00, 'Cutting', 3);

INSERT INTO exercises (exercise_name, description, muscle_group) VALUES
('Bench Press', 'Chest pushing exercise using barbell', 'Chest'),
('Incline Dumbbell Press', 'Upper chest exercise using dumbbells', 'Chest'),
('Squat', 'Compound lower body exercise', 'Legs'),
('Deadlift', 'Full body strength exercise', 'Back'),
('Bicep Curl', 'Arm isolation exercise for biceps', 'Biceps'),
('Tricep Pushdown', 'Cable exercise for triceps', 'Triceps'),
('Shoulder Press', 'Overhead pressing movement for shoulders', 'Shoulders'),
('Lat Pulldown', 'Back exercise using cable machine', 'Back'),
('Leg Press', 'Machine-based leg exercise', 'Legs'),
('Plank', 'Core stability exercise', 'Core'),
('Treadmill Running', 'Cardio exercise for endurance', 'Cardio'),
('Pull Ups', 'Bodyweight back exercise', 'Back'),
('Lateral Raise', 'Shoulder isolation exercise', 'Shoulders'),
('Lunges', 'Lower body exercise for legs and balance', 'Legs'),
('Push Ups', 'Bodyweight chest and triceps exercise', 'Chest'),
('Cable Row', 'Back exercise performed using seated cable machine', 'Back');

INSERT INTO workout_logs (user_id, exercise_id, workout_date, sets, reps, weight_used) VALUES
(1, 1, '2026-05-01', 4, 10, 40.00),
(1, 3, '2026-05-01', 4, 8, 60.00),
(1, 5, '2026-05-02', 3, 12, 15.00),
(1, 7, '2026-05-03', 3, 10, 25.00),
(1, 16, '2026-05-04', 3, 12, 35.00),
(2, 4, '2026-05-01', 4, 6, 100.00),
(2, 3, '2026-05-02', 5, 5, 90.00),
(2, 12, '2026-05-03', 3, 8, 0.00),
(3, 11, '2026-05-01', 1, 30, 0.00),
(3, 10, '2026-05-02', 3, 60, 0.00),
(3, 14, '2026-05-03', 3, 12, 10.00),
(4, 2, '2026-05-01', 4, 10, 22.50),
(4, 6, '2026-05-02', 3, 12, 20.00),
(4, 13, '2026-05-03', 3, 15, 7.50),
(5, 15, '2026-05-01', 4, 15, 0.00),
(5, 10, '2026-05-02', 3, 45, 0.00),
(5, 11, '2026-05-03', 1, 20, 0.00),
(6, 1, '2026-05-01', 5, 8, 55.00),
(6, 3, '2026-05-02', 4, 8, 75.00),
(6, 8, '2026-05-03', 4, 10, 45.00),
(7, 11, '2026-05-01', 1, 40, 0.00),
(7, 10, '2026-05-02', 4, 60, 0.00),
(7, 14, '2026-05-03', 3, 15, 8.00),
(8, 11, '2026-05-01', 1, 25, 0.00),
(8, 15, '2026-05-02', 3, 12, 0.00),
(8, 9, '2026-05-03', 3, 15, 40.00);

INSERT INTO subscriptions (user_id, subscription_name, amount, start_date, expiry_date, status) VALUES
(1, 'Monthly Premium', 999.00, '2026-05-01', '2026-05-31', 'Active'),
(1, 'Monthly Premium Renewal', 999.00, '2026-06-01', '2026-06-30', 'Pending'),
(2, 'Quarterly Strength Plan', 2499.00, '2026-05-01', '2026-07-31', 'Active'),
(3, 'Monthly Fat Loss Plan', 899.00, '2026-05-01', '2026-05-31', 'Active'),
(4, 'Monthly Muscle Gain Plan', 999.00, '2026-05-05', '2026-06-04', 'Active'),
(5, 'Basic Fitness Plan', 599.00, '2026-05-01', '2026-05-31', 'Active'),
(6, 'Quarterly Bulking Plan', 2499.00, '2026-05-01', '2026-07-31', 'Active'),
(7, 'Endurance Plan', 799.00, '2026-05-10', '2026-06-09', 'Active'),
(8, 'Fat Loss Plan', 899.00, '2026-05-01', '2026-05-31', 'Expired');

CREATE VIEW view_member_fitness_overview AS
SELECT u.user_id, u.username, u.email, mp.height_cm, mp.weight_kg, mp.fitness_goal, wp.plan_name, wp.difficulty_level, wp.goal_type
FROM users u
JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_plans wp ON mp.plan_id = wp.plan_id;

CREATE VIEW view_workout_log_details AS
SELECT wl.log_id, u.username, e.exercise_name, e.muscle_group, wl.workout_date, wl.sets, wl.reps, wl.weight_used
FROM workout_logs wl
JOIN users u ON wl.user_id = u.user_id
JOIN exercises e ON wl.exercise_id = e.exercise_id;

CREATE VIEW view_active_subscriptions AS
SELECT u.username, u.email, s.subscription_name, s.amount, s.start_date, s.expiry_date, s.status
FROM subscriptions s
JOIN users u ON s.user_id = u.user_id
WHERE s.status = 'Active';

CREATE VIEW view_public_member_progress AS
SELECT u.username, mp.fitness_goal, wp.plan_name, COUNT(wl.log_id) AS total_workouts
FROM users u
JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_plans wp ON mp.plan_id = wp.plan_id
LEFT JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username, mp.fitness_goal, wp.plan_name;

DELIMITER //

CREATE PROCEDURE add_workout_log(
    IN p_user_id INT,
    IN p_exercise_id INT,
    IN p_workout_date DATE,
    IN p_sets INT,
    IN p_reps INT,
    IN p_weight_used DECIMAL(6,2)
)
BEGIN
    INSERT INTO workout_logs (user_id, exercise_id, workout_date, sets, reps, weight_used)
    VALUES (p_user_id, p_exercise_id, p_workout_date, p_sets, p_reps, p_weight_used);
END //

CREATE PROCEDURE update_member_weight(
    IN p_user_id INT,
    IN p_new_weight DECIMAL(5,2)
)
BEGIN
    UPDATE member_profile
    SET weight_kg = p_new_weight
    WHERE user_id = p_user_id;
END //

CREATE PROCEDURE update_subscription_status(
    IN p_subscription_id INT,
    IN p_status VARCHAR(50)
)
BEGIN
    UPDATE subscriptions
    SET status = p_status
    WHERE subscription_id = p_subscription_id;
END //

CREATE PROCEDURE add_subscription(
    IN p_user_id INT,
    IN p_subscription_name VARCHAR(100),
    IN p_amount DECIMAL(10,2),
    IN p_start_date DATE,
    IN p_expiry_date DATE,
    IN p_status VARCHAR(50)
)
BEGIN
    INSERT INTO subscriptions (user_id, subscription_name, amount, start_date, expiry_date, status)
    VALUES (p_user_id, p_subscription_name, p_amount, p_start_date, p_expiry_date, p_status);
END //

DELIMITER ;

CREATE INDEX idx_users_role_id ON users(role_id);
CREATE INDEX idx_member_profile_plan_id ON member_profile(plan_id);
CREATE INDEX idx_workout_logs_user_id ON workout_logs(user_id);
CREATE INDEX idx_workout_logs_exercise_id ON workout_logs(exercise_id);
CREATE INDEX idx_workout_logs_date ON workout_logs(workout_date);
CREATE INDEX idx_subscriptions_user_id ON subscriptions(user_id);
CREATE INDEX idx_subscriptions_status ON subscriptions(status);
CREATE INDEX idx_exercises_muscle_group ON exercises(muscle_group);

SELECT 'Database created successfully' AS message;