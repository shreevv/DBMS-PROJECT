USE flexflow_db;

SELECT * FROM roles;
SELECT * FROM users;
SELECT * FROM workout_plans;
SELECT * FROM member_profile;
SELECT * FROM exercises;
SELECT * FROM workout_logs;
SELECT * FROM subscriptions;

INSERT INTO exercises (exercise_name, description, muscle_group)
VALUES ('Hammer Curl', 'Biceps exercise using dumbbells', 'Biceps');

UPDATE member_profile
SET weight_kg = 66.50
WHERE user_id = 1;

UPDATE subscriptions
SET status = 'Expired'
WHERE subscription_id = 9;

SELECT u.user_id, u.username, u.email, r.role_name, u.date_joined
FROM users u
JOIN roles r ON u.role_id = r.role_id;

SELECT u.username, mp.height_cm, mp.weight_kg, mp.fitness_goal, wp.plan_name, wp.difficulty_level, wp.goal_type
FROM member_profile mp
JOIN users u ON mp.user_id = u.user_id
JOIN workout_plans wp ON mp.plan_id = wp.plan_id;

SELECT u.username, e.exercise_name, e.muscle_group, wl.workout_date, wl.sets, wl.reps, wl.weight_used
FROM workout_logs wl
JOIN member_profile mp ON wl.user_id = mp.user_id
JOIN users u ON mp.user_id = u.user_id
JOIN exercises e ON wl.exercise_id = e.exercise_id
ORDER BY u.username, wl.workout_date;

SELECT u.username, u.email, s.subscription_name, s.amount, s.payment_date, s.start_date, s.expiry_date, s.status
FROM subscriptions s
JOIN users u ON s.user_id = u.user_id;

SELECT u.username, COUNT(wl.log_id) AS total_workout_logs
FROM users u
JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username;

SELECT u.username, COUNT(wl.log_id) AS total_workout_logs
FROM users u
JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username
HAVING COUNT(wl.log_id) > 2;

SELECT e.muscle_group, COUNT(wl.log_id) AS total_logs
FROM exercises e
JOIN workout_logs wl ON e.exercise_id = wl.exercise_id
GROUP BY e.muscle_group
HAVING COUNT(wl.log_id) > 3;

SELECT u.username, mp.weight_kg
FROM member_profile mp
JOIN users u ON mp.user_id = u.user_id
WHERE mp.weight_kg > (
    SELECT AVG(weight_kg)
    FROM member_profile
);

SELECT username, email
FROM users
WHERE user_id IN (
    SELECT user_id
    FROM subscriptions
    WHERE status = 'Active'
);

SELECT exercise_name, muscle_group
FROM exercises
WHERE exercise_id IN (
    SELECT exercise_id
    FROM workout_logs
);

SELECT COUNT(*) AS total_users FROM users;
SELECT COUNT(*) AS total_members FROM member_profile;
SELECT AVG(weight_kg) AS average_weight FROM member_profile;
SELECT MAX(weight_used) AS maximum_weight_lifted FROM workout_logs;
SELECT MIN(amount) AS minimum_subscription_amount FROM subscriptions;
SELECT SUM(amount) AS total_revenue FROM subscriptions;

SELECT username, UPPER(username) AS uppercase_username FROM users;
SELECT username, LENGTH(username) AS username_length FROM users;
SELECT exercise_name, LOWER(exercise_name) AS lowercase_exercise_name FROM exercises;
SELECT CURDATE() AS current_date_today;
SELECT NOW() AS current_timestamp_now;

SELECT * FROM view_member_fitness_overview;
SELECT * FROM view_workout_log_details;
SELECT * FROM view_active_subscriptions;
SELECT * FROM view_public_member_progress;

CALL add_workout_log(1, 4, '2026-05-05', 3, 6, 85.00);
CALL update_member_weight(1, 67.00);
CALL update_subscription_status(2, 'Active');
CALL add_subscription(4, 'Monthly Renewal Plan', 999.00, '2026-06-05', '2026-07-04', 'Active');

START TRANSACTION;
INSERT INTO subscriptions (user_id, subscription_name, amount, start_date, expiry_date, status)
VALUES (5, 'Monthly Basic Renewal', 599.00, '2026-06-01', '2026-06-30', 'Active');
COMMIT;

START TRANSACTION;
INSERT INTO subscriptions (user_id, subscription_name, amount, start_date, expiry_date, status)
VALUES (6, 'Yearly Premium Plan', 8999.00, '2026-06-01', '2027-05-31', 'Active');
ROLLBACK;

SHOW INDEX FROM users;
SHOW INDEX FROM workout_logs;
SHOW INDEX FROM subscriptions;

SELECT status, COUNT(subscription_id) AS total_subscriptions, SUM(amount) AS total_amount
FROM subscriptions
GROUP BY status;

SELECT u.username, COUNT(wl.log_id) AS total_workouts
FROM users u
JOIN member_profile mp ON u.user_id = mp.user_id
LEFT JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username
ORDER BY total_workouts DESC;

SELECT u.username, MAX(wl.weight_used) AS max_weight_lifted
FROM users u
JOIN member_profile mp ON u.user_id = mp.user_id
JOIN workout_logs wl ON mp.user_id = wl.user_id
GROUP BY u.username
ORDER BY max_weight_lifted DESC;

SELECT wp.plan_name, COUNT(mp.user_id) AS total_members
FROM workout_plans wp
LEFT JOIN member_profile mp ON wp.plan_id = mp.plan_id
GROUP BY wp.plan_name;

SELECT e.exercise_name, e.muscle_group, COUNT(wl.log_id) AS times_logged
FROM exercises e
LEFT JOIN workout_logs wl ON e.exercise_id = wl.exercise_id
GROUP BY e.exercise_name, e.muscle_group
ORDER BY times_logged DESC;