use pits;
SELECT COUNT(*) FROM Visit;
SELECT SUM(total_cost) FROM Visit;

CREATE TABLE User (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'staff'
);
ALTER TABLE Animal
ADD animal_type VARCHAR(50);
UPDATE Animal SET animal_type = 'Dog' WHERE animal_id = 1;
UPDATE Animal SET animal_type = 'Cat' WHERE animal_id = 2;
UPDATE Animal SET animal_type = 'Bird' WHERE animal_id = 3;
UPDATE Animal SET animal_type = 'Rabbit' WHERE animal_id = 4;
UPDATE Animal SET animal_type = 'Dog' WHERE animal_id = 5;